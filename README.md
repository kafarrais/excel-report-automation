# Excel Sales Report Automation

**Turn a messy sales export into a clean, client-ready Excel report with charts, in one command.**

Many small businesses spend hours every week fixing spreadsheets by hand: retyping dates, unifying store names, removing duplicates and building the same pivot tables and charts again. This tool does all of it automatically and logs every fix, so the numbers can be trusted.

🇺🇦 [Українською нижче](#українською)

## What it does

| Problem in the source file | What the script does |
|---|---|
| Dates as `05.03.2026`, `2026-03-05`, `05/03/2026` or real Excel dates | Converts all of them to real dates |
| Prices typed as text: `85 грн`, `85,50`, `60 UAH` | Parses them into numbers |
| `kyiv`, ` Kyiv `, `KYIV`, `Kiev` | Unifies them to `Kyiv` (spelling aliases are configurable) |
| `Capuccino`, `Expresso`, `flat white` | Fixes typos and casing |
| Duplicated rows, empty rows, missing values | Removes them and reports how many |

### The output report (`output/sales_report.xlsx`)

- **Summary**: KPIs (revenue, orders, average order, best store and product) plus charts
- **By month**: revenue trend and month-over-month growth
- **By product**: revenue, items sold, share of revenue, pie chart
- **By store**: store ranking, plus a store × month table and a stacked chart
- **Clean data**: the cleaned table with filters, ready for further analysis
- **Data quality**: a log of every fix made to the source file

All charts are native Excel charts. The client can edit them, and they need no extra software.

## Quick start

```bash
pip install -r requirements.txt
python generate_sample_data.py          # creates a messy demo file: data/raw_sales.xlsx
python main.py data/raw_sales.xlsx      # builds output/sales_report.xlsx
```

Use your own file (`.xlsx` or `.csv` with the columns `Date, Store, Product, Qty, Price`, and optionally `Manager`):

```bash
python main.py path/to/your_export.xlsx -o output/report_november.xlsx
```

Example console output:

```
Rows: 2072 in source -> 1967 clean
  - Empty rows removed: 12
  - Prices converted from text ('85 грн', '85,50'): 831
  - Dates converted from text formats: 950
  - Duplicate rows removed: 68
Report saved to output/sales_report.xlsx
```

## Tests

```bash
python -m pytest -q
```

## Project structure

```
main.py                  # command-line entry point
generate_sample_data.py  # generates a realistic messy dataset for the demo
report/cleaning.py       # parsing and normalization, with a log of each fix
report/analysis.py       # KPIs and aggregations
report/excel_writer.py   # styled Excel output with native charts
tests/                   # pytest tests
```

**Tech:** Python, pandas, openpyxl, pytest

---

## Українською

**Автоматизація Excel-звітів: «брудна» вивантажка продажів перетворюється на чистий звіт із графіками однією командою.**

Скрипт сам:
- приводить дати в різних форматах до справжніх дат;
- перетворює ціни на кшталт «85 грн» чи «85,50» на числа;
- виправляє назви міст і товарів (`Kiev` → `Kyiv`, `Capuccino` → `Cappuccino`);
- видаляє дублікати, порожні рядки та рядки з неповними даними;
- будує Excel-звіт з аркушами «Підсумок», «По місяцях», «По товарах», «По магазинах», «Чисті дані» та «Якість даних» (журнал усіх виправлень).

Запуск:

```bash
pip install -r requirements.txt
python generate_sample_data.py
python main.py data/raw_sales.xlsx
```

Дані в прикладі вигадані: мережа кав'ярень у п'яти містах України.
