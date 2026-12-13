"""Aggregations that a business owner actually asks for."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class ReportData:
    kpis: pd.DataFrame
    by_month: pd.DataFrame
    by_product: pd.DataFrame
    by_store: pd.DataFrame
    store_month: pd.DataFrame


def build_report(df: pd.DataFrame) -> ReportData:
    total_revenue = df["Revenue"].sum()
    orders = len(df)

    kpis = pd.DataFrame(
        [
            ("Total revenue, UAH", round(total_revenue, 2)),
            ("Orders", orders),
            ("Items sold", int(df["Qty"].sum())),
            ("Average order, UAH", round(total_revenue / orders, 2) if orders else 0),
            ("Period", f"{df['Date'].min():%d.%m.%Y} – {df['Date'].max():%d.%m.%Y}"),
            ("Best store", df.groupby("Store")["Revenue"].sum().idxmax()),
            ("Best product", df.groupby("Product")["Revenue"].sum().idxmax()),
        ],
        columns=["Metric", "Value"],
    )

    month = df["Date"].dt.to_period("M")
    by_month = (
        df.groupby(month)
        .agg(Orders=("Revenue", "size"), Items=("Qty", "sum"), Revenue=("Revenue", "sum"))
        .reset_index()
        .rename(columns={"Date": "Month"})
    )
    by_month["Month"] = by_month["Month"].dt.strftime("%Y-%m")
    by_month["Growth vs prev. month"] = by_month["Revenue"].pct_change()

    by_product = (
        df.groupby("Product")
        .agg(Items=("Qty", "sum"), Revenue=("Revenue", "sum"), Avg_price=("Price", "mean"))
        .sort_values("Revenue", ascending=False)
        .reset_index()
        .rename(columns={"Avg_price": "Avg. price"})
    )
    by_product["Share of revenue"] = by_product["Revenue"] / total_revenue

    by_store = (
        df.groupby("Store")
        .agg(Orders=("Revenue", "size"), Items=("Qty", "sum"), Revenue=("Revenue", "sum"))
        .sort_values("Revenue", ascending=False)
        .reset_index()
    )
    by_store["Avg. order"] = by_store["Revenue"] / by_store["Orders"]
    by_store["Share of revenue"] = by_store["Revenue"] / total_revenue

    store_month = df.assign(Month=month.dt.strftime("%Y-%m")).pivot_table(
        index="Month", columns="Store", values="Revenue", aggfunc="sum", fill_value=0
    )
    store_month = store_month[by_store["Store"]].reset_index()  # best stores first

    return ReportData(kpis, by_month, by_product, by_store, store_month)
