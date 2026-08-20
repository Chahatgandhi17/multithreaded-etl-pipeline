"""
transform.py
------------
Transform layer: takes raw scraped records and cleans them into a
tidy, analysis-ready Pandas DataFrame.

Cleaning steps:
  - Strip currency symbols and convert price to float
  - Convert "In stock (22 available)" -> boolean + numeric stock count
  - Map star-rating words (One..Five) -> integers
  - Drop rows with missing critical fields
  - Drop duplicate products
"""

import re
import pandas as pd

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def clean_price(raw: str | None) -> float | None:
    if not raw:
        return None
    match = re.search(r"[\d.]+", raw)
    return float(match.group()) if match else None


def clean_availability(raw: str | None) -> tuple[bool, int]:
    if not raw:
        return False, 0
    in_stock = "in stock" in raw.lower()
    match = re.search(r"\((\d+)\s*available\)", raw)
    count = int(match.group(1)) if match else 0
    return in_stock, count


def transform(raw_records: list[dict]) -> pd.DataFrame:
    """Convert list of raw dicts into a cleaned DataFrame."""
    df = pd.DataFrame(raw_records)

    if df.empty:
        return df

    before = len(df)

    df["price"] = df["price_raw"].apply(clean_price)
    avail = df["availability_raw"].apply(clean_availability)
    df["in_stock"] = avail.apply(lambda x: x[0])
    df["stock_count"] = avail.apply(lambda x: x[1])
    df["rating"] = df["rating_word"].map(RATING_MAP)

    df = df.drop(columns=["price_raw", "availability_raw", "rating_word"])

    # Drop rows missing essential fields (name or price)
    df = df.dropna(subset=["name", "price"])

    # Remove duplicate products (same name + price)
    df = df.drop_duplicates(subset=["name", "price"])

    after = len(df)
    print(f"[TRANSFORM] {before} raw records -> {after} clean records "
          f"({before - after} dropped as duplicates/incomplete)")

    return df.reset_index(drop=True)
