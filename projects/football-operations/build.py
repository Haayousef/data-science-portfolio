"""Rebuild a fictional schedule and a team-fixture analytics mart."""
import csv
import json
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEAMS = ["Alder City", "Bramble United", "Cedar Rovers", "Dale Athletic",
         "Elm Town", "Fen Albion", "Harbour FC", "Vale Wanderers"]
ROUND_OFFSETS = [0, 7, 14, 18, 21, 28, 32, 39, 46, 50, 53, 60, 63, 70]


def fixtures():
    rng = random.Random(29)
    rotation = TEAMS.copy()
    rounds = []
    for week in range(len(rotation) - 1):
        pairs = [(rotation[i], rotation[-i - 1]) for i in range(len(rotation) // 2)]
        rounds.append([pair[::-1] if (week + i) % 2 else pair for i, pair in enumerate(pairs)])
        rotation = [rotation[0], rotation[-1], *rotation[1:-1]]
    home_and_away = rounds + [[pair[::-1] for pair in week] for week in rounds]
    rows = []
    for week, pairs in enumerate(home_and_away):
        for i, (home, away) in enumerate(pairs):
            day = date(2025, 8, 16) + timedelta(days=ROUND_OFFSETS[week] + (i + week) % 2)
            h = rng.choices(range(5), [18, 29, 29, 18, 6])[0]
            a = rng.choices(range(5), [27, 32, 24, 13, 4])[0]
            rows.append((len(rows)+1,day.isoformat(),home,away,h,a))
    return rows


def mart(rows):
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE fixtures (
          fixture_id INTEGER PRIMARY KEY, match_date TEXT NOT NULL,
          home_team TEXT NOT NULL, away_team TEXT NOT NULL,
          home_goals INTEGER NOT NULL CHECK(home_goals >= 0),
          away_goals INTEGER NOT NULL CHECK(away_goals >= 0),
          UNIQUE(match_date,home_team,away_team), CHECK(home_team <> away_team)
        )""")
        db.executemany("INSERT INTO fixtures VALUES (?,?,?,?,?,?)", rows)
        return [dict(row) for row in db.execute((ROOT / "analysis.sql").read_text())]


def write_outputs():
    directory = ROOT / "data"
    directory.mkdir(exist_ok=True)
    source = fixtures()
    rows = mart(source)
    with (directory / "fixtures.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([("fixture_id","match_date","home_team","away_team","home_goals","away_goals"), *source])
    with (directory / "team_fixtures.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (directory / "dashboard-data.js").write_text(
        "const FIXTURES = " + json.dumps(rows,separators=(",",":")) + ";\n", encoding="utf-8"
    )
    print(f"{len(source)} fixtures, {len(rows)} team-fixtures; "
          f"{sum(r['rest_days'] is not None and r['rest_days'] <= 3 for r in rows)} short turnarounds.")


if __name__ == "__main__":
    write_outputs()
