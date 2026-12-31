# data/ — datasets (gitignored)

Nothing here is committed except this file and `cifake_split_seed42.csv`, the split assignment
written once at Phase 0 (see `.gitignore`). The split file is small and must travel with the
repo, because every run and every reported number depends on the same 10,000-image validation
carve-out from the CIFAKE training set (seed 42).

On Kaggle the datasets are **attached natively** to the notebook from the Add Data sidebar, not
downloaded into this directory; only the local CPU smoke tests need a local copy. Point
`data.root` in the config at whichever path applies.

## Expected layout

```
data/
├── cifake_split_seed42.csv        relative_path,label,split  (split in {train, val, test})
├── cifake/                        120,000 images at 32x32; fakes are Stable Diffusion v1.4
│   ├── train/{REAL,FAKE}/         100,000 images (50k real / 50k fake); 10k carved off as val
│   └── test/{REAL,FAKE}/          20,000 images (10k / 10k), official split, never trained on
└── genimage/                      test-only cross-generator subset, generators unseen in training
    ├── midjourney/{real,fake}/
    ├── adm/{real,fake}/
    ├── biggan/{real,fake}/
    └── vqdm/{real,fake}/          1,000 images per generator: only the release's `val` split was used
                                   (500 real, 500 generated) instead of the planned 2,000-3,000; the real
                                   half comes from GenImage's paired ImageNet real images
```

Licences: CIFAKE's Kaggle page lists "Other (specified in description)"; its description (read
31 Dec 2026 through the public dataset API, version 3) says "This dataset is published under the
same MIT license as CIFAR-10", prints the MIT text, and says users "**must** cite" the CIFAR-10
report and Bird & Lotfi (C51). Its images are therefore shown with that credit. Two
details limit what the statement covers: the licence file it links to belongs to a C++ reader for CIFAR-10
(github.com/wichtounet/cifar-10), and the CIFAR-10 page itself
(https://www.cs.toronto.edu/~kriz/cifar.html) states no licence and asks for the report to be
cited: Krizhevsky (2009), Learning Multiple Layers of Features from Tiny Images. tiny-genimage is
CC BY-NC-SA 4.0 (see `genimage_access_note.md`).

CIFAKE directory names confirmed 18 Aug 2026 against the Kaggle release (downloaded locally):
`train|test / REAL|FAKE`, uppercase, filenames like `0 (10).jpg` (spaces and parentheses).
The GenImage access path is resolved in `genimage_access_note.md` (primary:
`yangsangtai/tiny-genimage` on Kaggle, official `imagenet_ai_<date>_<generator>/{train,val}/{ai,nature}`
layout); SD v1.4/v1.5 generators are excluded from the subset because they are the same
family CIFAKE trains on.
