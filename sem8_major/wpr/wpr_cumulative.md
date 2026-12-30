# Cumulative WPR Log — Semester 8 Major Project (Group 148)

Project: Deep Learning for AI-Generated Image Detection: A Review of CNN, Vision Transformer, and Explainable Approaches
(Major Project ETMJ100; same title as the Semester 7 Minor Project, confirmed by Rohit 16 Dec 2026)
Guide: Dr. Richa Gupta
Project window: 14 December 2026 – 12 March 2027 (89 days, 13 weeks; Amizone registration, approval pending on 16 Dec 2026).
WPRs due on Amizone by the Wednesday after each week — the Semester 7 rule, carried over `[ASSUMED]` until the Semester 8 NTCC calendar says otherwise.
Proforma: the Semester 7 one-page form with the caption "for Major Project" `[ASSUMED]` — replace if the department issues a different Major Project form.

Pipeline: edit `weeks.py` (the week's `work_done` and any status rows that changed; written from completed work only — a mid-week draft is re-rendered if more is done before the week ends; add the week to `SUBMITTED` the day it is uploaded), then `python make_wpr.py --pdf N` → `sem8_major/submission/pdf/G148_Sem8_WPR_WeekNN.pdf` (checked: one page, selectable text). The script refuses a week whose `work_done` is empty.

## Week plan (from the synopsis schedule, Table 2)

| WPR | Week | Due (Wed) | Planned target (weeks.py, = synopsis Table 2) |
|---|---|---|---|
| 1 | 14–20 Dec 2026 | 23 Dec 2026 | Register the Major Project on Amizone, prepare the project synopsis with the Semester 8 schedule, and check the state of the implementation started in Semester 7. |
| 2 | 21–27 Dec 2026 | 30 Dec 2026 | Launch the three ResNet50 ablation runs on Kaggle (augmentation off; input resolution 64 and 128 pixels). |
| 3 | 28 Dec 2026–3 Jan 2027 | 6 Jan 2027 | Merge the ablation results, regenerate the result tables and figures, and prepare a results summary for the guide. |
| 4 | 4–10 Jan 2027 | 13 Jan 2027 | Review the results with the guide and settle the open decisions (Grad-CAM method and input normalisation for the ViT, dataset licence, demonstration scope, report format); start the demonstration program. |
| 5 | 11–17 Jan 2027 | 20 Jan 2027 | Complete the demonstration program (image in; label, confidence and Grad-CAM map out) and start the report with the introduction and literature-summary chapters. |
| 6 | 18–24 Jan 2027 | 27 Jan 2027 | Write the requirements and design chapters of the report; review and edit the first chapters. |
| 7 | 25–31 Jan 2027 | 3 Feb 2027 | Write the implementation and results chapters; continue reviewing and editing the chapters. |
| 8 | 1–7 Feb 2027 | 10 Feb 2027 | Complete the results and discussion chapters; continue reviewing and editing the chapters. |
| 9 | 8–14 Feb 2027 | 17 Feb 2027 | Write the conclusion and appendices and assemble the full report in the Amity format; continue reviewing and editing the chapters. |
| 10 | 15–21 Feb 2027 | 24 Feb 2027 | Finish reviewing and editing the chapters, run the plagiarism pre-check and give the full report to the guide. |
| 11 | 22–28 Feb 2027 | 3 Mar 2027 | Guide review of the report; make the corrections. |
| 12 | 1–7 Mar 2027 | 10 Mar 2027 | Prepare the presentation slides, rehearse the demonstration and finalise the report formatting. |
| 13 | 8–12 Mar 2027 | 17 Mar 2027 | Assemble the submission pack (report PDF and source, WPRs, demonstration) and prepare for the viva. |

## Submitted WPRs

| WPR | Period | Dated | Work reported | Artefacts |
|---|---|---|---|---|
| 1 | 14–20 Dec 2026 | 23 Dec 2026 (uploaded; confirmed by Rohit 30 Dec 2026) | Major Project (ETMJ100) registered on Amizone, 14 Dec 2026 – 12 Mar 2027, approval pending; synopsis prepared in the official format (abstract, methodology, resources, justification, 13-week schedule, 11 references); implementation begun in Sem 7 on the guide's 15 Aug instruction checked again — built-in checks pass, result tables and Paper 2 draft regenerate unchanged; complete before the window (Aug–Oct 2026): environment and split, 10-run matrix + 3 repeat runs, cross-generator evaluation, Grad-CAM galleries (ViT maps partly empty), script-generated tables and figures; found: ViT inputs normalised with ImageNet statistics, not the values its pretrained weights expect — limitation or rerun, to decide with the guide; remaining: 3 ablation runs, demo, major report, presentation; research paper after the report | `submission/pdf/G148_Sem8_Synopsis.pdf`, `submission/source_docx/G148_Sem8_Synopsis.docx`, `submission/build/synopsis/`, `wpr/` (weeks.py, make_wpr.py), `submission/pdf/G148_Sem8_WPR_Week01.pdf`; registration and check record: `implementation_plan.md` (Table 5 S8-1, §9 item 4), CLAUDE.md §13 (16 Dec); ViT finding: `paper2/README.md` item 15, CLAUDE.md §12 item 30 |
| 2 | 21–27 Dec 2026 | 30 Dec 2026 | Three ResNet50 ablation runs (augmentation off; input 64 px; input 128 px; each the main fine-tuning recipe with one setting changed) launched on Kaggle from the session 9 and 10 notebooks, per-run time limits; results not yet merged into the repo, so none reported; merge, table/figure regeneration and results summary carried to Week 3 | `notebooks/phase_a5_s9.ipynb`, `notebooks/phase_a5_s10.ipynb`, `configs/resnet50_ft_{noaug,res64,res128}.yaml`, `submission/pdf/G148_Sem8_WPR_Week02.pdf`; launch confirmed by Rohit 30 Dec 2026 (recorded in `wpr/weeks.py` and CLAUDE.md §13) |
