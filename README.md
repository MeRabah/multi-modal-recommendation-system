# P18: Multi-Modal Recommendation (Text + Image)

Final project of the Machine Learning module, Recommendation Systems 2026-2027 (Prof. A. Moussaoui),
Ferhat Abbas University, Setif 1. Members: Rabah Messai, Souhil Cheurfi, Zinedine Sassi.

This repository follows the folder structure required for the flash drive.

| Folder | Content |
|---|---|
| `01_REPORT/` | final report, figures, tables |
| `02_DOCUMENTATION/` | technical documentation, user manual, architecture diagrams |
| `03_CODE/` | source code, notebooks, tests; start with [its README](03_CODE/README.md) |
| `04_DEFENSE/` | slides (PowerPoint and PDF) |
| `05_DATASETS/` | links to the data |
| `06_PEER_EVALUATION/` | blank evaluation form |
| `07_EXTRA/` | screenshots |

`03_CODE/` was imported from the team repository
[SouhilCheurfi/multi-modal-recsys](https://github.com/SouhilCheurfi/multi-modal-recsys) with its history.

## Build the documents

Each PDF is built from the `.tex` file next to it (`pdflatex`, run three times). The slides come from
`04_DEFENSE/build_slides.py`.

## Before the hand-in

- [ ] Replace the group number and section (`\coverpage` in `01_REPORT/preamble.tex`) and build the three PDFs again
- [ ] Sign the report
- [ ] Record `04_DEFENSE/demo_video.mp4` (3 to 5 minutes)
- [ ] Each member fills `06_PEER_EVALUATION/evaluation_form.pdf` for the other two and saves both pages in one file: `member1_evaluation.pdf`, `member2_evaluation.pdf`, `member3_evaluation.pdf`
- [ ] Run `./make_package.sh <group number>`, then compress the folder with WinRAR (only `.rar` is accepted)
- [ ] Upload before 5 January 2027, and copy the folder and the `.rar` file to a new flash drive
