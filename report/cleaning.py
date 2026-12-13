"""Turn a messy sales table into clean, typed data and log every fix."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import pandas as pd

REQUIRED_COLUMNS = ["Date", "Store", "Product", "Qty", "Price"]

# Known misspellings -> canonical names. Extend these for a new client.
STORE_ALIASES = {
    "kiev": "Kyiv",
    "odessa": "Odesa",
    "kharkov": "Kharkiv",
}

PRODUCT_ALIASES = {
    "expresso": "Espresso",
    "capuccino": "Cappuccino",
    "flatwhite": "Flat White",
    "croisant": "Croissant",
    "cheese cake": "Cheesecake",
}

DATE_FORMATS = ["%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"]


@dataclass
class CleaningLog:
    """What was changed, so the client can trust the numbers."""

    rows_in: int = 0
    rows_out: int = 0
    entries: list[tuple[str, int]] = field(default_factory=list)

    def add(self, issue: str, count: int) -> None:
        if count:
            self.entries.append((issue, int(count)))

    def to_frame(self) -> pd.DataFrame:
        rows = [("Rows in source file", self.rows_in)]
        rows += self.entries
        rows.append(("Rows in clean data", self.rows_out))
        return pd.DataFrame(rows, columns=["Check", "Rows"])


def normalize_name(value, aliases: dict[str, str]):
    """' kyiv ' -> 'Kyiv', 'Kiev' -> 'Kyiv', 'flat white' -> 'Flat White'."""
    if pd.isna(value):
        return None
    text = re.sub(r"\s+", " ", str(value)).strip()
    if not text:
        return None
    key = text.lower()
    if key in aliases:
        return aliases[key]
    return text.title()


def parse_number(value):
    """Parse 85, '85,50', '85 грн', '3 pcs', '1 250.00' into a float."""
    if pd.isna(value):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).lower()
    text = re.sub(r"[^\d,.\-]", "", text)  # drop currency, units and spaces
    text = text.replace(",", ".")
    if text.count(".") > 1:  # '1.250.00' -> '1250.00'
        head, _, tail = text.rpartition(".")
        text = head.replace(".", "") + "." + tail
    try:
        return float(text)
    except ValueError:
        return None


def parse_date(value):
    """Accept real Excel dates and the common text formats."""
    if pd.isna(value):
        return pd.NaT
    if isinstance(value, pd.Timestamp):
        return value.normalize()
    if hasattr(value, "year"):  # datetime / date
        return pd.Timestamp(value).normalize()
    text = str(value).strip()
    for fmt in DATE_FORMATS:
        try:
            return pd.to_datetime(text, format=fmt)
        except ValueError:
            continue
    return pd.NaT


def clean_sales(raw: pd.DataFrame) -> tuple[pd.DataFrame, CleaningLog]:
    log = CleaningLog(rows_in=len(raw))

    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError(f"Source file is missing columns: {', '.join(missing)}")

    df = raw.copy()

    empty = df.isna().all(axis=1)
    log.add("Empty rows removed", empty.sum())
    df = df[~empty]

    # --- names -----------------------------------------------------------
    for col, aliases in (("Store", STORE_ALIASES), ("Product", PRODUCT_ALIASES)):
        before = df[col].astype("string")
        df[col] = df[col].map(lambda v, a=aliases: normalize_name(v, a))
        changed = (before.fillna("") != df[col].astype("string").fillna("")).sum()
        log.add(f"{col} names fixed (typos, spaces, case)", changed)

    if "Manager" in df.columns:
        no_manager = df["Manager"].isna().sum()
        df["Manager"] = df["Manager"].fillna("Unknown")
        log.add("Missing manager set to 'Unknown'", no_manager)

    # --- numbers & dates ---------------------------------------------------
    text_prices = df["Price"].map(lambda v: isinstance(v, str)).sum()
    text_qty = df["Qty"].map(lambda v: isinstance(v, str)).sum()
    df["Price"] = df["Price"].map(parse_number)
    df["Qty"] = df["Qty"].map(parse_number)
    log.add("Prices converted from text ('85 грн', '85,50')", text_prices)
    log.add("Quantities converted from text ('3 pcs')", text_qty)

    text_dates = df["Date"].map(lambda v: isinstance(v, str)).sum()
    df["Date"] = df["Date"].map(parse_date)
    log.add("Dates converted from text formats", text_dates)

    # --- drop what cannot be trusted ---------------------------------------
    bad = df[REQUIRED_COLUMNS].isna().any(axis=1) | (df["Qty"] <= 0) | (df["Price"] <= 0)
    log.add("Rows removed: missing or invalid date/qty/price", bad.sum())
    df = df[~bad]

    dupes = df.duplicated()
    log.add("Duplicate rows removed", dupes.sum())
    df = df[~dupes]

    df["Qty"] = df["Qty"].astype(int)
    df["Revenue"] = (df["Qty"] * df["Price"]).round(2)
    df = df.sort_values(["Date", "Store", "Product"]).reset_index(drop=True)

    log.rows_out = len(df)
    return df, log
