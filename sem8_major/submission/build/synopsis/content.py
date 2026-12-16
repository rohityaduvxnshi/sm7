"""Every word that build_synopsis.py writes into the Semester 8 synopsis form.

Facts come from the repository (sem8_major/implementation_plan.md, results/tables/, configs/,
requirements.lock, CLAUDE.md); no result metric is quoted here: results belong to the major
project report and the paper. Markup inside strings: **bold**, *italic*.
"""

BRANCH = "CSE"
GROUP_NO = "148"
TITLE = ("Deep Learning for AI-Generated Image Detection: A Review of CNN, Vision Transformer, "
         "and Explainable Approaches")
AREA = "Artificial Intelligence (Deep Learning and Computer Vision)"
GUIDE = "Dr. Richa Gupta"
GUIDE_TAB = 5040        # twips: where "Name and Signature of project guide" starts on the form
DATE = "16 December 2026"
PROGRAMME = "B.Tech (CSE)"
YEAR_SEMESTER = "IV/VIII"
TEAM = [  # (S. No., Enrollment No., Name, Signature) - signatures are left for the students
    ("1", "A2305223472", "Rohit Yadav", ""),
    ("2", "A2305223568", "Vishal", ""),
    ("3", "A2305223449", "Hardik Mehlawat", ""),
]

ABSTRACT = [
    "Image generators built on generative adversarial networks (GANs) and diffusion models now "
    "produce pictures that most viewers cannot tell apart from photographs. This creates practical "
    "risks, from misinformation and fabricated evidence to identity fraud and generated images "
    "entering datasets collected from the web, so the automatic detection of AI-generated images "
    "is a real need. In Semester 7 the team reviewed this field in its Minor Project under the same "
    "title, covering 48 primary studies. The review found that only one of these studies isolates "
    "the architecture, comparing a convolutional neural network (CNN) with a Vision Transformer "
    "while holding everything else constant, that only four analyse what the detector looks at, "
    "and that none combines several pretrained CNNs and a Vision Transformer trained under one "
    "common protocol with an explanation analysis and a test on generators the detector has never "
    "seen.",
    "The Major Project carries the review's comparison of CNN, Vision Transformer and explainable "
    "approaches into experiments. Five ImageNet-pretrained backbones (ResNet50, DenseNet121, "
    "EfficientNet-B0, VGG19 and the Vision Transformer ViT-B/16) are trained on the CIFAKE dataset "
    "of 60,000 real and 60,000 AI-generated images to separate real from generated images, each in "
    "two transfer-learning modes: feature extraction, where the pretrained network is frozen and "
    "only a new output layer is trained, and fine-tuning, where every layer is updated. All ten "
    "models share one data split, one random seed and one evaluation protocol; the settings that "
    "still differ between them, mainly for the Vision Transformer, are recorded and stated with "
    "the results. They are compared on accuracy, "
    "precision, recall, F1-score, ROC-AUC and average precision, together with confusion matrices, "
    "ROC curves, learning curves, model size and training time. Grad-CAM heat maps show which image "
    "regions drive each decision, and every model is tested, without retraining, on images from "
    "four generators it never saw (ADM, BigGAN, Midjourney and VQDM) to measure how far it "
    "generalises. Ablation runs check the effect of data augmentation and input resolution. Most "
    "of the training and testing was carried out from August to October 2026, after the guide "
    "asked the team to start the implementation early; this semester completes the ablation runs, "
    "the analysis, the demonstration program and the report. The project delivers a reproducible "
    "training and evaluation pipeline, comparison tables and figures generated directly from the "
    "run logs, a demonstration program that classifies a CIFAKE-style image and shows its heat "
    "map, and the major project report; the results will then be combined with the Semester 7 "
    "review in a research paper.",
]

METHOD_INTRO = ("The study is an experimental comparison carried out under one fixed protocol. "
                "Its steps are:")

METHOD_STEPS = [
    "**Dataset and split.** CIFAKE (Bird and Lotfi, 2024) holds 120,000 colour images of 32 x 32 "
    "pixels: 60,000 real images taken from CIFAR-10 and 60,000 generated with Stable Diffusion "
    "v1.4. Its official 20,000-image test set is kept untouched for the final evaluation. A "
    "stratified validation set of 10,000 images is drawn from the 100,000 training images with "
    "seed 42, leaving 90,000 for training; the split is saved in a committed file, so every run "
    "uses exactly the same images.",
    "**Models and transfer learning.** Five ImageNet-pretrained backbones are taken from the timm "
    "library: ResNet50 (He et al., 2016), DenseNet121 (Huang et al., 2017), EfficientNet-B0 (Tan "
    "and Le, 2019), VGG19 (Simonyan and Zisserman, 2015) and ViT-B/16 (Dosovitskiy et al., 2021). "
    "Each is trained in two modes, feature extraction (frozen backbone, new two-class output layer) "
    "and fine-tuning (all layers trained), which gives ten runs. Images are resized from 32 x 32 to "
    "224 x 224, the input size the pretrained weights expect.",
    "**Training protocol.** Every run reads its settings from its own configuration file. The CNNs "
    "use SGD with momentum 0.9 and a learning rate of 0.01 for feature extraction and 0.001 for "
    "fine-tuning; the ViT uses AdamW with 0.001 and 0.00003. The batch size is 128 (64 for VGG19 "
    "and the ViT), with mixed precision, random horizontal flipping as the only augmentation and "
    "seed 42. Training stops early when the validation loss has not improved for five epochs, and "
    "the checkpoint with the lowest validation loss is kept. The epoch limit is 30; a run that "
    "reaches this limit without stopping early, with its best epoch at or next to the limit, is "
    "repeated with a limit of 50.",
    "**Evaluation.** Each model is scored once on the untouched test set: accuracy, precision, "
    "recall, F1-score, ROC-AUC and average precision, with a confusion matrix, an ROC curve and "
    "learning curves. Parameter counts and training time come from the run log. Model selection "
    "uses the validation set only.",
    "**Explainability.** Grad-CAM (Selvaraju et al., 2017) heat maps are produced for the better "
    "checkpoint of each backbone (the one with the lower validation loss): on the same correctly "
    "classified real and generated test images for every model, and on a sample of each model's "
    "own errors.",
    "**Cross-generator test.** Without any retraining, every model is evaluated on images from four "
    "generators that CIFAKE does not contain (ADM, BigGAN, Midjourney and VQDM), taken from a public "
    "subset of the GenImage benchmark (Zhu et al., 2023): 500 real and 500 generated images per "
    "generator. Two preprocessing conditions are compared, downsampling to 32 x 32 first (matching "
    "CIFAKE) and resizing directly to 224 x 224, giving 80 evaluations in all.",
    "**Ablations.** ResNet50 fine-tuning is repeated three times with one factor changed each time: "
    "augmentation switched off, and input resolution of 64 and of 128 pixels.",
    "**Reproducibility.** Every run logs its seed, data split, hyperparameters, hardware, library "
    "versions and training time to a CSV file, and every table and figure is generated from these "
    "logs by a script, never typed by hand.",
    "**Demonstration and reporting.** A demonstration program loads a trained model, labels a "
    "CIFAKE-style test image as real or AI-generated with its confidence and displays the Grad-CAM "
    "heat map; its exact scope is agreed with the guide. The results are written up in the major "
    "project report.",
]

RESOURCES_INTRO = ("No hardware or software has to be purchased. Table 1 lists the resources "
                   "used.")
RESOURCES = [
    ("Training hardware", "Kaggle notebook GPU, NVIDIA Tesla T4 with 15 GB memory (free tier, "
     "30 GPU-hours per week)", "All training, evaluation and Grad-CAM runs"),
    ("Development machine", "Laptop with Intel Core i5-1135G7, 16 GB RAM, no CUDA GPU, "
     "Windows 10", "Coding, small CPU tests, tables and figures, report writing"),
    ("Software", "Python 3.12; PyTorch and torchvision; timm; scikit-learn; pytorch-grad-cam; "
     "matplotlib; pandas; PyYAML", "Models, training, metrics, heat maps, plots"),
    ("Datasets", "CIFAKE (120,000 images); GenImage subset for four unseen generators (Kaggle)",
     "Training and testing; cross-generator testing"),
    ("Tools", "Git with a private GitHub repository; Microsoft Word", "Version control; report"),
    ("Cost", "Nil: free-tier cloud GPU, open-source software, public datasets", "-"),
]

JUSTIFICATION = [
    "Fake images that look real are now cheap to make, so detection cannot be left to the human "
    "eye. The Semester 7 review showed where the published evidence is thin. One study compares a "
    "CNN and a Vision Transformer with everything but the architecture held constant (Coccomini "
    "et al., 2022), only four examine what the detector looks at, and no study brings several "
    "pretrained CNNs, a Vision Transformer, an explanation analysis and a test on unseen "
    "generators together. This project closes that gap at a scale a student team can carry out.",
    "Training all five backbones under one protocol, with one split, one seed and one set of "
    "metrics, keeps the comparison as close to like-for-like as the pretrained models allow, and "
    "the settings that still differ, mainly for the Vision Transformer, are stated with the "
    "results rather than assumed away. Grad-CAM adds a "
    "check on which image regions each model relies on, and the cross-generator test shows whether "
    "a detector trained on images from one generator can be trusted on images from others, the "
    "main open problem named in the review (Wang et al., 2020; Ojha et al., 2023).",
    "The remaining work is feasible within the semester at no cost: the datasets are public, "
    "training uses the free Kaggle GPU tier and all software is open source. It follows directly "
    "from the Minor Project, so the literature base, the research gap and the evaluation metrics "
    "are already in place.",
]

SCHEDULE_INTRO = (
    "The project window is 14 December 2026 to 12 March 2027 (89 days). It is planned as 13 "
    "weeks: week W1 is 14 to 20 December 2026 and week W13 is 8 to 12 March 2027. Table 2 "
    "schedules the activities "
    "week by week; the shaded cells mark the weeks in which each activity is carried out. Each "
    "chapter of the report is reviewed and edited by the team as it is written, rather than in "
    "one pass at the end. On the guide's instruction of 15 August 2026, the implementation was "
    "started during Semester 7, so part of the work was completed before this window opened; "
    "Table 3 lists it. The research paper that combines these results with the Semester 7 review "
    "follows the report; its form and venue are to be decided with the guide.")

DONE_BEFORE = [  # (activity, completed, output)
    ("Development environment, CIFAKE data pipeline and fixed data split", "18-20 Aug 2026",
     "Split file; pinned library versions"),
    ("End-to-end test of the pipeline on CPU and on the Kaggle GPU", "20-22 Aug 2026",
     "Pipeline verified; GPU timings for planning"),
    ("Training matrix: five backbones in two modes (ten runs)", "22-26 Aug 2026",
     "Ten logged runs with checkpoints"),
    ("Repeat of three runs with a 50-epoch limit", "26 Aug-4 Sep 2026", "Three logged runs"),
    ("Cross-generator evaluation and Grad-CAM galleries", "15 Oct 2026",
     "80 evaluation cells; five heat-map galleries"),
    ("Result tables and figures generated from the run logs", "15 Oct 2026",
     "Script-generated tables and figures"),
    ("First draft of the experimental paper", "17 Oct 2026", "Paper draft v1"),
]

PERT = [  # (activity, weeks 1..13); mirrored by the targets in sem8_major/wpr/weeks.py
    ("Registration, synopsis and schedule; check of the completed work", [1]),
    ("Ablation runs on Kaggle (no augmentation; 64- and 128-pixel input)", [2, 3]),
    ("Updated result tables and figures; results summary", [3]),
    ("Results review with the guide; decisions on open items", [4]),
    ("Demonstration program (label, confidence, Grad-CAM map)", [4, 5]),
    ("Report: introduction, literature summary, requirements, design", [5, 6]),
    ("Report: implementation, results and discussion", [7, 8]),
    ("Report: conclusion, appendices; assembly in the Amity format", [9]),
    ("Team review and editing of each chapter", [6, 7, 8, 9, 10]),
    ("Plagiarism pre-check; full report to the guide", [10]),
    ("Guide review of the report and corrections", [11]),
    ("Presentation slides and demonstration rehearsal", [12]),
    ("Final formatting, submission pack and viva preparation", [12, 13]),
    ("Weekly progress reports", list(range(1, 14))),
]

# Copied from the Semester 7 final report's reference list (same author-date style, built from
# sem7_minor/references/references.bib; every identifier is in verification_log.md). Italics as
# printed there: the proceedings title, or the journal name and volume.
REFERENCES = [
    "Bird, J. J. and Lotfi, A. (2024). CIFAKE: Image Classification and Explainable Identification "
    "of AI-Generated Synthetic Images. *IEEE Access, 12*, 15642–15650. "
    "https://doi.org/10.1109/ACCESS.2024.3356122",
    "Coccomini, D. A., Caldelli, R., Falchi, F., Gennaro, C. and Amato, G. (2022). Cross-Forgery "
    "Analysis of Vision Transformers and CNNs for Deepfake Image Detection. In *Proceedings of the "
    "1st International Workshop on Multimedia AI against Disinformation (MAD)* (pp. 52–58). "
    "https://doi.org/10.1145/3512732.3533582",
    "Dosovitskiy, A., Beyer, L., Kolesnikov, A., Weissenborn, D., Zhai, X., Unterthiner, T., "
    "Dehghani, M., Minderer, M., Heigold, G., Gelly, S., Uszkoreit, J. and Houlsby, N. (2021). An "
    "Image is Worth 16x16 Words: Transformers for Image Recognition at Scale. In *Proceedings of "
    "the International Conference on Learning Representations (ICLR)*. "
    "https://arxiv.org/abs/2010.11929",
    "He, K., Zhang, X., Ren, S. and Sun, J. (2016). Deep Residual Learning for Image Recognition. "
    "In *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*. "
    "https://arxiv.org/abs/1512.03385",
    "Huang, G., Liu, Z., van der Maaten, L. and Weinberger, K. Q. (2017). Densely Connected "
    "Convolutional Networks. In *Proceedings of the IEEE Conference on Computer Vision and Pattern "
    "Recognition (CVPR)*. https://arxiv.org/abs/1608.06993",
    "Ojha, U., Li, Y. and Lee, Y. J. (2023). Towards Universal Fake Image Detectors that Generalize "
    "Across Generative Models. In *Proceedings of the IEEE/CVF Conference on Computer Vision and "
    "Pattern Recognition (CVPR)*. https://arxiv.org/abs/2302.10174",
    "Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D. and Batra, D. (2017). "
    "Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization. In "
    "*Proceedings of the IEEE International Conference on Computer Vision (ICCV)*. "
    "https://arxiv.org/abs/1610.02391",
    "Simonyan, K. and Zisserman, A. (2015). Very Deep Convolutional Networks for Large-Scale Image "
    "Recognition. In *Proceedings of the International Conference on Learning Representations "
    "(ICLR)*. https://arxiv.org/abs/1409.1556",
    "Tan, M. and Le, Q. V. (2019). EfficientNet: Rethinking Model Scaling for Convolutional Neural "
    "Networks. In *Proceedings of the International Conference on Machine Learning (ICML)*. "
    "https://arxiv.org/abs/1905.11946",
    "Wang, S.-Y., Wang, O., Zhang, R., Owens, A. and Efros, A. A. (2020). CNN-generated images are "
    "surprisingly easy to spot... for now. In *Proceedings of the IEEE/CVF Conference on Computer "
    "Vision and Pattern Recognition (CVPR)*. https://arxiv.org/abs/1912.11035",
    "Zhu, M., Chen, H., Yan, Q., Huang, X., Lin, G., Li, W., Tu, Z., Hu, H., Hu, J. and Wang, Y. "
    "(2023). GenImage: A Million-Scale Benchmark for Detecting AI-Generated Image. In *Advances in "
    "Neural Information Processing Systems (NeurIPS) Datasets and Benchmarks Track*. "
    "https://arxiv.org/abs/2306.08571",
]


def caption(B, text):
    return B.para(B.run(text, bold=True, sz=22), jc="left", before=120, after=60, line=240,
                  keep_next=True)


def methodology_xml(B):
    return B.body(METHOD_INTRO) + B.numbered(METHOD_STEPS)


def resources_xml(B):
    return (B.body(RESOURCES_INTRO)
            + caption(B, "Table 1: Hardware, software and data resources")
            + B.text_table([2000, 4560, 2800], ["Resource", "Specification", "Used for"], RESOURCES))


def schedule_xml(B):
    return (B.body(SCHEDULE_INTRO)
            + caption(B, "Table 2: Schedule of activities, W1 (14-20 Dec 2026) to W13 "
                         "(8-12 Mar 2027)")
            + B.pert_table(PERT, 13)
            + caption(B, "Table 3: Work completed before the Semester 8 window (August to October "
                         "2026)")
            + B.text_table([4560, 1800, 3000], ["Activity", "Completed", "Output"], DONE_BEFORE))
