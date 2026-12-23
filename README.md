# P18: Multi-Modal Recommendation (Text + Image)

Project of the Machine Learning module, Recommendation Systems 2026-2027 (Prof. A. Moussaoui),
Ferhat Abbas University, Setif 1. Members: Rabah Messai, Souhil Cheurfi, Zinedine Sassi.

This repository shows the project as of checkpoint 2: the data pipeline, the baselines, the
two-tower multi-modal model, the evaluation and the web demo.

| Folder | Content |
|---|---|
| `01_REPORT/figures/` | result figures, made by `03_CODE/src/evaluation/report_assets.py` |
| `02_DOCUMENTATION/architecture_diagrams/` | pipeline and model diagrams |
| `03_CODE/` | source code, notebooks, tests; start with [its README](03_CODE/README.md) |
| `05_DATASETS/` | links to the data |
| `07_EXTRA/` | checkpoint presentations with their speaking scripts, screenshots, narration of the videos |

`03_CODE/` was imported from the team repository
[SouhilCheurfi/multi-modal-recsys](https://github.com/SouhilCheurfi/multi-modal-recsys) with its history.

## Tools used

As required by the course rules, we declare the use of a large language model. Claude (Anthropic) was
used to write a large part of the code (time split, evaluation, baselines, two-tower model, ablations,
retrieval and demo), to run the experiments, and to draft the documents, the slides and the narration of
the videos. The data cleaning and image scripts were written in the group's repository before that; their
docstrings were added later with the same tool. The voice of the videos is synthetic. The group is
responsible for the content.

## Build the slides

```bash
03_CODE/.venv/bin/python 07_EXTRA/build_checkpoint_slides.py
```
