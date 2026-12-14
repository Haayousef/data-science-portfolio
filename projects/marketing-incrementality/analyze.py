"""Compute a user-level randomized marketing holdout estimate."""
import csv
import json
import math
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).parent


def generate():
    rng = random.Random(118)
    arms = ["ads"] * 6000 + ["holdout"] * 6000
    rng.shuffle(arms)
    for uid, arm in enumerate(arms, 1):
        purchase = rng.random() < (0.085 if arm == "ads" else 0.070)
        sales = rng.randrange(35, 126) * 100 if purchase else 0
        credited = arm == "ads" and purchase and rng.random() < 0.82
        yield dict(user_id=uid, arm=arm, sales_pence=sales,
                   attributed_pence=sales if credited else 0,
                   spend_pence=200 if arm == "ads" else 0)


def analyze(rows, margin=0.40):
    """Estimate intention-to-treat revenue difference and a normal 95% interval."""
    if not 0 <= margin <= 1:
        raise ValueError("gross margin must be between zero and one")
    groups = {"ads": [], "holdout": []}
    seen = set()
    cost = attributed = 0
    for row in rows:
        uid, arm = row["user_id"], row["arm"]
        if uid in seen or arm not in groups:
            raise ValueError("assignment must be unique and arm recognized")
        seen.add(uid)
        sales, credit, spend = (int(row[k]) for k in ("sales_pence", "attributed_pence", "spend_pence"))
        if not 0 <= credit <= sales or spend < 0 or (arm == "holdout" and (credit or spend)):
            raise ValueError("invalid outcome or holdout contamination")
        groups[arm].append(sales / 100)
        cost += spend / 100
        attributed += credit / 100
    ads, control = groups.values()
    if min(len(ads), len(control)) < 2 or cost <= 0:
        raise ValueError("both arms need at least two users and positive campaign spend")
    delta = statistics.mean(ads) - statistics.mean(control)
    se = math.sqrt(statistics.variance(ads) / len(ads) + statistics.variance(control) / len(control))
    lift = delta * len(ads)
    interval = [(delta + z * se) * len(ads) for z in (-1.96, 1.96)]
    result = dict(ads_users=len(ads), holdout_users=len(control), spend_gbp=cost,
                  ads_revenue_per_user=statistics.mean(ads), holdout_revenue_per_user=statistics.mean(control),
                  attributed_roas=attributed / cost, incremental_revenue_gbp=lift,
                  incremental_roas=lift / cost, incremental_roas_ci95=[v / cost for v in interval],
                  break_even_roas=1 / margin if margin else None,
                  incremental_contribution_gbp=margin * lift - cost)
    return result


if __name__ == "__main__":
    fixture = ROOT / "users.csv"
    with fixture.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["user_id","arm","sales_pence","attributed_pence","spend_pence"])
        writer.writeheader()
        writer.writerows(generate())
    with fixture.open(newline="") as file:
        result = analyze(csv.DictReader(file))
    report = json.dumps(result, indent=2) + "\n"
    (ROOT / "results.json").write_text(report)
    print(report, end="")
