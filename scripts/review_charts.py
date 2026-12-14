"""Build the GitHub README previews from tracked demo outputs."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / "projects"
INK, MUTED, GRID, BLUE, TEAL = "#122238", "#43576b", "#dce5ef", "#145bd7", "#087f76"


def label(x, y, value, size=16, color=INK, align="start", bold=False):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'text-anchor="{align}" font-weight="{700 if bold else 400}">{value}</text>')


def line(x1, y1, x2, y2, color, width=1, extra=""):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{color}" stroke-width="{width}" {extra}/>')


def base(title, subtitle, desc):
    return [('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 360" '
             'width="800" height="360" role="img" aria-labelledby="title desc">'),
            f'<title id="title">{title}</title><desc id="desc">{desc}</desc>',
            '<rect width="800" height="360" rx="18" fill="#f7faff"/>',
            '<g font-family="system-ui, sans-serif">',
            label(32, 45, title, 26, bold=True), label(32, 74, subtitle, 16, MUTED)]


def write(path, content):
    path.write_text("\n".join(content + ["</g></svg>", ""]), encoding="utf-8")


def retail():
    totals = Counter()
    with (ROOT / "data/monthly_sales.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            totals[row["month"]] += int(row["sales_pence"])
    chart = base("Retail sales by month", "All regions and channels · synthetic 2025 transactions",
                 "Monthly sales rise in October through December; the demo generator intentionally increases Q4 demand.")
    for tick in range(0, 46, 15):
        y = 282 - 4 * tick
        chart.extend([line(91, y, 757, y, GRID), label(78, y+5, f"£{tick}k", 14, MUTED, "end")])
    for i, (month, pence) in enumerate(sorted(totals.items())):
        x, height = 103 + 55*i, 4 * pence / 100_000
        chart.append(f'<rect x="{x}" y="{282-height:.2f}" width="32" height="{height:.2f}" '
                     f'rx="3" fill="{TEAL if i >= 9 else BLUE}"><title>{month}: £{pence/100:,.2f}</title></rect>')
        chart.append(label(x+16, 308, month[5:], 14, MUTED, "middle"))
    chart.append(label(32, 338, "Months 01–12 · Q4 is intentionally stronger in the simulation.", 14, MUTED))
    write(PROJECTS / "retail-performance/preview.svg", chart)


def growth():
    result = json.loads((PROJECTS / "marketing-incrementality/results.json").read_text(encoding="utf-8"))
    est, attributed, threshold = [result[k] for k in ("incremental_roas", "attributed_roas", "break_even_roas")]
    low, high = result["incremental_roas_ci95"]
    x = lambda n: round(111 + (n+0.5)*146, 2)
    chart = base("Attribution vs. incremental return", "Synthetic holdout experiment · revenue per £1 of media",
                 "Attributed ROAS is 2.61. Incremental ROAS is 0.18 with a 95% interval of minus 0.22 to 0.58, below the 2.50 break-even threshold.")
    for tick in (-0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3):
        chart.extend([line(x(tick), 131, x(tick), 276, GRID), label(x(tick), 302, f"{tick:g}×", 15, MUTED, "middle")])
    chart.extend([line(x(threshold), 130, x(threshold), 276, MUTED, 2, 'stroke-dasharray="5 5"'),
                  label(x(threshold)-7, 122, f"{threshold:.2f}× break-even", 15, MUTED, "end", True),
                  label(32, 169, "Attributed", 14, MUTED),
                  label(x(attributed)+15, 169, f"{attributed:.2f}×", 17, BLUE, "start", True),
                  f'<circle cx="{x(attributed)}" cy="164" r="7" fill="{BLUE}"/>',
                  label(32, 234, "Incremental", 14, MUTED),
                  line(x(low), 244, x(high), 244, TEAL, 4, 'stroke-linecap="round"'),
                  f'<circle cx="{x(est)}" cy="244" r="7" fill="{TEAL}"/>',
                  label(x(high)+14, 249, f"{est:.2f}× (95% interval {low:.2f} to {high:.2f})", 16, TEAL),
                  label(32, 338, "Attribution credits purchases; the holdout estimates what ads added.", 14, MUTED)])
    write(PROJECTS / "marketing-incrementality/preview.svg", chart)


if __name__ == "__main__":
    retail()
    growth()
