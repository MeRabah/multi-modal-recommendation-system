# P18: Multi-Modal Recommendation System (Text + Image)

Machine Learning project, Recommendation Systems 2026-2027 (Prof. A. Moussaoui), Ferhat Abbas
University, Setif 1. The system recommends Amazon *Luxury Beauty* products by combining three signals:
product text, product pictures and past purchases. Its goal is to also recommend **new products**,
which nobody has reviewed yet and which classical collaborative filtering can never show.

**Group members:** Rabah Messai, Souhil Cheurfi, Zinedine Sassi.

## Quick start

Python 3.13. From this folder:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Data (about 5 minutes): download `Luxury_Beauty_5.json.gz` and `meta_Luxury_Beauty.json.gz` from the
[Amazon Review Data (2018) page](https://cseweb.ucsd.edu/~jmcauley/datasets/amazon_v2/) into
`raw_data/Luxury_Beauty/`, then:

```bash
python -m src.data.build_processed_dataset    # clean, 5-core, processed_data/*.parquet
python -m src.data.time_split                 # train / val / test by date
python -m src.data.download_images            # product pictures
python -m src.features.extract_features       # MiniLM and CLIP vectors
```

Demo:

```bash
python -m src.serving.export                  # train the final model (about 15 s) and save it
python -m src.demo.app                        # http://localhost:8000
```

Reproduce the report:

```bash
python -m src.evaluation.ablation             # every model and ablation, 3 seeds (about 10 min on 8 cores)
python -m src.data.merge_variants             # data-quality check
python -m src.evaluation.ablation --data processed_data/merged --out results/merged \
    --variants popularity itemknn bpr content_text full full+bpr text+image text+image+title+bpr
python -m src.retrieval.faiss_index           # search speed
python -m src.evaluation.report_assets        # figures and tables of ../01_REPORT
python -m pytest tests
```

## Main results (test, Recall@20, mean of 3 seeds)

| model | all products | known products | new products |
|---|---|---|---|
| Popularity | 0.056 | 0.139 | 0.000 |
| Item-kNN | 0.076 | 0.175 | 0.000 |
| BPR-MF | 0.082 | **0.191** | 0.000 |
| Two-tower + BPR (chosen on validation) | 0.108 | 0.164 | 0.065 |
| Content tower + BPR (simpler, found by the ablation) | **0.131** | 0.189 | **0.084** |

The last model removes the ID embeddings. It ties with the one above on validation (0.073 vs 0.074);
its advantage was only seen on test, so read it as a finding to confirm, not as a tuned result.

## Folder Structure

```text
mmrecsys/
├── processed_data/ # ignored
├── raw_data/ # ignored
├── README.md
├── requirements.txt
├── src/
│   ├── data/        # cleaning, time split, pictures, variant merging
│   ├── features/    # MiniLM and CLIP extraction
│   ├── models/      # baselines, two-tower model, re-ranking
│   ├── evaluation/  # metrics, ablations, figures of the report
│   ├── retrieval/   # Faiss index
│   ├── serving/     # model export, recommender without PyTorch
│   └── demo/        # local web demo
├── tests/
├── notebooks/
├── venv/ # ignored
├── .git/
└── .gitignore
```

## Data

The data used in this repo is the Amazon Review Data (2018); 1 categorie have been used:

- Luxury Beauty (within the dataset limit + has the most usable rows.)

**NOTE**: This repo uses the 5-core + the metadata datasets only.

Please put the raw downloaded data in a seperate folder outside the `src` folder.

### Datasets links:

[Amazon Review Data (2018)](https://cseweb.ucsd.edu/~jmcauley/datasets/amazon_v2/)

## Time split and evaluation

Run from the repo root after `python -m src.data.build_processed_dataset`:

```bash
python -m src.data.time_split                       # processed_data/splits/ + split_info.json
python -m src.evaluation.evaluate --model popularity --stage test   # results/popularity_test.json
python -m pytest tests                              # checks on synthetic data
```

On Colab, use `notebooks/01_time_split_and_eval.ipynb`.

- **Split**: global time split, 80 / 10 / 10 of interactions (oldest → train, newest → test).
  `item_flags.parquet` marks items first seen in val or test (`cold_val`, `cold_test`).
- **Protocol**: for `--stage test`, fit on train + val and score on test; full ranking over
  all items with the user's history masked; users with no history are skipped and counted.
- **Metrics**: Recall@K and nDCG@K (K = 10, 20), reported for `overall`, `warm` (items seen
  in training) and `cold` (items never seen in training).
- **New models** only need `score(user_ids) -> (len(user_ids), n_items)` array; see
  `src/models/popularity.py`.

## Features and baselines

```bash
python -m src.data.download_images                  # processed_data/images/{item_idx}.jpg
python -m src.features.extract_features             # processed_data/features/*.npy
python -m src.evaluation.run_baselines              # results/baselines.json + baselines.md
python -m src.evaluation.evaluate --model bpr --stage test --seed 0   # one model
```

On Colab, use `notebooks/02_baselines_and_features.ipynb` (after notebook 01).

**Frozen features** (one row per `item_idx`, L2-normalised, nothing fine-tuned):

| file | encoder | input | dim |
|---|---|---|---|
| `text_minilm.npy` | `sentence-transformers/all-MiniLM-L6-v2` (mean pooling) | `text` (title + brand + description) | 384 |
| `image_clip.npy` | `openai/clip-vit-base-patch16` image tower | product image | 512 |
| `text_clip.npy` | `openai/clip-vit-base-patch16` text tower | title | 512 |
| `image_mask.npy` | | True if the item has an image | |

**Baselines** (`src/models/`), all with `fit(inter, n_items, n_users)` and `score(users)`:

- `popularity`: interaction counts.
- `itemknn`: item-item cosine on binary interactions, shrink 50, 50 neighbours.
- `bpr`: BPR-MF, 64 dims, L2 0.03, Adam lr 1e-3, 40 epochs; reported over seeds 0, 1, 2.
- `content_text`, `content_image`, `content_text_image`: cosine between the mean feature
  vector of the user's history and each item (the only baselines that can rank cold items).

Hyper-parameters were chosen on the `val` stage (Item-kNN: k ∈ {20, 50, 100, all} ×
shrink ∈ {0, 10, 50}; BPR-MF: dim ∈ {32, 64} × L2 ∈ {1e-4 … 0.1} × epochs ∈ {10 … 100} ×
lr ∈ {1e-3, 5e-3}, by val Recall@20 / nDCG@20).

Test results (Luxury Beauty, fit on train + val; BPR-MF mean over 3 seeds):

| model | overall R@10 | overall N@10 | overall R@20 | overall N@20 | warm R@20 | cold R@20 |
|---|---|---|---|---|---|---|
| popularity | 0.0187 | 0.0080 | 0.0560 | 0.0207 | 0.1386 | 0.0000 |
| itemknn | 0.0608 | 0.0438 | 0.0757 | 0.0486 | 0.1752 | 0.0000 |
| bpr | 0.0640 | 0.0451 | 0.0824 | 0.0507 | 0.1913 | 0.0000 |
| content_text | 0.0294 | 0.0161 | 0.0526 | 0.0237 | 0.0669 | 0.0354 |
| content_image | 0.0081 | 0.0054 | 0.0199 | 0.0088 | 0.0268 | 0.0123 |
| content_text_image | 0.0239 | 0.0152 | 0.0442 | 0.0221 | 0.0672 | 0.0297 |

## Two-tower multi-modal model

```bash
python -m src.evaluation.run_baselines --models bpr content_text two_tower two_tower_bpr   # 3 seeds, val + test
python -m src.evaluation.evaluate --model two_tower --stage test --seed 0
```

On Colab, use `notebooks/03_two_tower.ipynb` (after notebooks 01 and 02).

`src/models/two_tower.py`: the item tower projects MiniLM text, CLIP image and CLIP title features
and mixes them with a learned **gate** (one weight per modality and item); warm items add an ID
embedding and bias. The user tower pools the content of the user's history and adds user embeddings.
**ID dropout** hides the item ID part at random during training, so new items (content only) are
scored on the same scale as known ones. Full softmax over warm items, L2 on the ID embeddings,
AdamW with cosine decay, 20 epochs.

Picked on `val` (3 seeds each): linear projections, dim 64, τ = 0.1, ID dropout 0.3, L2 0.05,
lr 3e-3. Tried and dropped: MLP projections, residual (identity-start) projections, a content bias,
the content/ID alignment loss, higher temperatures (better warm, much worse cold).

**`two_tower_bpr`** (`bpr_blend=2.0`): the same model, but each user's known items are re-ordered by
`z(two-tower) + 2 · z(BPR-MF)` and take over the two-tower score values, so new items keep exactly
the same slots (`rerank_warm`). α = 2 was picked on val from {0, 0.5, 1, 2, 3, 4}. Adding the BPR
score directly was dropped (known items push new ones out of the lists), and so was initialising
the ID embeddings from BPR-MF (no gain).

Test results (Recall@20, mean of seeds 0, 1, 2):

| model | overall | warm | cold |
|---|---|---|---|
| bpr | 0.0824 | 0.1913 | 0.0000 |
| content_text | 0.0526 | 0.0669 | 0.0354 |
| two_tower | 0.0744 | 0.0842 | 0.0655 |
| two_tower_bpr | 0.1077 | 0.1643 | 0.0655 |

`evaluate.cold_only(score_fn, ev)` ranks among new items only, to separate "how well new items are
ordered" from "how high they are placed". Note: the data is 5-core, so an item still cold at the
cut-off is certain to get reviews later; a constant boost for new items inflates the scores a lot
(see notebook 03). No reported model uses such a boost.

## Ablations, retrieval and serving

- `src/evaluation/ablation.py`: text only, image only, text + image, with and without the collaborative
  part; early, average, gated and late fusion; no ID dropout; shuffled pictures. Also reports coverage,
  Gini, mean popularity and a paired bootstrap over users.
- `src/evaluation/beyond_accuracy.py`: the exposure metrics and the bootstrap.
- `src/data/merge_variants.py`: some variants of a product (for example 8 shades of one nail polish)
  share the same reviews in the raw data. This keeps one product per group for a robustness check.
- `src/retrieval/faiss_index.py` and `src/serving/`: PyTorch trains and exports, Faiss and NumPy serve.
  Do not import Faiss and PyTorch in one process on macOS: both load OpenMP and the process crashes.
