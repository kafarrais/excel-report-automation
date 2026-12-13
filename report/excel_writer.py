"""Write a formatted, client-ready Excel report with native Excel charts."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from .analysis import ReportData
from .cleaning import CleaningLog

ACCENT = "1F4E79"
LIGHT = "DDEBF7"
HEADER_FONT = Font(bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", fgColor=ACCENT)
ZEBRA_FILL = PatternFill("solid", fgColor="F3F8FC")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

MONEY = '#,##0.00 "₴"'
INT = "#,##0"
PCT = "0.0%"

# column name -> number format
FORMATS = {
    "Revenue": MONEY,
    "Price": MONEY,
    "Avg. price": MONEY,
    "Avg. order": MONEY,
    "Orders": INT,
    "Items": INT,
    "Qty": INT,
    "Rows": INT,
    "Share of revenue": PCT,
    "Growth vs prev. month": PCT,
    "Date": "dd.mm.yyyy",
}


def write_table(ws: Worksheet, df: pd.DataFrame, start_row: int = 1, start_col: int = 1) -> None:
    """Write a DataFrame as a styled table: header, borders, zebra rows, formats."""
    for j, name in enumerate(df.columns, start=start_col):
        cell = ws.cell(row=start_row, column=j, value=str(name))
        cell.font, cell.fill, cell.border = HEADER_FONT, HEADER_FILL, BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for i, row in enumerate(df.itertuples(index=False), start=start_row + 1):
        for j, (name, value) in enumerate(zip(df.columns, row), start=start_col):
            if pd.isna(value):
                value = None
            elif isinstance(value, pd.Timestamp):
                value = value.to_pydatetime()
            cell = ws.cell(row=i, column=j, value=value)
            cell.border = BORDER
            fmt = FORMATS.get(str(name))
            if fmt is None and isinstance(value, float):
                fmt = MONEY  # store columns in pivot tables hold revenue
            if fmt:
                cell.number_format = fmt
            if (i - start_row) % 2 == 0:
                cell.fill = ZEBRA_FILL

    for j, name in enumerate(df.columns, start=start_col):
        values = [str(name)] + [str(v) for v in df.iloc[:, j - start_col].head(200)]
        width = min(max(len(v) for v in values) + 4, 45)
        letter = get_column_letter(j)
        ws.column_dimensions[letter].width = max(ws.column_dimensions[letter].width or 0, width)


def add_title(ws: Worksheet, title: str, subtitle: str = "") -> None:
    ws["A1"] = title
    ws["A1"].font = Font(bold=True, size=16, color=ACCENT)
    if subtitle:
        ws["A2"] = subtitle
        ws["A2"].font = Font(italic=True, color="7F7F7F")


def _percent_labels() -> DataLabelList:
    labels = DataLabelList()
    labels.showPercent = True
    labels.showVal = labels.showCatName = labels.showSerName = labels.showLegendKey = False
    return labels


def _bar(title: str, y_title: str, height: float = 8, width: float = 16) -> BarChart:
    chart = BarChart()
    chart.title, chart.y_axis.title = title, y_title
    chart.height, chart.width = height, width
    chart.legend = None
    chart.y_axis.majorGridlines = None
    chart.y_axis.number_format = INT
    return chart


def write_report(path: Path, clean: pd.DataFrame, report: ReportData, log: CleaningLog) -> Path:
    wb = Workbook()
    n_months = len(report.by_month)

    # ---- Summary -----------------------------------------------------------
    ws = wb.active
    ws.title = "Summary"
    add_title(ws, "Sales report", "Generated automatically from the raw sales export")
    write_table(ws, report.kpis, start_row=4)
    ws["B5"].number_format = MONEY
    ws["B8"].number_format = MONEY
    for row in range(5, 5 + len(report.kpis)):
        ws.cell(row=row, column=2).alignment = Alignment(horizontal="right")
        ws.cell(row=row, column=1).font = Font(bold=True)

    # monthly data lives on "By month"; charts on Summary point at it
    ws_m = wb.create_sheet("By month")
    add_title(ws_m, "Revenue by month")
    write_table(ws_m, report.by_month, start_row=3)

    line = LineChart()
    line.title, line.y_axis.title = "Revenue by month", "UAH"
    line.height, line.width = 8, 18
    line.legend = None
    line.add_data(Reference(ws_m, min_col=4, min_row=3, max_row=3 + n_months), titles_from_data=True)
    line.set_categories(Reference(ws_m, min_col=1, min_row=4, max_row=3 + n_months))
    line.y_axis.number_format = INT
    line.series[0].smooth = True
    line.series[0].graphicalProperties.line.width = 28000
    ws.add_chart(line, "D4")

    # ---- By product --------------------------------------------------------
    ws_p = wb.create_sheet("By product")
    add_title(ws_p, "Revenue by product")
    write_table(ws_p, report.by_product, start_row=3)
    n_p = len(report.by_product)
    pie = PieChart()
    pie.title, pie.height, pie.width = "Share of revenue", 9, 12
    pie.add_data(Reference(ws_p, min_col=3, min_row=3, max_row=3 + n_p), titles_from_data=True)
    pie.set_categories(Reference(ws_p, min_col=1, min_row=4, max_row=3 + n_p))
    pie.dataLabels = _percent_labels()
    ws_p.add_chart(pie, "H3")
    ws.add_chart(_copy_pie(ws_p, n_p), "D21")

    # ---- By store ----------------------------------------------------------
    ws_s = wb.create_sheet("By store")
    add_title(ws_s, "Revenue by store")
    write_table(ws_s, report.by_store, start_row=3)
    n_s = len(report.by_store)
    bar = _bar("Revenue by store", "UAH")
    bar.add_data(Reference(ws_s, min_col=4, min_row=3, max_row=3 + n_s), titles_from_data=True)
    bar.set_categories(Reference(ws_s, min_col=1, min_row=4, max_row=3 + n_s))
    ws_s.add_chart(bar, "I3")

    sm_row = n_s + 7
    ws_s.cell(row=sm_row - 1, column=1, value="Revenue by store and month").font = Font(bold=True, size=12, color=ACCENT)
    write_table(ws_s, report.store_month, start_row=sm_row)
    stacked = BarChart()
    stacked.type, stacked.grouping, stacked.overlap = "col", "stacked", 100
    stacked.title, stacked.y_axis.title = "Store revenue by month", "UAH"
    stacked.height, stacked.width = 9, 18
    stacked.y_axis.number_format = INT
    n_cols = report.store_month.shape[1]
    stacked.add_data(
        Reference(ws_s, min_col=2, max_col=n_cols, min_row=sm_row, max_row=sm_row + n_months),
        titles_from_data=True,
    )
    stacked.set_categories(Reference(ws_s, min_col=1, min_row=sm_row + 1, max_row=sm_row + n_months))
    ws_s.add_chart(stacked, f"I{sm_row}")

    # ---- Clean data & data quality ----------------------------------------
    ws_d = wb.create_sheet("Clean data")
    write_table(ws_d, clean)
    ws_d.freeze_panes = "A2"
    ws_d.auto_filter.ref = ws_d.dimensions

    ws_q = wb.create_sheet("Data quality")
    add_title(ws_q, "What was fixed in the source file")
    write_table(ws_q, log.to_frame(), start_row=3)

    for sheet in wb.worksheets:
        sheet.sheet_view.showGridLines = False
    ws_d.sheet_view.showGridLines = True

    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path


def _copy_pie(ws_p: Worksheet, n_p: int) -> PieChart:
    pie = PieChart()
    pie.title, pie.height, pie.width = "Revenue by product", 9, 12
    pie.add_data(Reference(ws_p, min_col=3, min_row=3, max_row=3 + n_p), titles_from_data=True)
    pie.set_categories(Reference(ws_p, min_col=1, min_row=4, max_row=3 + n_p))
    pie.dataLabels = _percent_labels()
    return pie
