# Excel Sales Report Automation

**Turn a messy sales export into a clean, client-ready Excel report with charts, in one command.**

Many small businesses spend hours every week fixing spreadsheets by hand: retyping dates, unifying store names, removing duplicates and building the same pivot tables and charts again. This tool does all of it automatically and logs every fix, so the numbers can be trusted.

🇷🇺 [На русском ниже](#на-русском)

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

## На русском

**Автоматизация Excel-отчётов: «грязная» выгрузка продаж превращается в чистый отчёт с графиками одной командой.**

Многие небольшие компании каждую неделю тратят часы на ручную правку таблиц: перепечатывают даты, унифицируют названия, удаляют дубликаты и заново строят одни и те же сводные таблицы и графики. Этот скрипт делает всё это автоматически и записывает каждое исправление, чтобы цифрам можно было доверять.

### Что делает скрипт

| Проблема в исходном файле | Что делает скрипт |
|---|---|
| Даты в форматах `05.03.2026`, `2026-03-05`, `05/03/2026` | Приводит все к настоящим датам |
| Цены текстом: `85 грн`, `85,50`, `60 UAH` | Превращает в числа |
| `kyiv`, ` Kyiv `, `KYIV`, `Kiev` | Приводит к одному названию `Kyiv` |
| Опечатки: `Capuccino`, `Expresso` | Исправляет |
| Дубликаты, пустые строки, пропуски | Удаляет и считает, сколько удалено |

### Итоговый отчёт (`output/sales_report.xlsx`)

- **Summary**: ключевые показатели (выручка, заказы, средний чек, лучший магазин и товар) и графики
- **By month**: выручка по месяцам и рост к предыдущему месяцу
- **By product**: выручка по товарам и доля в общей выручке
- **By store**: рейтинг магазинов и таблица «магазин × месяц»
- **Clean data**: очищенная таблица с фильтрами
- **Data quality**: журнал всех исправлений исходного файла

Все графики — встроенные графики Excel: их можно редактировать без дополнительных программ.

### Быстрый старт

```bash
pip install -r requirements.txt
python generate_sample_data.py          # создаёт демо-файл с «грязными» данными
python main.py data/raw_sales.xlsx      # строит output/sales_report.xlsx
```

Свой файл (`.xlsx` или `.csv` со столбцами `Date, Store, Product, Qty, Price` и, по желанию, `Manager`):

```bash
python main.py path/to/your_export.xlsx -o output/report_november.xlsx
```

Данные в примере вымышленные: сеть кофеен в пяти городах.
