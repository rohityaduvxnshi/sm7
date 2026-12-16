"""Semester 8 (Major Project, ETMJ100) weekly progress reports.

weeks.py holds one entry per project week (13 weeks, 14 Dec 2026 - 12 Mar 2027). This script writes
wpr_weekNN.html for every week in the layout of the official one-page proforma (replicated for
Semester 7 in sem7_minor/wpr/), and with --pdf N renders week N with headless Edge to
sem8_major/submission/pdf/G148_Sem8_WPR_WeekNN.pdf, then checks the PDF.

A week is rendered only after its work_done text has been written: a WPR reports work that has
happened and can be traced to the repository (CLAUDE.md section 7, rule 2). Until then its HTML
carries a visible placeholder and --pdf refuses it.

    python make_wpr.py            write all 13 HTML files
    python make_wpr.py --pdf 1    also render week 1 to PDF and check it
"""
import argparse
import html
import os
import re
import subprocess
import sys
import time
from datetime import timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import weeks as W  # noqa: E402

PDF_DIR = os.path.normpath(os.path.join(HERE, "..", "submission", "pdf"))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PLACEHOLDER = "[TO BE WRITTEN AFTER THE WEEK ENDS, FROM WHAT WAS ACTUALLY DONE]"

ROW_LABELS = [
    "Students Name", "Roll no.", "Enrollment no.",
    "Project Title finalized, if Yes, give name, if NO, give reason",
    "Synopsis submitted", "Literature review", "Technical & Economical Feasibility",
    "Bill of Material", "Project Progress Schedule (PERT Chart)", "Design of critical components",
    "Fabrication work (give %)", "Experimental work (give %)", "Result and Analysis",
    "Report writing",
]

PAGE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>WPR {n}</title>
<style>
  @page {{ size: A4; margin: 1.0cm 2.2cm; }}
  body {{ font-family: "Times New Roman", Times, serif; font-size: 10pt; color: #000; margin: 0; }}
  .center {{ text-align: center; }}
  .title {{ font-size: 14pt; font-weight: bold; }}
  .sub {{ font-weight: bold; }}
  table {{ border-collapse: collapse; width: 100%; }}
  td {{ border: 1px solid #000; padding: 1px 7px; vertical-align: top; line-height: 1.08; }}
  .gray {{ background: #d9d9d9; font-weight: bold; }}
  .lbl {{ font-weight: bold; width: 45%; }}
  .b {{ font-weight: bold; }}
  .caption {{ text-align: center; font-weight: bold; font-style: italic; margin: 6px 0 3px 0; }}
  .todo {{ color: #b00000; font-weight: bold; }}
</style>
</head>
<body>

<div class="center title">Weekly Progress Report</div>
<div class="center sub">Amity School of Engineering &amp; Technology</div>
<div class="center sub">B. Tech: Program</div>
<div style="height: 8px;"></div>

<table>
  <tr>
    <td class="b" style="width: 35%;">WPR No: {n}</td>
    <td class="b">Duration: {duration}</td>
  </tr>
</table>

<div class="caption">Weekly Progress Report (WPR) for Major Project</div>

<table>
  <tr><td colspan="2" class="gray center">To be filled by Students</td></tr>
{rows}
  <tr><td class="lbl" style="height: 24px;">Signature of students</td><td></td></tr>
  <tr><td colspan="2" class="gray">Work done in this week</td></tr>
  <tr><td colspan="2">{work_done}</td></tr>
  <tr><td colspan="2" class="gray center">To be filled by Guide (strike off whichever is not applicable)</td></tr>
  <tr><td colspan="2"><span class="b">Performance of students is satisfactory</span>&nbsp;&nbsp;&nbsp;&nbsp;[&nbsp;&nbsp;]</td></tr>
  <tr><td colspan="2">Performance of students is unsatisfactory&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;[&nbsp;&nbsp;]</td></tr>
  <tr><td colspan="2">A warning to be issued to student(s) (Name) ____________________________</td></tr>
  <tr><td colspan="2">Student was not well (Name) ____________________________</td></tr>
  <tr>
    <td class="b">Date: {date}</td>
    <td class="b">Signature of Guide</td>
  </tr>
  <tr><td style="height: 22px;"></td><td></td></tr>
</table>

<p class="b" style="margin-top: 6px;">Date: {date}</p>

</body>
</html>
"""


def long_date(d):
    return "%d %s %d" % (d.day, d.strftime("%B"), d.year)


def week_dates(n):
    """Week n runs Monday-Sunday from 14 Dec 2026; week 13 stops at the window end, Fri 12 Mar 2027.
    The WPR is due on the Wednesday after its week (the Semester 7 rule, carried over)."""
    start = W.START + timedelta(days=7 * (n - 1))
    end = min(start + timedelta(days=6), W.END)
    due = start + timedelta(days=9)
    return start, end, due


def resolved_rows(n):
    """Status rows are cumulative: each week starts from the previous week's values."""
    rows = dict(W.FIXED_ROWS)
    for wk in W.WEEKS:
        if wk["n"] > n:
            break
        rows.update(wk.get("rows", {}))
    return rows


def page(wk):
    n = wk["n"]
    start, end, due = week_dates(n)
    rows = resolved_rows(n)
    missing = [l for l in ROW_LABELS if l not in rows]
    assert not missing, "week %d has no value for %s" % (n, missing)
    row_html = "\n".join('  <tr><td class="lbl">%s</td><td>%s</td></tr>'
                         % (html.escape(l), html.escape(rows[l])) for l in ROW_LABELS)
    done = wk.get("work_done", "").strip()
    work = html.escape(done) if done else '<span class="todo">%s</span> Planned target: %s' % (
        html.escape(PLACEHOLDER), html.escape(wk["target"]))
    return PAGE.format(n=n, duration="%s &ndash; %s" % (long_date(start), long_date(end)),
                       rows=row_html, work_done=work, date=long_date(due))


def render(n):
    wk = W.WEEKS[n - 1]
    assert wk["n"] == n
    if not wk.get("work_done", "").strip():
        raise SystemExit("week %d has no work_done text yet: write it in weeks.py after the week, "
                         "from what was actually done, then render" % n)
    if n in W.SUBMITTED:
        raise SystemExit("WPR %d was uploaded to Amizone; a submitted PDF is never overwritten "
                         "(CLAUDE.md section 8)" % n)
    src = os.path.join(HERE, "wpr_week%02d.html" % n)
    os.makedirs(PDF_DIR, exist_ok=True)
    out = os.path.join(PDF_DIR, "G148_Sem8_WPR_Week%02d.pdf" % n)
    if os.path.exists(out):
        os.remove(out)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf=" + out, "file:///" + src.replace("\\", "/")],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        if os.path.exists(out) and os.path.getsize(out) > 0:
            break
        time.sleep(0.2)
    info = subprocess.run(["pdfinfo", out], capture_output=True, text=True, check=True).stdout
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    text = subprocess.run(["pdftotext", "-layout", out, "-"], capture_output=True, text=True,
                          check=True, encoding="utf-8").stdout
    problems = []
    if pages != 1:
        problems.append("%d pages, the proforma is one page" % pages)
    if "WPR No: %d" % n not in text:
        problems.append("no selectable 'WPR No: %d' text" % n)
    if PLACEHOLDER in text:
        problems.append("placeholder text in the PDF")
    if problems:
        raise SystemExit("%s: %s" % (out, "; ".join(problems)))
    print("rendered %s (1 page, text selectable)" % out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", type=int, action="append", default=[], help="render this week to PDF")
    args = ap.parse_args()
    assert [wk["n"] for wk in W.WEEKS] == list(range(1, W.N_WEEKS + 1))
    for wk in W.WEEKS:
        with open(os.path.join(HERE, "wpr_week%02d.html" % wk["n"]), "w", encoding="utf-8",
                  newline="\n") as f:
            f.write(page(wk))
    print("wrote wpr_week01.html .. wpr_week%02d.html" % W.N_WEEKS)
    for n in args.pdf:
        render(n)


if __name__ == "__main__":
    main()
