"""List the products that share exactly the same image (at least 3 products).

Usage (after ``download_images.py``)::

    python -m src.data.identical_images_check
"""

import pandas as pd


def main() -> None:
    """Print each group of identical images with its product titles."""
    status = pd.read_csv("processed_data/image_status.csv")
    items = pd.read_parquet("processed_data/items.parquet")

    sizes = status.groupby("md5").size()
    for md5 in sizes[sizes >= 3].index:
        idx = status.loc[status["md5"] == md5, "item_idx"].tolist()
        print(f"\nhash {md5[:8]} shared by {len(idx)} items, e.g. file processed_data/images/{idx[0]}.jpg")
        print(items.loc[items["item_idx"].isin(idx), ["item_idx", "title"]].to_string(index=False))


if __name__ == "__main__":
    main()
