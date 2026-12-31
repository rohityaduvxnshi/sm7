"""Why some ViT Grad-CAM panels are empty: the map BEFORE Grad-CAM's ReLU, layer by layer.

    python code/gradcam_sign_check.py       (from sem8_major/; under a minute on the laptop)

Grad-CAM weights each channel by its mean gradient, sums over channels, keeps only the positive part
(ReLU) and scales it to its maximum, so a sum that is negative at every position gives an all-zero
map. This script puts the 16 committed gallery images of a run (figures/gradcam/<run_id>/) through
the same pytorch-grad-cam class, target class (the predicted one) and preprocessing as
code/gradcam.py, and records the sum before the ReLU:
  - fine-tuned ViT-B/16 at the first normalisation layer of all 12 blocks; the committed gallery
    uses the last one, blocks.11.norm1;
  - fine-tuned EfficientNet-B0 at its gallery layer, as a control (same code, a CNN).
Needs the checkpoints (gitignored) and a local data/cifake, so unlike make_tables.py and
make_figures.py it cannot run from a clean checkout.

Writes results/gradcam_sign_check.csv, one row per (run, layer, image): positions = cells of the map,
positive_positions = cells where the sum is above zero, sum_min / sum_max, gradient_l2 (a zero here
would mean a broken gradient instead), map_empty. And figures/gradcam_vit_layer_check.png: the ViT
maps at the gallery layer and one block earlier, on the same 16 images.
"""

import csv
from pathlib import Path

import numpy as np
import timm
import torch
import yaml

import data
from gradcam import denormalize, overlay_name, target_layer, vit_reshape

VIT, CONTROL = "vit_base_patch16_224_ft_20260825-1522", "efficientnet_b0_ft_20260823-0427"
OUT_CSV = Path("results/gradcam_sign_check.csv")
OUT_FIG = Path("figures/gradcam_vit_layer_check.png")
SHOWN = ("blocks.11.norm1", "blocks.10.norm1")     # gallery layer, one block earlier
NAME = {0: "real", 1: "fake"}


def gallery_images(run_id, split_file):
    """(panel_set, relative_path, label) of the committed overlays, in the order of figure f5: the
    shared list for the correct images, then real before fake for the misclassified ones."""
    by_name = {overlay_name(rel): (rel, label)
               for rel, label in data._read_split(split_file, None)["test"]}
    shared = Path("results/gradcam_shared_list.txt").read_text(encoding="utf-8").split("\n")
    root = Path("figures/gradcam") / run_id
    correct = [by_name[overlay_name(rel)] for rel in shared if rel]
    if {overlay_name(rel) for rel, _ in correct} != {p.name for p in (root / "correct").glob("*.png")}:
        raise SystemExit(f"{root}/correct does not hold exactly the shared list")
    wrong = sorted((by_name[p.name] for p in (root / "incorrect").glob("*.png")),
                   key=lambda r: (r[1], r[0]))
    return [("correct", *r) for r in correct] + [("incorrect", *r) for r in wrong]


def check_run(run_id, data_root="data/cifake"):
    from pytorch_grad_cam import GradCAM
    from pytorch_grad_cam.utils.image import scale_cam_image

    class RawGradCAM(GradCAM):
        """GradCAM that also keeps, per layer, the sum it is about to pass to its ReLU."""
        def get_cam_image(self, input_tensor, layer, targets, activations, grads, *a, **k):
            cam = super().get_cam_image(input_tensor, layer, targets, activations, grads, *a, **k)
            self.raw.append((cam[0], float(np.linalg.norm(grads))))
            return cam

    run_dir = Path("results") / run_id
    cfg = yaml.safe_load((run_dir / "config_used.yaml").read_text(encoding="utf-8"))
    model = timm.create_model(cfg["model"], pretrained=False, num_classes=2)
    model.load_state_dict(torch.load(run_dir / "best.pt", map_location="cpu", weights_only=True))
    gallery = target_layer(model, cfg["model"])
    is_vit = cfg["model"].startswith("vit")
    layers = {n: m for n, m in model.named_modules()
              if m is gallery or (is_vit and n.startswith("blocks.") and n.endswith(".norm1"))}
    cam = RawGradCAM(model=model, target_layers=list(layers.values()),
                     reshape_transform=vit_reshape if is_vit else None)
    tf = data._transforms(cfg["resolution"], "none")

    rows, maps = [], {}
    for kind, rel, label in gallery_images(run_id, cfg["data"]["split_file"]):
        x = data._ImageList(data_root, [(rel, label)], tf)[0][0]
        cam.raw = []
        cam(input_tensor=x.unsqueeze(0), targets=None)          # None = the predicted class
        pred = int(cam.outputs[0].argmax())
        if (pred == label) != (kind == "correct"):
            raise SystemExit(f"{run_id} {rel}: predicted {NAME[pred]}, but the committed gallery "
                             f"files it under {kind}")
        for (name, module), (raw, grad_l2) in zip(layers.items(), cam.raw, strict=True):
            rows.append({"run_id": run_id, "layer": name, "gallery_layer": module is gallery,
                         "panel_set": kind, "relative_path": rel, "true_label": NAME[label],
                         "predicted": NAME[pred], "positions": raw.size,
                         "positive_positions": int((raw > 0).sum()), "sum_min": f"{raw.min():.4f}",
                         "sum_max": f"{raw.max():.4f}", "gradient_l2": f"{grad_l2:.4f}",
                         "map_empty": bool(raw.max() <= 0)})
            # the library's own two steps after the ReLU: resize and scale, then scale again
            heat = scale_cam_image(scale_cam_image(np.maximum(raw, 0)[None], (cfg["resolution"],) * 2))[0]
            maps[(name, kind, rel)] = (denormalize(x), label, pred, heat)
    for name in layers:
        r = [x for x in rows if x["layer"] == name]
        print(f"  {run_id} {name}: {sum(x['map_empty'] for x in r)} of {len(r)} maps empty; positive "
              f"cells {min(x['positive_positions'] for x in r)}-{max(x['positive_positions'] for x in r)}"
              f" of {r[0]['positions']}")
    return rows, maps


def draw(maps):
    """4 rows of 8: correct and misclassified images, each at the gallery layer and one block earlier."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from pytorch_grad_cam.utils.image import show_cam_on_image
    from make_figures import COL_IN, SAVE       # same width, font and save settings as f1..f5

    lines = [(kind, layer) for kind in ("correct", "incorrect") for layer in SHOWN]
    fig, axes = plt.subplots(len(lines), 8, figsize=(COL_IN, 4.1), constrained_layout=True)
    for i, (kind, layer) in enumerate(lines):
        keys = [k for k in maps if k[0] == layer and k[1] == kind]
        for ax, key in zip(axes[i], keys, strict=True):
            image, label, pred, heat = maps[key]
            ax.imshow(show_cam_on_image(image, heat, use_rgb=True))
            ax.set_xticks([])
            ax.set_yticks([])
            if layer == SHOWN[0]:
                ax.set_title(f"{NAME[label]} / {NAME[pred]}", fontsize=6.5, pad=2)
        axes[i, 0].set_ylabel("final block" if layer == SHOWN[0] else "one block\nearlier", fontsize=7)
    fig.suptitle("Grad-CAM on the fine-tuned ViT-B/16 at two layers (panel title = true / predicted class)")
    fig.savefig(OUT_FIG, **SAVE)
    plt.close(fig)


def main():
    vit_rows, maps = check_run(VIT)
    rows = vit_rows + check_run(CONTROL)[0]
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    draw(maps)
    print(f"wrote {OUT_CSV} ({len(rows)} rows) and {OUT_FIG}")


if __name__ == "__main__":
    main()
