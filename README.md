# Multi-modal Recommendation with Text and Images

Recommending products that nobody has bought yet, by reading their description and looking at their
picture.

Machine Learning project (P18), Recommendation Systems 2026-2027, Prof. A. Moussaoui,
Ferhat Abbas University, Sétif 1. This repository shows the project as of **checkpoint 2**.

![Two-tower model](docs/diagrams/model.png)

## The problem

Collaborative filtering learns from past purchases, so a product with no purchases is never
recommended. In our test period, such **new products receive 56 % of all purchases**. A new product
already has a title, a description and a picture on its first day. We combine these with past
purchases in a two-tower model:

- **Item tower:** frozen MiniLM text vectors and CLIP image and title vectors, one projection per
  source, mixed by a learned gate that weights each source for each product.
- **User tower:** the mean content of the products the user bought before, plus a user embedding.
- **ID dropout:** the product ID part is hidden at random during training, so the content part learns
  to rank on its own, as it must for a new product.
- **Re-ranking:** BPR-MF re-orders the known products only; new products keep their place in the list.

## Results

Amazon Luxury Beauty, split by date, test set, Recall@20, mean of three seeds.

| Model | All products | Known products | New products |
|---|---|---|---|
| Popularity | 0.056 | 0.139 | 0.000 |
| Item-kNN | 0.076 | 0.175 | 0.000 |
| BPR-MF (best baseline) | 0.082 | **0.191** | 0.000 |
| Text kNN (best content baseline) | 0.053 | 0.067 | 0.035 |
| **Two-tower + BPR re-ranking** (chosen on validation) | **0.108** | 0.164 | **0.065** |

Models that use purchases only can never reach new products. The two-tower model finds them while
staying close to BPR-MF on known products. An ablation also found a simpler variant without ID
embeddings that reaches 0.131. It ties with the main model on validation and was found after seeing
test results, so we treat it as a finding to confirm, not as a tuned result.

![Results](docs/figures/results.png)

## Quick start

Python 3.13. Every command runs from the repository root.

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt                        # exact versions
python -m pytest -q                                    # 26 tests on synthetic data, no download
```

Prepare the data (about 5 minutes):

```bash
python -m src.data.download_raw               # Amazon 2018 raw files, 15 MB
python -m src.data.build_processed_dataset    # cleaning and 5-core filter
python -m src.data.time_split                 # train / validation / test by date
python -m src.data.download_images            # product pictures
python -m src.features.extract_features       # MiniLM and CLIP vectors
```

Train and evaluate:

```bash
python -m src.evaluation.evaluate --model bpr --stage test --seed 0             # baseline
python -m src.evaluation.evaluate --model two_tower_bpr --stage test --seed 0   # main model, about 15 s
python -m src.evaluation.run_baselines                                          # every model, 3 seeds
python -m src.evaluation.ablation                                               # ablations, about 10 min
```

Run the web demo:

```bash
python -m src.serving.export      # train the demo model and save it as NumPy arrays
python -m src.demo.app            # http://localhost:8000
```

![Demo](docs/screenshots/demo_known_user.png)

The demo shows a known customer (BPR-MF and our model side by side), a new visitor who picks a few
products, and a search for similar products. It runs the simpler content-only variant.

## Evaluation protocol

- Global time split: the oldest 80 % of interactions for training, then 10 % for validation and the
  most recent 10 % for test. A random split would let models see the future.
- Every setting is chosen on validation. For test, models are fitted on train + validation.
- All products are ranked for each user, past purchases are removed, and no sampling is used.
- Recall@K and nDCG@K (K = 10, 20), reported for all, known and new products.

## Data

[Amazon Review Data 2018](https://nijianmo.github.io/amazon/index.html), category *Luxury Beauty*
(5-core reviews and product metadata). After cleaning: 18,559 reviews, 1,833 users and 838 products,
98.8 % of the user-product matrix empty. The data is not stored here; see
[docs/dataset_links.md](docs/dataset_links.md).

## Repository structure

```text
├── src/
│   ├── data/          # download, cleaning, time split, pictures
│   ├── features/      # MiniLM and CLIP vectors
│   ├── models/        # Popularity, Item-kNN, BPR-MF, content kNN, two-tower, re-ranking
│   ├── evaluation/    # metrics, shared protocol, baselines, ablations, figures
│   ├── retrieval/     # Faiss index
│   ├── serving/       # model export, recommender without PyTorch
│   └── demo/          # local web demo
├── notebooks/         # 01 time split, 02 baselines and features, 03 two-tower model
├── tests/             # automated tests on synthetic data
├── docs/
│   ├── technical_notes.md   # every step in detail, with settings and full tables
│   ├── dataset_links.md
│   ├── figures/             # result figures
│   ├── diagrams/            # pipeline and model diagrams
│   ├── screenshots/         # web demo
│   └── checkpoints/         # checkpoint 1 and 2 slides with their speaking scripts
└── requirements.txt
```

On macOS, PyTorch and Faiss cannot share one process: training and export use PyTorch, while serving
and the demo use NumPy and Faiss only.

## Team

| Part of the work | Members |
|---|---|
| Data and features: cleaning, time split, text and image vectors | Souhil Cheurfi, helped by Zinedine Sassi |
| Baselines | Souhil Cheurfi, Rabah Messai |
| Two-tower model | Rabah Messai |
| Evaluation, demo and report | Zinedine Sassi, Rabah Messai |

The data scripts and their history come from the team repository
[SouhilCheurfi/multi-modal-recsys](https://github.com/SouhilCheurfi/multi-modal-recsys).

## Tools used

As required by the course rules, we declare the use of a large language model. Claude (Anthropic) was
used to write a large part of the code (time split, evaluation, baselines, two-tower model, ablations,
retrieval and demo), to run the experiments, and to draft the documents, the slides and the narration of
the videos. The data cleaning and image scripts were written in the team repository before that; their
docstrings were added later with the same tool. The voice of the videos is synthetic. The group is
responsible for the content.

## References

- J. Ni, J. Li, J. McAuley. Justifying Recommendations using Distantly-Labeled Reviews and Fine-Grained Aspects. EMNLP 2019.
- S. Rendle et al. BPR: Bayesian Personalized Ranking from Implicit Feedback. UAI 2009.
- M. Volkovs, G. Yu, T. Poutanen. DropoutNet: Addressing Cold Start in Recommender Systems. NeurIPS 2017.
- X. Yi et al. Sampling-Bias-Corrected Neural Modeling for Large Corpus Item Recommendations. RecSys 2019.
- A. Radford et al. Learning Transferable Visual Models From Natural Language Supervision. ICML 2021.
- N. Reimers, I. Gurevych. Sentence-BERT. EMNLP 2019.
