# Marketing Incrementality Lab

**Business question:** Would a commercial team increase spend based on 2.61× attributed return on ad spend (ROAS)?

**Recommendation:** Don’t scale this campaign at the current cost. The randomly assigned holdout suggests just **0.18× incremental ROAS** (approximate 95% interval **−0.22× to 0.58×**), well below the **2.50×** break-even hurdle at an assumed 40% gross margin. Estimated incremental contribution after media costs is **−£11,120**. The campaign may generate additional revenue, but the interval spans zero; this test does not establish positive lift.

![Attributed and incremental ROAS with the holdout confidence interval and break-even threshold](preview.svg)

## A four-customer check

A small [test case](test_analyze.py) makes the difference easier to see. The two people in the ads group spent £30 and £10; the two in the holdout spent £10 each. The attribution rule credits the £30 purchase. With £10 of ad spend, that gives **3× attributed ROAS**. The ads group brought in £20 more than the equally sized holdout group, so the incremental return is **2×**. At 40% margin, that £20 is worth £8 before media costs and **−£2** after paying for the ads.

That’s the check I’d show a budget owner first: attributed revenue can look profitable while the extra revenue fails to cover the campaign.

## Design

- 12,000 synthetic eligible users receive a random fixed 50:50 assignment. Analyze all assigned users, including nonbuyers and any users who did not see an ad.
- The attribution example credits a subset of observed treatment purchases. Attributed ROAS is credited revenue divided by spend, not an estimate of what would happen without advertising.
- Incremental revenue is the treatment minus holdout mean revenue per user, multiplied by treatment group size. Incremental ROAS divides that estimate by £12,000 of media spend.
- The approximate 95% interval uses the two independent sample variances and treats observed campaign spend as fixed. The margin is a planning assumption; the calculation excludes fixed costs and long-term effects.
- Before applying this to real spend, check assignment leakage, feed completeness, exposure spillovers and seasonality; pre-register conversion windows and power a repeat test for a commercially relevant effect.

## What I would check before the next test

The point estimate is far below break-even, but a decision to stop or redesign would still depend on confirming that the attribution window, revenue feed and holdout assignment are reliable. Track incremental contribution as the decision metric, and use attribution to diagnose which touchpoints received credit.

## Reproduce

```sh
python analyze.py
python -m unittest -v test_analyze
```

Python standard library only. Running the script regenerates the ignored 12,000-row `users.csv` and the tracked `results.json`. The tracked `users_sample.csv` shows the schema. Open `index.html` for the stakeholder view. No employer, client, or platform data was used.
