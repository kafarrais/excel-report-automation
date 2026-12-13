"""Generate a realistic *messy* sales spreadsheet for a fictional coffee shop chain.

The output imitates what clients usually send: mixed date formats, prices typed
as text ("85 грн", "85,50"), typos and inconsistent casing in names,
duplicated rows, empty rows and missing values.

Usage:
    python generate_sample_data.py            # writes data/raw_sales.xlsx
"""

from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

SEED = 42

STORES = {
    "Kyiv": ["Kyiv", "kyiv", " Kyiv ", "KYIV", "Kiev"],
    "Lviv": ["Lviv", "lviv", "Lviv ", "LVIV"],
    "Odesa": ["Odesa", "odesa", "Odessa", " Odesa"],
    "Kharkiv": ["Kharkiv", "kharkiv", "Kharkov"],
    "Dnipro": ["Dnipro", "dnipro ", "DNIPRO"],
}

# canonical name -> (base price UAH, popularity weight, messy spellings)
PRODUCTS = {
    "Espresso": (55, 18, ["Espresso", "espresso", "Expresso", "ESPRESSO "]),
    "Americano": (60, 22, ["Americano", "americano", " Americano"]),
    "Cappuccino": (75, 20, ["Cappuccino", "Capuccino", "cappuccino"]),
    "Latte": (80, 20, ["Latte", "latte", "Latte "]),
    "Flat White": (85, 8, ["Flat White", "flat white", "Flatwhite"]),
    "Croissant": (65, 7, ["Croissant", "croissant", "Croisant"]),
    "Cheesecake": (110, 5, ["Cheesecake", "cheesecake", "Cheese cake"]),
}

MANAGERS = ["Olena K.", "Taras M.", "Iryna S.", "Andrii P.", "Sofiia L."]


def messy_date(d: date, rng: random.Random):
    """Return the date in one of several formats people actually type."""
    choice = rng.random()
    if choice < 0.55:
        return pd.Timestamp(d)  # a real Excel date
    if choice < 0.75:
        return d.strftime("%d.%m.%Y")
    if choice < 0.90:
        return d.strftime("%Y-%m-%d")
    return d.strftime("%d/%m/%Y")


def messy_price(price: float, rng: random.Random):
    choice = rng.random()
    if choice < 0.6:
        return price
    if choice < 0.75:
        return f"{price:.2f}".replace(".", ",")
    if choice < 0.9:
        return f"{price:g} грн"
    return f"{price:g} UAH"


def messy_qty(qty: int, rng: random.Random):
    choice = rng.random()
    if choice < 0.85:
        return qty
    if choice < 0.95:
        return str(qty)
    return f"{qty} pcs"


def generate(n_rows: int = 2000, seed: int = SEED) -> pd.DataFrame:
    rng = random.Random(seed)
    start = date(2026, 1, 1)
    product_names = list(PRODUCTS)
    weights = [PRODUCTS[p][1] for p in product_names]

    rows = []
    for _ in range(n_rows):
        day = start + timedelta(days=rng.randint(0, 333))  # Jan..Nov
        store = rng.choice(list(STORES))
        product = rng.choices(product_names, weights=weights)[0]
        base, _, spellings = PRODUCTS[product]
        # small seasonal price increase in the second half of the year
        price = base + (5 if day.month >= 7 else 0)
        qty = rng.choices([1, 2, 3, 4, 5, 10], weights=[45, 25, 12, 8, 6, 4])[0]

        rows.append(
            {
                "Date": messy_date(day, rng),
                "Store": rng.choice(STORES[store]),
                "Product": rng.choice(spellings),
                "Qty": messy_qty(qty, rng),
                "Price": messy_price(price, rng),
                "Manager": rng.choice(MANAGERS) if rng.random() > 0.03 else None,
            }
        )

    df = pd.DataFrame(rows)

    # Typical problems: duplicated rows, blank rows, missing critical values
    dupes = df.sample(n=60, random_state=seed)
    df = pd.concat([df, dupes], ignore_index=True)

    for idx in rng.sample(range(len(df)), 15):
        df.loc[idx, "Price"] = None
    for idx in rng.sample(range(len(df)), 10):
        df.loc[idx, "Qty"] = None

    blank = pd.DataFrame([{c: None for c in df.columns}] * 12)
    df = pd.concat([df, blank], ignore_index=True)

    return df.sample(frac=1, random_state=seed).reset_index(drop=True)


def main() -> None:
    out = Path(__file__).parent / "data" / "raw_sales.xlsx"
    out.parent.mkdir(exist_ok=True)
    generate().to_excel(out, index=False, sheet_name="Sales")
    print(f"Sample data written to {out}")


if __name__ == "__main__":
    main()
