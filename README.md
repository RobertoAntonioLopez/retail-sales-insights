# Retail Sales Insights

A small Python and Pandas project that turns a raw retail order export into
clean, auditable data and actionable sales reports.

The goal is to answer three business questions: how revenue changes over time,
which product categories generate the most sales, and which regions perform best.

![Monthly and category net revenue](example_output/sales_overview.png)

## Sample results

The included dataset contains 484 fictional order records from January to June
2026. After validation and duplicate handling, 473 orders remain.

| Metric | Value |
| --- | ---: |
| Net revenue | $54,025.77 |
| Gross revenue | $56,898.66 |
| Orders | 473 |
| Units sold | 938 |
| Average order value | $114.22 |
| Rejected records | 11 |

- **March** had the highest net revenue ($13,211.08).
- **Electronics** generated 71.5% of net revenue.
- **West** was the leading region, contributing $16,968.48.

These are findings from a synthetic dataset, not actual business results.
The sample CSV is checked in, so running the analysis does not require an
external API or account.

## Getting started

Requires Python 3.10 or newer.

```bash
git clone https://github.com/RobertoAntonioLopez/retail-sales-insights.git
cd retail-sales-insights

python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
python -m pip install -e .

sales-insights --input data/orders.csv --output output
```

The command also works as `python -m sales_insights.cli`.

## Reports

| Output | Description |
| --- | --- |
| `clean_orders.csv` | Valid orders with gross and net revenue |
| `rejected_orders.csv` | Rejected records, original CSV row number and reason |
| `monthly_sales.csv` | Orders, units and revenue by month |
| `category_sales.csv` | Sales performance by product category |
| `region_sales.csv` | Sales performance by region |
| `summary.json` | Overall KPIs and processing counts |
| `sales_overview.png` | Monthly and category revenue visualization |

See [example output](example_output/) for a preview of the generated reports.
The CSV reports can be imported into Excel or Power BI.

## Data quality and revenue

The cleaning step trims text, standardizes category and region labels, parses
dates and validates numeric values. Required fields cannot be blank. Quantities
must be positive integers, prices positive and discounts between 0 and 100.

Identical normalized orders are deduplicated. If one order ID has conflicting
valid records, all versions are rejected rather than arbitrarily choosing one.
The original rejected values are preserved for review.

Each row represents a single-product order. Gross revenue is quantity multiplied
by unit price; net revenue is gross revenue less the percentage discount.
Amounts are rounded to cents per order. Average order value is net revenue
divided by the number of accepted orders. Taxes, refunds and shipping are not
modeled.

## Project structure

```text
sales_insights/
    cleaning.py      # validation and normalization
    analysis.py      # Pandas aggregations and KPIs
    reporting.py     # chart export
    cli.py           # pipeline entry point
data/                # sample data and schema
scripts/             # reproducible dataset generator
tests/               # unit and integration tests
example_output/      # generated report preview
```

## Tests

```bash
python -m unittest discover -v
```

The tests cover invalid input, data normalization, duplicate orders, conflicting
IDs, metric reconciliation and end-to-end CSV/report generation.

To regenerate the fictional data using the same seed:

```bash
python scripts/generate_sample.py
```

## Tools

Python · Pandas · Matplotlib · Git
