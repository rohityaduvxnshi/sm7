"""Semester 8 WPR data: one entry per project week. Edited by hand each week, then:

    python make_wpr.py --pdf N

Rules (CLAUDE.md section 7):
- work_done reports only work actually done in week N, each claim traceable to an artefact in the
  repository. Write it at the end of the week; a mid-week draft may describe only work already
  completed, and is extended (and the PDF re-rendered) if more is done before the week ends.
- rows are cumulative: a week lists only the status rows that changed since the week before.
- target is the plan made at the start of the semester (synopsis schedule, Table 2); it may be
  revised, but never back-filled to match what happened.
"""
from datetime import date

START = date(2026, 12, 14)          # Amizone: commencement 14/12/2026
END = date(2027, 3, 12)             # Amizone: completion 12/03/2027 (89 days)
N_WEEKS = 13                        # W1-W12 Monday-Sunday; W13 = Mon 8 - Fri 12 Mar 2027

# Week numbers whose PDF has been uploaded to Amizone. make_wpr.py never re-renders these: a
# submitted PDF is never overwritten (CLAUDE.md section 8). Add a week the day it is uploaded.
SUBMITTED = {1}                     # WPR 1 uploaded (Rohit, confirmed 30 Dec 2026)

TITLE = ("Deep Learning for AI-Generated Image Detection: A Review of CNN, Vision Transformer, "
         "and Explainable Approaches")

FIXED_ROWS = {
    "Students Name": "Rohit Yadav, Vishal, Hardik Mehlawat (Group 148)",
    "Roll no.": "472 (Rohit), 568 (Vishal), 449 (Hardik)",
    "Enrollment no.": "A2305223472 (Rohit), A2305223568 (Vishal), A2305223449 (Hardik)",
    "Project Title finalized, if Yes, give name, if NO, give reason": "Yes — " + TITLE,
}

WEEKS = [
    {
        "n": 1,
        "target": "Register the Major Project on Amizone, prepare the project synopsis with the "
                  "Semester 8 schedule, and check the state of the implementation started in "
                  "Semester 7.",
        "rows": {
            "Synopsis submitted": "Prepared in the official format (16 December 2026); submission "
                                  "pending",
            "Literature review": "Complete in Semester 7 (48 primary studies, 73 verified "
                                 "references)",
            "Technical & Economical Feasibility": "Feasible at no cost: Kaggle free-tier GPU "
                                                  "(Tesla T4), team laptop, open-source software, "
                                                  "public datasets",
            "Bill of Material": "Nil (no hardware or software purchased)",
            "Project Progress Schedule (PERT Chart)": "13-week schedule with week chart, in the "
                                                      "synopsis",
            "Design of critical components": "Complete (August–October 2026, on the guide's "
                                             "instruction): experiment protocol, one configuration "
                                             "file per run, results logging, evaluation pipeline",
            "Fabrication work (give %)": "N/A (software project)",
            "Experimental work (give %)": "About 85%: training matrix (10 runs + 3 repeats), "
                                          "cross-generator evaluation and Grad-CAM galleries done "
                                          "(August–October 2026; ViT maps partly empty); 3 "
                                          "ablation runs not yet run",
            "Result and Analysis": "Tables and figures generated from the run logs (October 2026); "
                                   "ablation results and report analysis pending",
            "Report writing": "Experimental paper draft v1 (October 2026) as source material; "
                              "major project report not started",
        },
        "work_done": (
            "The Major Project (ETMJ100) is registered on Amizone for 14 December 2026 to 12 March "
            "2027 (89 days) under the Semester 7 project title; approval is pending. The project "
            "synopsis was prepared in the official format, with the abstract, methodology, hardware "
            "and software requirements, justification, a week-by-week schedule for the 13 project "
            "weeks and eleven references. The implementation begun in Semester 7 on the guide's "
            "instruction of 15 August 2026 was checked again: the built-in checks of the data "
            "loading, result merging and table scripts pass, and the result tables and the first "
            "draft of the experimental paper were regenerated from the logged runs without any "
            "change. Complete before this window (August\u2013October 2026): the development "
            "environment and fixed data split, the ten-run training matrix with three repeat runs, "
            "the cross-generator evaluation on four unseen generators, the Grad-CAM galleries and "
            "the result tables and figures. The check also found that all five models were given "
            "inputs normalised with ImageNet statistics, while the pretrained Vision Transformer "
            "weights expect different values; whether to report this as a limitation or repeat the "
            "two Vision Transformer runs is to be decided with the guide. Remaining, scheduled over "
            "the 13 weeks: the three ablation runs, the demonstration program, the major project "
            "report and the presentation; the research paper follows the report."
        ),
    },
    {
        "n": 2,
        "target": "Launch the three ResNet50 ablation runs on Kaggle (augmentation off; input "
                  "resolution 64 and 128 pixels).",
        # Source: Rohit confirmed on 30 Dec 2026 that the ablation runs were launched on Kaggle
        # during 21-27 Dec; no result had been merged into the repo by then (runs.csv: 13 rows).
        "rows": {
            "Experimental work (give %)": "About 85%: training matrix (10 runs + 3 repeats), "
                                          "cross-generator evaluation and Grad-CAM galleries done "
                                          "(August–October 2026; ViT maps partly empty); "
                                          "3 ablation runs launched on Kaggle, results awaited",
        },
        "work_done": (
            "The three ablation runs planned for this week were launched on Kaggle. Each repeats "
            "the main ResNet50 fine-tuning run with exactly one setting changed: data augmentation "
            "switched off, input resolution of 64 pixels, and input resolution of 128 pixels. The "
            "data split, random seed, optimiser, learning rate and stopping rule are the same as in "
            "the main run, so each run differs from it in one setting only. The runs use the two "
            "session notebooks prepared earlier, one for the "
            "augmentation run and one for the two resolution runs, and each run has its own time "
            "limit so that it stops cleanly and keeps its best checkpoint instead of being cut off "
            "by the Kaggle session limit. The results had not been brought back into the project "
            "repository by the end of the week, so no ablation results are reported here. Merging "
            "them, regenerating the result tables and figures, and preparing a results summary for "
            "the guide are planned for Week 3."
        ),
    },
    {"n": 3, "target": "Merge the ablation results, regenerate the result tables and figures, and "
                       "prepare a results summary for the guide."},
    {"n": 4, "target": "Review the results with the guide and settle the open decisions (Grad-CAM "
                       "method and input normalisation for the ViT, dataset licence, demonstration "
                       "scope, report format); start the demonstration program."},
    {"n": 5, "target": "Complete the demonstration program (image in; label, confidence and "
                       "Grad-CAM map out) and start the report with the introduction and "
                       "literature-summary chapters."},
    {"n": 6, "target": "Write the requirements and design chapters of the report; review and edit "
                       "the first chapters."},
    {"n": 7, "target": "Write the implementation and results chapters; continue reviewing and "
                       "editing the chapters."},
    {"n": 8, "target": "Complete the results and discussion chapters; continue reviewing and "
                       "editing the chapters."},
    {"n": 9, "target": "Write the conclusion and appendices and assemble the full report in the "
                       "Amity format; continue reviewing and editing the chapters."},
    {"n": 10, "target": "Finish reviewing and editing the chapters, run the plagiarism pre-check and "
                        "give the full report to the guide."},
    {"n": 11, "target": "Guide review of the report; make the corrections."},
    {"n": 12, "target": "Prepare the presentation slides, rehearse the demonstration and finalise "
                        "the report formatting."},
    {"n": 13, "target": "Assemble the submission pack (report PDF and source, WPRs, demonstration) "
                        "and prepare for the viva."},
]
