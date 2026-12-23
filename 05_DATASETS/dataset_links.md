# Dataset links

The data are not stored in this repository. They are public and can be downloaded again.

## Amazon Review Data (2018), category *Luxury Beauty*

- Official page: https://nijianmo.github.io/amazon/index.html
- Same dataset on the authors' laboratory site: https://cseweb.ucsd.edu/~jmcauley/datasets/amazon_v2/
- Files used:
  - `Luxury_Beauty_5.json.gz` (5-core reviews)
  - `meta_Luxury_Beauty.json.gz` (product titles, descriptions, picture addresses)
- Download both with `python -m src.data.download_raw` (from `03_CODE/`), or by hand into
  `03_CODE/raw_data/Luxury_Beauty/`.

Reference: J. Ni, J. Li, J. McAuley. *Justifying Recommendations using Distantly-Labeled Reviews and
Fine-Grained Aspects.* EMNLP 2019.

## Product pictures

Downloaded from the addresses in the metadata by `python -m src.data.download_images` (838 pictures,
about 9 MB once reduced to 256 pixels).

## Pre-trained models

- Text: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
- Images and titles: https://huggingface.co/openai/clip-vit-base-patch16

## After cleaning

| | |
|---|---|
| Users | 1,833 |
| Products | 838 |
| Interactions | 18,559 |
| Period | 20 September 2005 to 24 September 2018 |
| Train / validation / test | 14,853 / 1,851 / 1,855 interactions, split by date |
