# Hassan Yousef | Data Science & Analytics

I’m an MSc Data Science graduate from the University of Surrey with an electrical and electronic engineering background. This portfolio covers how I approach data quality, commercial measurement, reporting and applied machine learning.

| Project | What to look at |
| --- | --- |
| [Football Fixture Load & Team Performance](projects/football-operations/README.md) | Sports operations dashboard with SQL schedule metrics, tested browser filters and an editable Power BI project. |
| [Utility Billing Reconciliation](projects/utility-billing/README.md) | Synthetic operations case study: reconcile meter readings, rates and bills and prioritise exceptions. |
| [Marketing Incrementality](projects/marketing-incrementality/README.md) | Synthetic commercial measurement case study: compare attributed revenue with incremental impact and make a budget recommendation. |
| [Retail Performance Explorer](index.html) | Runnable Python/SQLite pipeline and an interactive dashboard for sales, orders and distinct customers. A new portfolio demo, using generated data. |
| [Language-guided robot manipulation](robotics.md) | MSc dissertation case study on connecting vision-language perception and learning from demonstration on a physical Franka Panda. A write-up, not a release of lab code. |

## What is ready to review?

The four analytics demos include source code, synthetic data, results, tests and a browser page. The robotics project is a dissertation case study, not a runnable robot package. The football project includes an editable Power BI project with a written report definition and embedded data. The files pass Microsoft’s validator, but a Windows Desktop open and refresh have not been verified. No Power BI Service demo is hosted.

To view the dashboard pages, download or clone this repository and open `index.html`. GitHub renders the Markdown case studies here but shows HTML files as source.

## Check the analytics demos

Run `python scripts/check.py` from the repository root with Python 3.9+ and Node.js. It rebuilds and tests the four analytics demos, then checks internal HTML links and sample headline values against generated data.

## Run the retail project

```bash
python scripts/build.py
python -m unittest discover -s tests -v
python -m http.server 8000
```

Open `http://localhost:8000` or open `index.html` directly for the portfolio and prebuilt demos. Python 3.9+; no third-party packages, database server, API key or real customer data required. The source for the pipeline is in [scripts/build.py](scripts/build.py). Its outputs are [monthly_sales.csv](data/monthly_sales.csv), for spreadsheet review, and the dashboard's local JavaScript data file.

### How the metrics work

- **Sales:** quantities × unit prices, summed in integer pence. The demo has no tax, returns or discounts.
- **Orders:** counted after collapsing line items to one row per order, so multi-item baskets do not inflate the count.
- **Customers:** deduplicated across the entire selection. Do not sum customer counts from different rows in the CSV.
- **Average order value:** selected sales divided by selected orders.

The dashboard answers where sales came from and how they changed over time. It does not infer why they changed. Q4 demand is intentionally higher in the data generator; the demo cannot establish seasonality or business impact. This demo is separate from my MSc group project, which used Python and R to forecast spending and segment customers across 500,000+ transaction rows, and from my BigQuery/Looker Studio coursework dashboard.

The synthetic portfolio demos were prepared with AI assistance. The robotics page describes my academic work; no collaborative source code or lab data is included.
