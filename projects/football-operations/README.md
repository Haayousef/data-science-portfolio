# Football Fixture Load & Team Performance

**Decision:** Which fixtures should football operations review before finalising travel and recovery plans?

This is a portfolio demo using fictional teams, dates and scores. The browser dashboard is a working reference implementation. The Power BI folder contains an editable Power BI project with reusable Power Query and DAX source. It is not a hosted report or a tested PBIX.

![Chart of simulated short turnarounds by club](preview.svg)

## What to look at

- **56 matches / 112 team-matches** in an eight-team home-and-away schedule.
- **24 of 104** team-matches with a known prior fixture had a turnaround of three days or less (**23.1%**). Eight opening appearances are excluded from the denominator.
- The review queue ranks short turnarounds by shorter gap first, then a higher count of fixtures in the preceding 14 days. Reviewing these fixtures first gives an operations team a concrete place to start; it is not a recommendation about individual player selection.
- The dashboard supports club and venue filters. Filtered rows retain their full-schedule rest history, so toggling Away never counts only the previous away match.

## Why I calculate turnaround before filtering

Suppose a club plays away on 12 August, at home on 15 August, then away on 16 August. In an away-only view, the last gap can look like **four days** if the home match is dropped too early. The players actually had **one calendar day** between their last two fixtures. The [SQL](analysis.sql) calculates the prior fixture on the club’s full schedule; the venue filter only decides which rows to show.

The [schedule test](test_build.py) uses that exact sequence. It also checks that the 16 August row counts the two preceding matches in the 14-day window, not the current match, and that the first match has no previous-rest value rather than zero.

## Run and review

From this directory, using Python 3.9+ and optional Node.js for the JavaScript test:

```bash
python build.py
python preview.py
python -m unittest -v test_build
node dashboard.test.js
```

Open `index.html` in a browser. The generated data, HTML and JS are committed, so rebuilding isn't required to use it. [Raw fixtures](data/fixtures.csv) have one row per match. [The team-fixture mart](data/team_fixtures.csv) has two rows per match. [The SQL](analysis.sql) uses `LAG` for rest and counts dates in **[match date − 14, match date)**; it never uses future matches. Dates are calendar dates, so three days does **not** mean exactly 72 hours.

## Open the native Power BI report

1. Download the whole project directory or clone the repository; keep the report and semantic model folders beside one another.
2. On Windows, open [FixtureLoad.pbip](power-bi/native/FixtureLoad.pbip) using a current Power BI Desktop release. If needed, enable the project and enhanced report format features in Desktop.
3. Select **Home → Refresh** to load the embedded synthetic dataset. Nothing in the model connects to an external data source.
4. Check the cards: **112 team-matches**, **24 short turnarounds**, **23.1%** short turnaround rate. Alder City + Home should show **7** matches. The report includes club and venue slicers, a bar chart and match details.

The [report folder](power-bi/native/FixtureLoad.Report) and [model folder](power-bi/native/FixtureLoad.SemanticModel) were authored offline. Microsoft's report-authoring CLI returned zero errors or warnings; the metrics were verified against the SQL pipeline. Power BI Desktop's first open, refresh and rendered layout were not run. For Power BI project setup, see [Microsoft's project documentation](https://learn.microsoft.com/power-bi/developer/projects/projects-overview).

## Optional: rebuild manually

1. Open a new report, choose **Transform data**, and create a **Text** parameter named `TeamFixturesCsvPath` containing the full local path to `data/team_fixtures.csv`.
2. Create a blank query, paste [the Power Query source](power-bi/query.pq) into Advanced Editor, and rename the query **Team Fixtures**. Apply changes.
3. Use **New measure** once for each expression in [measures.dax](power-bi/measures.dax). Format **Short Turnaround Rate** as a percentage.
4. Create a club slicer (`team`) and venue slicer (`venue`), and cards for **Team Matches**, **Short Turnarounds**, **Short Turnaround Rate**, and **Points per Team Fixture**. Add a clustered bar chart with `team` and **Short Turnarounds**. Add an exception table with `team`, `opponent`, `match_date`, `rest_days`, `prior_14`; use categorical columns or “Don't summarize” and filter to nonblank `rest_days` ≤ 3.
5. Reconcile the default cards to **112**, **24**, and **23.1%**. Alder City should show **7** home matches and **7** away matches. These are expected checks verified in the browser/SQL version, not a claim of having run Power BI Desktop.

See [Microsoft’s Power Query parameter guide](https://learn.microsoft.com/power-query/power-query-query-parameters) for the parameter workflow.

## Limitations

The schedule doesn't include travel distance, player minutes or other competitions. Home and away observations of one fixture are related, so the team rows should not be treated as independent experimental observations. Results are deliberately synthetic and not caused by workload; points per match is descriptive. With real kickoff timestamps, I'd calculate turnaround in hours and bring in cup matches, travel and minutes played before using the results for planning.
