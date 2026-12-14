"""Rebuild portfolio demos and cross-check surfaces a reviewer sees."""
import csv
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / "projects"


def run(directory, *args):
    subprocess.run(args, cwd=directory, check=True)


class InternalLinks(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path

    def handle_starttag(self, _tag, attrs):
        for key, value in attrs:
            if key not in {"href", "src"} or not value:
                continue
            link = urlsplit(value)
            if link.path and not (link.scheme or link.netloc):
                target = self.path.parent / unquote(link.path)
                if not target.is_file():
                    raise AssertionError(f"{self.path.relative_to(ROOT)}: broken link {value}")


def main():
    py = sys.executable
    bill = PROJECTS / "utility-billing"
    growth = PROJECTS / "marketing-incrementality"
    sports = PROJECTS / "football-operations"
    run(ROOT, py, "scripts/build.py")
    run(ROOT, py, "-m", "unittest", "discover", "-s", "tests", "-v")
    run(ROOT, "node", "tests/dashboard.test.js")
    for path, script, test in ((bill, "reconcile.py", "test_reconcile"),
                               (growth, "analyze.py", "test_analyze"),
                               (sports, "build.py", "test_build")):
        run(path, py, script)
        run(path, py, "-m", "unittest", "-v", test)
    run(sports, py, "preview.py")
    run(ROOT, py, "scripts/review_charts.py")
    run(sports, "node", "dashboard.test.js")
    run(ROOT, "node", "tests/render.test.js")

    for page in ROOT.rglob("*.html"):
        InternalLinks(page).feed(page.read_text(encoding="utf-8"))

    with (bill / "data/reconciliation.csv").open(newline="", encoding="utf-8") as f:
        reconciled = list(csv.DictReader(f))
    p1 = [r for r in reconciled if r["priority"].startswith("P1")]
    p2 = [r for r in reconciled if r["priority"].startswith("P2")]
    gross = sum(abs(int(r["variance_pence"])) for r in p2) / 100
    bill_page = (bill / "index.html").read_text(encoding="utf-8")
    for metric in (str(len(reconciled)), str(len(p1) + len(p2)), str(len(p1)), f"£{gross:,.0f}"):
        assert f"<dd>{metric}</dd>" in bill_page, metric

    result = json.loads((growth / "results.json").read_text(encoding="utf-8"))
    growth_page = (growth / "index.html").read_text(encoding="utf-8")
    for metric in ("attributed_roas", "incremental_roas", "break_even_roas"):
        assert f"<dd>{result[metric]:.2f}×</dd>" in growth_page, metric
    print("Verified local page links and published headline metrics.")


if __name__ == "__main__":
    main()
