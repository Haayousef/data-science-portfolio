# Retail Performance Explorer

**Business question:** Where did sales change, and was the shift driven by order volume or basket value?

**Preview:** The all-data view shows **£405,666.60 in sales**, **3,514 orders**, **549 distinct customers** and **£115.44 average order value**. October had the highest sales at **£40,966.42**. The dataset is synthetic and the generator intentionally boosts Q4 demand; the result is a reporting example, not a finding about real shoppers.

![Monthly synthetic retail sales, with a stronger fourth quarter](preview.svg)

## Work through a review

1. Start with all months and compare **Sales**, **Orders** and **Average order value**. An increase in sales doesn't tell you by itself whether baskets grew or more people placed orders.
2. Use the region and channel filters to narrow the comparison. Treat the date range as part of the result; it controls which customers qualify.
3. Cross-check sales and orders against the [monthly CSV](../../data/monthly_sales.csv). Do not add the distinct customer counts across rows: a shopper can appear in multiple months or channels.

## Data and implementation

| Measure | Calculation |
| --- | --- |
| Sales | Sum of quantity × unit price, in integer pence. The demo excludes taxes, discounts and returns. |
| Orders | Count after collapsing line items to order grain. |
| Distinct customers | Union the customer IDs across all matching month, channel and region buckets. |
| Average order value | Selected sales divided by selected orders. |

The [Python/SQLite pipeline](../../scripts/build.py) generates line items, creates order-level aggregates and exports monthly reporting data. The [browser code](../../dashboard.js) uses those outputs instead of recomputing the line-level rollups. [Tests](../../tests) cover the order and customer counts and the dashboard filter logic.

## Run locally

From the repository root, with Python 3.9+:

```bash
python scripts/build.py
python -m unittest discover -s tests -v
python -m http.server 8000
```

Open `http://localhost:8000/#retail`. [View the HTML source on GitHub](../../index.html). If you use the committed demo data, no rebuild is needed.

This AI-assisted reporting demo is separate from the MSc group project on spending forecasts and segmentation and from the MSc BigQuery/Looker Studio work.
