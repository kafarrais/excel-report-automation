"""Build a sales report from a messy Excel/CSV export in one command.

    python main.py data/raw_sales.xlsx
    python main.py data/raw_sales.xlsx -o output/report_november.xlsx
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from report.analysis import build_report
from report.cleaning import clean_sales
from report.excel_writer import write_report


def load(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    return pd.read_excel(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean a sales export and build an Excel report.")
    parser.add_argument("source", type=Path, help="raw sales file (.xlsx or .csv)")
    parser.add_argument("-o", "--output", type=Path, default=Path("output/sales_report.xlsx"))
    args = parser.parse_args(argv)

    if not args.source.exists():
        print(f"File not found: {args.source}", file=sys.stderr)
        return 1

    raw = load(args.source)
    clean, log = clean_sales(raw)
    report = build_report(clean)
    out = write_report(args.output, clean, report, log)

    print(f"Rows: {log.rows_in} in source -> {log.rows_out} clean")
    for issue, count in log.entries:
        print(f"  - {issue}: {count}")
    print(f"Report saved to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
