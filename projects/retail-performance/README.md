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

The [Python/SQLite pipeline](../../scripts/build.py) rolls line items up to one row per order before it builds the monthly export. The [browser code](../../dashboard.js) then combines the relevant monthly groups when a filter changes.

### One basket, two lines

Start with a basket containing two £3 items on one line and a £4 item on the other. The [SQL test](../../tests/test_build.py) expects one £10 order. Counting the two line rows as orders would make the reported basket value £5 even though total sales would still look right.

The same kind of mistake can slip into a customer KPI. One person might shop online in January and in store in February. Each segment correctly counts them once, but the combined view should also count them once. The dashboard keeps customer IDs in the demo data so it can do that after a filter changes. For real customer data, I’d keep those identifiers server-side.

## Run locally

From the repository root, with Python 3.9+:

```bash
python scripts/build.py
python -m unittest discover -s tests -v
python -m http.server 8000
```

Open `http://localhost:8000/#retail`. [View the HTML source on GitHub](../../index.html). If you use the committed demo data, no rebuild is needed.

This reporting demo is separate from the MSc group project on spending forecasts and segmentation and from the MSc BigQuery/Looker Studio work.
