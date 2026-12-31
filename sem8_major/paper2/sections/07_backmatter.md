# Author contributions

`[UNKNOWN — to be stated by all three authors at the P2 gate. The Semester 7 report (CLAUDE.md item 4) records joint work on every work package, but its packages cover the literature review and its documentation only, not the code, the training runs or the evaluation; contributions are not to be invented.]`

# Data and code availability

CIFAKE is publicly available on Kaggle as released by its authors [C51]; the GenImage subset used is the Kaggle dataset `yangsangtai/tiny-genimage` (https://www.kaggle.com/datasets/yangsangtai/tiny-genimage; CC BY-NC-SA 4.0), a per-generator sample of GenImage [C52]. The committed data split (`data/cifake_split_seed42.csv`), every run's configuration and logs (`results/runs.csv`, `results/crossgen.csv` and the per-run directories), the generated tables (`results/tables/`), the layer check of Section 4.4 (`results/gradcam_sign_check.csv`, written by `code/gradcam_sign_check.py`, which needs the checkpoints) and the scripts that produce every table and figure in this paper are kept in the project repository `[private at the time of writing; public release to be decided with the guide at the P2 gate]`. The thirteen model checkpoints (2.3 GB in total; the ten canonical ones 2.1 GB) are available on request.

# Declarations

- **Use of AI assistance.** `[CLAUDE.md open item 18: whether Amity and the target venue require a disclosure. If yes, insert here: AI-assisted drafting and coding tools were used under human direction and verification; all results were produced by the described code and checked by the authors.]`
- **Figure licence.** Figures 6 and 7 reproduce CIFAKE test images. The dataset's Kaggle page, read on 31 December 2026, publishes CIFAKE under MIT licence terms and requires users to cite both the CIFAKE paper [C51] and the CIFAR-10 technical report (Krizhevsky, 2009). The CIFAR-10 page itself states no licence and asks for the same report to be cited.
- **Funding.** No external funding; computation used Kaggle's free tier.

# References

{{refs}}
