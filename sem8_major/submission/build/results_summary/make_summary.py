"""Results summary for the project guide (Semester 8, Week 3 target; used at the Week 4 review).

    python make_summary.py                  (from any folder, with the sem8_major venv python)
    python make_summary.py --tables DIR --out FILE.pdf      layout test on other tables

Every result number is read from sem8_major/results/tables/*.csv (written by code/make_tables.py),
results/gradcam_sign_check.csv or the committed data split; none is typed here. The build then stops on
a number that is neither a value facts() read nor listed in NOT_RESULTS. It does not catch a known value
in the wrong sentence, an integer up to 10, a date, a year or a number joined to letters (v1.4): check
changed sentences against the tables by eye. The ablation block says the results are not in the tables
yet until t6_ablations.csv exists, and fills itself in afterwards, also when only some of the three runs
are there.

Edit the wording in body() and decisions(). An existing PDF is never overwritten (CLAUDE.md section 8:
keep every version): raise VERSION, or delete the file first if nobody has been given it.
"""
import argparse
import csv
import html
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter
from decimal import Decimal
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SEM8 = HERE.parents[2]
sys.path.insert(0, str(SEM8 / "paper2"))
import check_numbers  # noqa: E402

VERSION = 1
PREPARED = time.strftime("%d %B %Y").lstrip("0")      # the day the PDF is built
MEETING = "Week 4 (4 to 10 January 2027)"
OUT = SEM8 / "submission" / "pdf" / f"G148_Sem8_ResultsSummary_v{VERSION}.pdf"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
MAX_PAGES = 3          # two of text, one of figures
MODELS = ["ResNet50", "DenseNet121", "EfficientNet-B0", "VGG19", "ViT-B/16"]
GENERATORS = [("midjourney", "Midjourney"), ("adm", "ADM"), ("biggan", "BigGAN"), ("vqdm", "VQDM")]
# numbers in the text that are not results: value -> what it is
NOT_RESULTS = {"148": "group number", "2009": "year of the CIFAR-10 report", "50": "guessing, in %",
               "0.5": "guessing (AUC); mean and std the ViT weights expect", "32": "CIFAKE image size",
               "224": "input size", "64": "ablation input", "128": "ablation input",
               "15": "Week 10 starts on 15 February (wpr/weeks.py); ETMN100 similarity limit, in %"}


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pct(fraction):
    """0.514 -> 51.4 (the tables print three decimals, so nothing is rounded here)."""
    return str((Decimal(fraction) * 100).quantize(Decimal("0.1")))


def one(d):
    return str(Decimal(d).quantize(Decimal("0.1")))


def rows_html(rows, last_bold=False):
    out = []
    for i, r in enumerate(rows):
        cls = ' class="avg"' if last_bold and i == len(rows) - 1 else ""
        out.append(f"<tr{cls}><td>" + "</td><td class='n'>".join(html.escape(str(c)) for c in r) + "</td></tr>")
    return "\n".join(out)


def facts(tables):
    """Every number the text uses, by name."""
    t1 = {(r["model"], r["mode"]): r for r in read(tables / "t1_cifake_test_metrics.csv")}
    t2 = {(r["model"], r["mode"]): r for r in read(tables / "t2_model_size_and_cost.csv")}
    acc = read(tables / "t3a_crossgen_accuracy.csv")[-1]
    auc = read(tables / "t3b_crossgen_auc.csv")[-1]
    assert acc["model"].startswith("mean") and auc["model"].startswith("mean")
    t3c = {r["statistic"]: r["value"] for r in read(tables / "t3c_crossgen_summary.csv")}

    f = {}
    test = {k: Decimal(v["test_acc_pct"]) for k, v in t1.items()}
    gain = {m: test[(m, "ft")] - test[(m, "fe")] for m in MODELS}
    f["t1"] = rows_html([[m, test[(m, "fe")], test[(m, "ft")], one(gain[m]), t1[(m, "ft")]["auc"],
                          one(Decimal(t2[(m, "ft")]["total_params"]) / 10**6),
                          Decimal(t2[(m, "ft")]["train_time_min"]).quantize(Decimal(1))] for m in MODELS])
    ft = {m: test[(m, "ft")] for m in MODELS}
    f["ft_min"], f["ft_max"] = one(min(ft.values())), one(max(ft.values()))
    f["gain_min"], f["gain_max"] = one(min(gain.values())), one(max(gain.values()))
    cnn = sorted((m for m in MODELS if m != "ViT-B/16"), key=lambda m: ft[m], reverse=True)
    # the sentences below name these models; stop if the tables ever say something else
    assert cnn[:3] == ["VGG19", "DenseNet121", "EfficientNet-B0"] and max(ft, key=ft.get) == "ViT-B/16"
    assert max(gain, key=gain.get) == "VGG19" and min(MODELS, key=lambda m: test[(m, "fe")]) == "VGG19"
    assert max(MODELS, key=lambda m: test[(m, "fe")]) == "ViT-B/16"
    f["vit_lead"] = ft["ViT-B/16"] - ft["VGG19"]
    f["tie"] = ft["VGG19"] - ft["EfficientNet-B0"]
    ceiling = {m for m, _ in t1 if all(t1[(m, md)]["stop_reason"] == "max_epochs" for md in ("fe", "ft"))}
    assert ceiling == {"ResNet50"}
    f["ceiling"] = t1[("ResNet50", "ft")]["max_epochs"]
    f["limit"] = t1[("VGG19", "ft")]["max_epochs"]
    epochs = {m: int(t2[(m, "ft")]["epochs_trained"]) for m in MODELS}
    f["ep_r50"] = epochs.pop("ResNet50")
    f["ep_min"], f["ep_max"] = min(epochs.values()), max(epochs.values())
    split = Counter(r["split"] for r in read(SEM8 / "data" / "cifake_split_seed42.csv"))
    f["n_all"] = f"{sum(split.values()):,}"
    f["n_train"], f["n_val"], f["n_test"] = (f"{split[k]:,}" for k in ("train", "val", "test"))

    f["t3"] = rows_html([[label] + [v for c in ("down32", "direct224")
                                    for v in (pct(acc[f"{c}_{g}"]), auc[f"{c}_{g}"])]
                         for g, label in GENERATORS + [("mean", "Average")]], last_bold=True)
    f["cells"], f["per_gen"] = t3c["cells"], f"{int(t3c['images_per_cell']):,}"
    f["half"] = int(t3c["images_per_cell"]) // 2
    f["ck_min"] = pct(t3c["per_checkpoint_condition_mean_acc_min"])
    f["ck_max"] = pct(t3c["per_checkpoint_condition_mean_acc_max"])
    f["best_cell"] = pct(t3c["acc_max"])
    f["fe_mean"], f["ft_mean"] = (pct(t3c[f"mean_acc_{m}_checkpoints_all_cells"]) for m in ("fe", "ft"))
    f["vit_hours"] = one(sum(Decimal(t2[("ViT-B/16", m)]["train_time_min"]) for m in ("fe", "ft")) / 60)

    cam = [r for r in read(SEM8 / "results" / "gradcam_sign_check.csv") if r["run_id"].startswith("vit_")]
    at = {n: [r for r in cam if r["layer"] == n] for n in ("blocks.11.norm1", "blocks.10.norm1")}
    empty = {n: sum(r["map_empty"] == "True" for r in rs) for n, rs in at.items()}
    assert empty["blocks.10.norm1"] == 0 and all(r["gallery_layer"] == "True" for r in at["blocks.11.norm1"])
    f["cam_n"], f["cam_empty"] = len(at["blocks.11.norm1"]), empty["blocks.11.norm1"]
    f["cam_empty_shown"] = sum(r["map_empty"] == "True" and r["panel_set"] == "correct"
                               for r in at["blocks.11.norm1"])

    t6 = tables / "t6_ablations.csv"
    if t6.exists():
        name = {"augment: hflip -> none": "No augmentation (224 pixels)",
                "resolution: 224 -> 64": "Input of 64 pixels", "resolution: 224 -> 128": "Input of 128 pixels"}
        data = read(t6)
        base = next(r for r in data if r["status"] == "baseline")
        abl = sorted((r for r in data if r["status"] == "ablation"), key=lambda r: list(name).index(r["varied"]))
        table = [["Main run (flip augmentation, 224 pixels)", base["test_acc_pct"], "", base["auc"]]]
        for r in abl:
            d = Decimal(r["test_acc_pct"]) - Decimal(base["test_acc_pct"])
            table.append([name[r["varied"]], r["test_acc_pct"], f"{d:+}".replace("-", "\u2212"), r["auc"]])
        f["t6"], f["t6_n"], f["t6_note"] = rows_html(table), len(abl), ""
        if any(r["torch_version"] != base["torch_version"] for r in abl):
            f["t6_note"] += " The ablations used another PyTorch version."
        cut = [name[r["varied"]] for r in abl if r["stop_reason"] == "time_budget"]
        if cut:
            f["t6_note"] += f" Cut short by the time limit: {', '.join(cut)}."
    return f


def decisions(f):
    """(question, options, suggestion, needed by). The suggestions are a draft until the team agrees."""
    return [
        ("<b>Input normalisation of the ViT.</b> All five models received images normalised with the "
         "ImageNet mean and standard deviation. The four CNNs expect these values; the ViT's pretrained "
         "weights expect 0.5 for both. The effect on the ViT's accuracy is not known.",
         f"(a) Repeat the two ViT runs with the expected values: about {f['vit_hours']} hours of free "
         "Kaggle GPU time if they run as long as before, then repeat the ViT's test on unseen generators "
         "and its heat maps. The new results are used, better or worse.<br>"
         "(b) Keep the present runs and state this as a limitation.",
         "(a). The ViT's lead is a main result and the cost is low.", "Week 4"),
        ("<b>Heat maps of the ViT.</b> At the final block, "
         f"{f['cam_empty']} of {f['cam_n']} maps are empty and the rest are too sparse to rely on; one "
         "block earlier, no map is empty (Figure 2).",
         "(a) Redraw the ViT maps one block earlier: same method, no GPU time.<br>"
         "(b) Keep the present maps and state the limitation.<br>"
         "(c) Add an attention-based method, which is new to the project.",
         "(a), stating in the report why the layer was changed. If the ViT is trained again (decision 1), "
         "the check is repeated on the new model.", "Week 4"),
        ("<b>Demonstration program.</b> The synopsis leaves its exact scope to be agreed.",
         "(a) A program on the team's laptop: choose an image; it shows the label, the confidence and "
         "the heat map.<br>(b) Something larger; a deployed web or phone app is outside the project's scope.",
         "(a), using CIFAKE-style images, plus a few images from an unseen generator to show the "
         "limitation openly.", "Week 4"),
        ("<b>Rules for the ETMJ100 report.</b> The team does not have the Semester 8 guidelines yet.",
         "Needed: report format and page limit; plagiarism limit (Semester 7: 15% in the guidelines, 10% "
         "asked of the team); dates of the progress review, the report upload and the viva; whether an offer "
         "letter, a project diary and a statement on the use of AI tools are required; form and signatures "
         "of the weekly reports.",
         "Until then, the Semester 7 (ETMN100) rules are followed.", "Week 5"),
    ]


def body(f):
    if "t6" in f:
        done = {1: "one", 2: "two", 3: "all three"}[f["t6_n"]]
        status = ("three ablation runs, each repeating the main fine-tuned ResNet50 run with one setting "
                  f"changed, were launched on Kaggle in Week 2; the results of {done} are in Table 3.")
        ablation = f"""
<h3>Effect of augmentation and input size (ablation runs)</h3>
<p class="cap">Table 3. Fine-tuned ResNet50 with one setting changed at a time (CIFAKE test set).{f['t6_note']}</p>
<table class="num"><tr><th>Run</th><th>Test accuracy (%)</th><th>Change (points)</th><th>ROC-AUC</th></tr>
{f['t6']}</table>"""
    else:
        status = ("three ablation runs, each repeating the main fine-tuned ResNet50 run with one setting "
                  "changed (no augmentation; input of 64 pixels; input of 128 pixels), were launched on Kaggle "
                  "in Week 2. Their results are not in the tables yet, so none is reported here.")
        ablation = ""
    n_dec = {3: "Three", 4: "Four", 5: "Five"}[len(decisions(f))]
    dec_no = 4 if "t6" in f else 3
    dec = "\n".join(f"<tr><td class='num'>{i}</td><td>{q}</td><td>{o}</td><td>{s}</td><td>{w}</td></tr>"
                    for i, (q, o, s, w) in enumerate(decisions(f), 1))
    return f"""
<h1>Results Summary for the Project Guide</h1>
<p class="meta"><b>Major Project (ETMJ100), Group 148:</b> Rohit Yadav, Vishal, Hardik Mehlawat.
<b>Guide:</b> Dr. Richa Gupta<br>
<b>Project:</b> Deep Learning for AI-Generated Image Detection: A Review of CNN, Vision Transformer, and
Explainable Approaches<br>
<b>Prepared:</b> {PREPARED}, for the results review planned for {MEETING}</p>

<p class="lead">On the CIFAKE test set, every fine-tuned model separates real from AI-generated images with
{f['ft_min']} to {f['ft_max']}% accuracy, and the Vision Transformer (ViT-B/16) is the best (Table 1). On images from
four generators that the models never saw, all of them drop to the level of guessing (Table 2). {n_dec} points need
the guide's decision (Section 4, Table {dec_no}).</p>

<h2>1. Where the project stands</h2>
<ul>
<li><b>Completed between August and October 2026</b>, on the guide's instruction of 15 August: ten training runs (five
models, each in two modes; three runs were repeated with a limit of {f['ceiling']} epochs instead of {f['limit']}), the
test on unseen generators ({f['cells']} evaluations), the Grad-CAM heat maps, the result tables and figures, and a first draft of the experimental paper.</li>
<li><b>This semester:</b> {status}</li>
<li><b>Next:</b> the demonstration program (Weeks 4 and 5) and the project report (Weeks 5 to 10); the full
report reaches the guide in Week 10 (15 to 21 February).</li>
</ul>

<h2>2. Results</h2>
<p>CIFAKE holds {f['n_all']} images of 32 &times; 32 pixels: half are photographs and half were made by one generator,
Stable Diffusion v1.4. Training used {f['n_train']} of them, validation {f['n_val']} and testing {f['n_test']}.</p>
<h3>Accuracy on the CIFAKE test set ({f['n_test']} images)</h3>
<p class="cap">Table 1. The five models in both modes. Feature extraction: the pretrained network is frozen and
only a new output layer is trained. Fine-tuning: all layers are trained. The last three columns are for
fine-tuning ({f['ep_r50']} epochs for ResNet50, {f['ep_min']} to {f['ep_max']} for the others).</p>
<table class="num">
<tr><th>Model</th><th>Feature extraction (%)</th><th>Fine-tuning (%)</th><th>Gain (points)</th><th>ROC-AUC</th>
<th>Parameters (million)</th><th>Training time (min)</th></tr>
{f['t1']}
</table>
<ul>
<li>Fine-tuning helps every model, by {f['gain_min']} to {f['gain_max']} points. VGG19 gains the most: it is the
weakest model when frozen and the best CNN when fine-tuned.</li>
<li>ViT-B/16 is the best model in both modes. Fine-tuned, it is {f['vit_lead']} points ahead of VGG19.</li>
<li>Fine-tuned VGG19, DenseNet121 and EfficientNet-B0 lie within {f['tie']} points of each other. With one run
each, this is treated as a tie.</li>
</ul>

<h3>Images from generators not used in training</h3>
<p class="cap">Table 2. Average of the ten trained models on {f['per_gen']} images per generator ({f['half']} real,
{f['half']} generated) from a public subset of the GenImage benchmark, prepared in two ways. Guessing gives an
accuracy of 50% and an AUC of 0.50.</p>
<table class="num">
<tr><th rowspan="2">Generator</th><th colspan="2" class="group">Reduced to 32 &times; 32 first, as in CIFAKE</th>
<th colspan="2" class="group">Resized directly to 224 &times; 224</th></tr>
<tr><th>Accuracy (%)</th><th>ROC-AUC</th><th>Accuracy (%)</th><th>ROC-AUC</th></tr>
{f['t3']}
</table>
<ul>
<li>No model works on these images. Averaged over the four generators, each model scores between {f['ck_min']}
and {f['ck_max']}% in either preparation; the best result on a single generator is {f['best_cell']}%.</li>
<li>Fine-tuning does not help here: {f['ft_mean']}% on average, against {f['fe_mean']}% for the frozen models.</li>
</ul>
{ablation}
<div class="keep"><h3>Heat maps (Grad-CAM)</h3>
<ul>
<li>For the four CNNs the highlighted region is mostly the pictured object and sometimes the background
(Figure 1).</li>
<li>For the ViT, {f['cam_empty']} of {f['cam_n']} maps came out empty. The problem has been traced to one layer:
at the final block, the sum that Grad-CAM computes is negative at every position for these images, and Grad-CAM shows
only positive values. One block earlier, the same method gives maps for all {f['cam_n']} images (Figure 2); their
reliability is untested.</li>
</ul></div>

<h2>3. What the results do not show</h2>
<ul>
<li><b>One run per setting.</b> All runs use the same random seed, so small differences could change with another
seed.</li>
<li><b>The ViT's lead is not proof of a better architecture.</b> Its pretrained weights were first trained on a
larger dataset (ImageNet-21k), it was trained here with a different optimiser and, compared with three of the four
CNNs, a smaller batch size, and its input normalisation does not match its pretrained weights (decision 1).</li>
<li><b>The test on unseen generators changes more than the generator.</b> Picture content, image size and file
format change as well. The test shows that the models fail there, not why.</li>
<li><b>ResNet50 may be slightly underrated.</b> It reached its {f['ceiling']}-epoch limit in both modes, still
improving slowly.</li>
</ul>

<h2>4. Decisions needed from the guide</h2>
<p class="cap">Table {dec_no}. Open decisions, with the team's suggestion.</p>
<table class="dec">
<tr><th></th><th>Question</th><th>Options</th><th>Suggestion</th><th>Needed by</th></tr>
{dec}
</table>

<h2>5. For information</h2>
<ul>
<li>CIFAKE's Kaggle page publishes the dataset under MIT licence terms and requires users to cite the CIFAKE paper and
the CIFAR-10 report; its images are shown with that credit. The CIFAR-10 page itself states no licence.</li>
<li>The research paper follows the report; its form and venue will be decided with the guide, as stated in the
synopsis.</li>
</ul>

<div class="figs">
<img src="f5_gradcam_correct.jpg">
<p class="cap"><b>Figure 1.</b> Heat maps of the five fine-tuned (ft) models on the same eight correctly classified
test images. Warm colours mark the regions that counted most for the decision; fake means AI-generated. The ViT
row (final block) should not be read this way: {f['cam_empty_shown']} of its eight maps are empty, and the others show
only the scattered positive points of a mostly negative sum.</p>
<img src="gradcam_vit_layer_check.jpg">
<p class="cap"><b>Figure 2.</b> Heat maps of the fine-tuned ViT at its final block and one block earlier, on the same
images: eight classified correctly (upper two rows) and eight misclassified (lower two rows).</p>
<p class="cap">Images in both figures: CIFAKE test set (Bird and Lotfi, 2024,
https://doi.org/10.1109/ACCESS.2024.3356122); its real images come from CIFAR-10 (Krizhevsky, 2009,
https://www.cs.toronto.edu/~kriz/learning-features-2009-TR.pdf).</p>
</div>
"""


CSS = """
@page { size: A4; margin: 1.5cm 1.8cm 1.5cm; @bottom-center { content: "Page " counter(page) " of " counter(pages);
        font: 8.5pt "Times New Roman", serif; } }
body { font: 10.3pt/1.27 "Times New Roman", Times, serif; color: #000; margin: 0; }
h1 { font-size: 15pt; text-align: center; margin: 0 0 5pt; }
h2 { font-size: 11.8pt; margin: 7.5pt 0 2.5pt; break-after: avoid; }
h3 { font-size: 10.5pt; font-style: italic; margin: 6pt 0 2pt; break-after: avoid; }
p { margin: 3pt 0; }
ul { margin: 2pt 0 3pt; padding-left: 15pt; }
li { margin: 1.2pt 0; }
.meta { border-top: 0.8pt solid #000; border-bottom: 0.8pt solid #000; padding: 3pt 0; font-size: 9.8pt; }
.lead { margin: 6pt 0 2pt; }
.cap { font-size: 9.4pt; margin: 3pt 0 2pt; break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 9.5pt; line-height: 1.18; break-inside: avoid; }
th, td { border: 0.6pt solid #555; padding: 1.6pt 5pt; vertical-align: top; text-align: left; }
th { background: #e6e6e6; }
td.n { text-align: right; }
tr.avg td { font-weight: bold; }
table.num th:not(:first-child) { text-align: right; } table.num td:first-child { white-space: nowrap; }
table.num tr:nth-child(2) th { text-align: right; }
table.num th.group { text-align: center; }
.keep { break-inside: avoid; }
table.dec { break-inside: auto; }
table.dec tr { break-inside: avoid; }
table.dec th:nth-child(1) { width: 3%; } table.dec th:nth-child(2) { width: 33%; }
table.dec th:nth-child(3) { width: 34%; } table.dec th:nth-child(4) { width: 21%; }
.figs { break-before: page; }
.figs img { width: 100%; display: block; margin: 0 0 2pt; }
.figs .cap { margin-bottom: 7pt; }
"""


def apostrophes(text):
    return re.sub(r"(?<=\w)'(?=\w)", "\u2019", text)


def render(page, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        src = Path(tmp) / "summary.html"
        src.write_text(page, encoding="utf-8", newline="\n")
        for name in re.findall(r'<img src="(\w+)\.jpg">', page):      # JPEG: the PNGs give an 8 MB PDF
            Image.open(SEM8 / "figures" / f"{name}.png").convert("RGB").save(Path(tmp) / f"{name}.jpg",
                                                                             quality=88)
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--user-data-dir=" + str(Path(tmp) / "profile"), "--print-to-pdf=" + str(out),
                        src.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            if out.exists() and out.stat().st_size:
                break
            time.sleep(0.2)


def verify(out, f):
    """Selectable text, embedded fonts, and no number that facts() did not read or NOT_RESULTS explain."""
    def tool(*cmd):
        return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    pages = int(re.search(r"^Pages:\s+(\d+)", tool("pdfinfo", str(out)), re.M).group(1))
    fonts = tool("pdffonts", str(out)).splitlines()[2:]
    text = tool("pdftotext", "-enc", "UTF-8", "-layout", str(out), "-")
    problems = [f"{pages} pages; keep it to {MAX_PAGES}"] if pages > MAX_PAGES else []
    if "Results Summary for the Project Guide" not in text:
        problems.append("no selectable text")
    if not fonts or any(line.split()[-5] != "yes" for line in fonts):      # columns: emb sub uni object ID
        problems.append("a font is not embedded")
    known = {check_numbers.fmt(Decimal(t.replace(",", "")))
             for t in re.findall(r"\d[\d,]*(?:\.\d+)?", " ".join(map(str, f.values())))}
    known |= set(NOT_RESULTS) | {str(i) for i in range(11)}
    prose = re.sub(r"ETM[NJ]100|Page \d+ of \d+", "", text).replace("\u2212", " ").replace("+", " ")
    problems += [f"number without a source: {tok!r} in {ctx[:90]!r}"
                 for _, tok, ctx, kind in check_numbers.prose_tokens(prose)
                 if kind == "version" or check_numbers.fmt(Decimal(tok)) not in known]
    if problems:
        raise SystemExit(f"{out}:\n  " + "\n  ".join(problems))
    print(f"{pages} pages, {out.stat().st_size // 1024} KB, text selectable, fonts embedded, no unknown number "
          "(what this misses: see the docstring)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tables", type=Path, default=SEM8 / "results" / "tables")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    out = a.out.resolve()
    if out == OUT:
        if a.tables != ap.get_default("tables"):
            ap.error("--tables is a layout test: give --out as well")
        if out.exists():
            raise SystemExit(f"{out} exists and is not overwritten: raise VERSION, or delete the file if nobody has "
                             "been given it yet")
    f = facts(a.tables)
    page = (f"<!DOCTYPE html>\n<html lang='en'><head><meta charset='utf-8'><title>Results summary, Group 148</title>"
            f"<style>{CSS}</style></head><body>{apostrophes(body(f))}</body></html>\n")
    draft = out.with_suffix(".unchecked.pdf")      # gets the real name only once verify() has passed
    render(page, draft)
    verify(draft, f)
    draft.replace(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
