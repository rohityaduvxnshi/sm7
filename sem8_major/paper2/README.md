# paper2/ — Paper 2 draft (plan §10 phase P1)

The experimental paper: the core of the Semester 8 major project report and the experimental half
of the merged publication. Drafted after gate G6 (every table and figure regenerates from a clean
checkout). Karki et al. (2024) is the structural template (CLAUDE.md §4).

```
sections/00_front.md … 07_backmatter.md   the prose; tables, figures and references appear only as
                                           {{table:<name>|caption}}, {{figure:<name>|caption}}, {{refs}}
build_paper.py                             assembles paper2_draft_v1.md: inserts results/tables/<name>.md
                                           verbatim (caption above, the table's own notes below), links
                                           figures/<name>.png, renders the cited [Cxx] keys from
                                           sem7_minor/references/references.bib; fails on a missing
                                           figure or key, a table/figure not mentioned in the body before
                                           it appears, a numbering gap, or first mentions out of order
check_numbers.py                           checks that every number in the assembled prose coincides with
                                           a value in the generated tables or committed results CSVs (or a
                                           rounding of one), a quantity derived in the script, or an
                                           allow-listed external fact; exit 1 otherwise. It catches a
                                           retyped or stale table value, not a wrong small integer or a
                                           wrong one-/two-decimal fraction, which usually coincide with
                                           some logged value — those remain a reading check
paper2_draft_v1.md                         the assembled draft (generated; committed so it reads
                                           without running anything)
```

Build and audit, from `sem8_major/` with the venv python (two commands; PowerShell 5.1 has no `&&`):

    python paper2/build_paper.py
    python paper2/check_numbers.py

Both scripts have a `--selfcheck`.

## Rules this directory follows

- Nothing numeric is typed from memory. A table is never retyped; a number in the prose must
  pass `check_numbers.py`. If a sentence needs a number the checker cannot trace, derive it in the
  checker (with the formula) or add it to the allow-list with its source — never silence the checker.
- `results/tables/` is authoritative over every number in CLAUDE.md, the plan and the handoff.
- `[VERIFY]` and `[UNKNOWN]` markers stay in the text until resolved; they are listed below.
- The draft is input for Rohit's own rewrite (CLAUDE.md §10). It is not submission-ready prose,
  and no plagiarism/AI-text tool is ever used to reword it. Sections 1 and 2 were reworded away from
  the companion review's sentences on 17 Oct 2026 after the review workflow flagged near-verbatim
  overlap; P5's rewrite is still mandatory and P6's self-similarity disclosure covers any remainder.
- Table 9 (ablations) is a PENDING block until the A5 rows land; rebuilding then fills it in.

## Open items specific to this draft

| # | Item | Where |
|---|---|---|
| 1 | RESOLVED 31 Dec 2026. Pretrained weight tags were not logged per run; the defaults were resolved again with `timm.models.get_pretrained_cfg(<model name>)`, with timm 1.0.26 (the version every run logged) installed in a temporary folder, and are the same as in 1.0.28: `resnet50.a1_in1k`, `densenet121.ra_in1k`, `efficientnet_b0.ra_in1k`, `vgg19.tv_in1k`, `vit_base_patch16_224.augreg2_in21k_ft_in1k`. The same call returns the mean, std and interpolation used in item 15 | §3.3, §5.2 |
| 2 | Library versions of the 15 Oct 2026 evaluation session (timm, pytorch-grad-cam, and Kaggle's torch/torchvision/scikit-learn on that date) are unrecorded: installed unpinned, no version fields in crossgen.csv; its GPU name rests on the session log, which is not in the repository | §3.9 |
| 3 | RESOLVED 31 Dec 2026: CIFAKE's Kaggle page publishes it under MIT licence terms and says users must cite both the CIFAKE paper and the CIFAR-10 report (record in `data/README.md`; CLAUDE.md item 21) | Declarations |
| 4 | Author contributions: not stated yet. The Semester 7 report's "joint work on every work package" (CLAUDE.md item 4) covers the review's packages only; the three authors state them for this paper at P2 | Back matter |
| 5 | AI-assistance disclosure wording, if required (CLAUDE.md item 18) | Declarations |
| 6 | Repository release decision (private now) | Data availability |
| 7 | How the companion review is cited once the merged-paper shape is chosen (P2, item 19) | §1, §2 |
| 8 | ViT Grad-CAM. Traced to the final block 31 Dec 2026 (`code/gradcam_sign_check.py` -> `results/gradcam_sign_check.csv`, 208 rows): at that block's `norm1` the gradient-weighted sum is negative at all 196 patches on exactly the seven empty panels (2-68 positive patches on the other nine), so the ReLU returns zero; at each of the eleven earlier blocks no map is empty; the EfficientNet-B0 control has none empty. Not examined: why the sum is mostly negative there, and why only maps for the generated class were emptied. Decide with the guide: (a) redraw the ViT row at `blocks[-2].norm1` (same method, laptop CPU; say in the text that the layer was changed after seeing the maps, and that the sum there still differs with the predicted class: positive at 151-196 of 196 patches for real, 41-132 for generated), (b) keep the row and the disclosure, or (c) add attention rollout, a new technique (CLAUDE.md item 23). Preview: `figures/gradcam_vit_layer_check.png` | Abstract, §1, §3.8, §4.4, §5.6, §5.7, §6 |
| 9 | Ablations: launched on Kaggle 21-27 Dec 2026, results not merged yet. Table 9 fills itself in on the next build; the prose does not. `build_paper.py` then stops while the word "pending" is still in the text, but nothing catches the rest. By hand: (1) replace the §4.5 paragraph and its "(pending)" heading; (2) revisit §5.5 (last sentence), §5.7 (bullets 2 and 8) and §6 ("pending ablations"); (3) correct the sentences that hold only for the thirteen runs logged so far: §3.2 ("Every image ... 224×224"), §3.5 ("Training ran for at most 30 epochs": the ablations had a 50-epoch ceiling from the start), §3.9 ("The thirteen training runs ... between 22 August and 27 August", "all thirteen rows carry the same values", "The rest of the environment": recorded on 22 August only, not in the ablation sessions, "about 30 GPU-hours for these thirteen runs": add the ablation time), §4.2 ("the cheapest" and "the longest in total": say of the ten canonical runs), the Table 5 caption ("Only the canonical rows appear in the other tables and figures") and the back matter ("The thirteen model checkpoints", 2.3 GB). Do not write "Table 9" before §4.5: `build_paper.py` stops on out-of-order first mentions | §3.2, §3.5, §3.9, §4.2, §4.5, §5.5, §5.7, §6, back matter |
| 10 | Software citations (PyTorch, timm, scikit-learn, pytorch-grad-cam) are named with versions/URL but not in the C-keyed bib; add at P4 when the reference list is unified and re-verified | §3.6, §3.8, §3.9 |
| 11 | Front matter: author order and the guide's designation (CLAUDE.md items 4 and 11) | Front matter |
| 12 | The structural template (Karki et al. 2024, doi:10.1016/j.scienta.2024.113241) is not cited anywhere; decide at P4, with item 10, whether to credit it for the fe/ft design and the SGD setup. Not added to references.bib or verification_log.md before P4 | §1, §3.4, Table 2 |
| 13 | CIFAR-10 has no reference entry yet and **must** get one: CIFAKE's page makes citing it a condition. Opened and verified 31 Dec 2026: Krizhevsky, A. (2009). Learning Multiple Layers of Features from Tiny Images. Technical report, 8 April 2009, 60 pp., https://www.cs.toronto.edu/~kriz/learning-features-2009-TR.pdf (the title page names Krizhevsky alone; CIFAKE's page writes "Krizhevsky & Hinton"). Add at P4, to the major report, and to the synopsis (its step 1 names CIFAR-10 without citing it) if the synopsis has not been submitted yet | Figure 6, §3.1, Declarations |
| 14 | The tiny-genimage Kaggle dataset is named by slug and URL only; a dataset reference (title, URL, licence, access date) is to be added and verified at P4 | §3.1, Data availability |
| 15 | Preprocessing vs the pretrained weights' own configs (found 16 Dec 2026; confirmed with timm 1.0.26 on 31 Dec): the ViT-B/16 default weights expect mean/std (0.5, 0.5, 0.5), but `code/data.py` normalises every backbone with the ImageNet mean/std, so the ViT's inputs were scaled by about 2.2; the configs of ResNet50, DenseNet121, EfficientNet-B0 and the ViT name bicubic resizing, `data.py` resizes bilinearly. Now disclosed in the draft; the effect is unmeasured. Decide with the guide: rerun the two ViT rows with the 0.5 values (4.5 GPU-hours of training at the logged times, plus the ViT cells of the cross-generator sweep, the ViT gallery and its sign check, and a new shared correct set, which can change the eight images in all five gallery rows; needs a `normalize` field read by `data.py` and `gradcam.denormalize`; decide at the same time whether resizing stays bilinear, as in the CNN runs), or keep the limitation (CLAUDE.md item 30) | §2.2, §3.2, §5.2, §5.7, §6 |
| 16 | §4.1 compares the results only with the 92.98% of the CIFAKE paper's small CNN. Published transfer-learning results on CIFAKE are much closer and are not in the project's literature files; one came up on 31 Dec 2026 (abstract read, not the full text): Wang, Hao and Cong (2024), arXiv:2401.07358, DenseNet, 97.74%. A short literature check is needed before the paper or the report says how these results compare with published work; new literature, which the plan allows only if the guide asks (plan §10, risks), so Rohit raises it with the guide | §4.1, §5 |
