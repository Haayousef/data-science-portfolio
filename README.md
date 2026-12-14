# Hassan Yousef | Data Science & Analytics

MSc Data Science, University of Surrey. I’m interested in junior roles in data analytics, business intelligence and applied machine learning. My background is in electrical and electronic engineering; my MSc work included customer spending forecasts, a BigQuery/Looker Studio dashboard and language-guided robot manipulation.

## Start here

| If you’re hiring for… | Open this case study | What it demonstrates |
| --- | --- | --- |
| BI and reporting | [Retail Performance Explorer](projects/retail-performance/README.md) | Python and SQLite roll up **3,514 orders** to a sales dashboard without double-counting baskets or customers. Includes a chart, metric definitions and code. |
| Commercial and marketing analytics | [Marketing Incrementality Lab](projects/marketing-incrementality/README.md) | A simulated holdout test explains why **2.61× attributed ROAS** wasn’t enough to justify increasing spend. Includes a confidence interval and break-even comparison. |
| Applied ML and robotics | [Language-guided robot manipulation](robotics.md) | MSc dissertation case study: integration and debugging of a vision-to-motion pipeline in Python and ROS on a **physical Franka Panda**. |
| Sports analytics | [Football Fixture Load](projects/football-operations/README.md) | SQL flags **24 short turnarounds** in a simulated league. Includes a chart, a review queue and an editable Power BI project. |
| Operations and data quality | [Utility Billing Reconciliation](projects/utility-billing/README.md) | Recalculates charges and separates **three source-data problems** from **two amount exceptions** in a synthetic billing run. Includes an exception queue. |

The four analytics demos use synthetic data and were prepared with AI assistance. The robotics write-up describes my MSc work and does not include lab code or data. The retail demo is separate from my MSc Python/R group project, which used **500,000+ transaction rows** for customer spending forecasts and segmentation.

### Run the retail project

See the [retail case study’s run instructions](projects/retail-performance/README.md#run-locally).

## Review or reproduce

- **No setup:** Each linked case study can be read on GitHub and points to its supporting code, evidence and limitations.
- **Explore the dashboards:** Clone or download the repository and open `index.html` in a browser. GitHub itself shows the HTML source.
- **Rebuild and run the checks:** Run `python scripts/check.py` from the repository root with Python 3.9+ and Node.js. No API key or database server is required.
- **Power BI:** The football project includes an editable [Power BI project](projects/football-operations/power-bi/native/FixtureLoad.pbip) with embedded data. It passed Microsoft’s report-authoring validator; opening and refreshing it in Windows Power BI Desktop is not yet verified. There is no hosted Power BI report.
