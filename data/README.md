# Sample data

`orders.csv` contains fictional retail orders generated with a fixed seed by
`scripts/generate_sample.py`. It does not represent an actual business or customers.

Each row should represent one order for a single product. All monetary amounts
are in USD and discounts are percentage points (10 means 10%).

| Field | Description |
| --- | --- |
| order_id | Unique order identifier |
| order_date | Calendar date (YYYY-MM-DD) |
| region | Sales region |
| category | Product category |
| product | Product name |
| quantity | Positive whole number of units |
| unit_price | Price per unit before discount |
| discount_pct | Percentage discount, from 0 to 100 |

The export intentionally includes inconsistent capitalization, missing values,
invalid numbers and dates, exact duplicates and conflicting order IDs.
