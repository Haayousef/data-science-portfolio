# Utility Billing Reconciliation

**Business question:** Which electricity charges should a billing analyst review before releasing this month's occupier recharge file?

This portfolio simulation uses entirely fictional data. It is not work for a utility company or evidence of recovered revenue.

## Reproduce the analysis

From this directory (Python 3.9+; standard library only):

```bash
python reconcile.py
python -m unittest -v test_reconcile
```

Start with the [case-study page](index.html) or [analyst exceptions CSV](data/reconciliation.csv). Input files are [meter data](data/meters.csv) and [invoices](data/invoices.csv).

## Business rules

- One expected charge per **account × month**. Expected pence = metered kWh × tariff in pence/kWh + standing charge in pence for the period.
- Aggregate bills at account × month before joining. Keep meter-only and invoice-only records so missing data don't disappear.
- **Priority 1:** Check multiple invoices and missing meter or invoice records before comparing charges. More than one invoice may be legitimate, so confirm with the ledger rather than assuming a duplicate.
- **Priority 2:** Compare one invoice against one meter-derived charge. Flag differences strictly larger than £1 in either direction. This is an illustrative policy, not a statutory threshold.
- Blank variance means **not comparable**, not £0. Tax, credits, estimated readings, tariff changes and mixed billing periods are out of scope.

## Why UNIT-D stays out of the variance total

The meter calculation gives **£300.50**. Two invoice records total **£601.00**. Treating that as a confirmed overcharge would add £300.50 to the variance before anyone checked whether the second invoice was a correction or a duplicate. The report keeps the account in the queue but leaves its variance blank. I’d reconcile the two records with the ledger before comparing amounts.

There’s also a deliberate boundary case: UNIT-G is exactly **£1.00** above expected and passes, because the rule says *more than* £1. The [tests](test_reconcile.py) check both cases.

## What the analyst should do

Five of eight account-months need review: three source-data exceptions and two amount exceptions. Before releasing charges, resolve UNIT-D's double invoice and recover the missing source records for UNIT-E and UNIT-H. Separately, the two comparable exceptions differ by **£231 gross** (£181 above expected plus £50 below); showing only the £131 net difference would conceal the smaller issue. These differences are triage indicators, not confirmed savings.

## Example exceptions

| Account | Observation | First check |
| --- | --- | --- |
| UNIT-D | Two invoices; amount comparison withheld | Confirm whether one is a correction or the same charge was posted twice. |
| UNIT-E | Meter record but no invoice | Check whether the invoice is missing from the export or was never raised. |
| UNIT-H | Invoice but no meter record | Retrieve or verify the missing reading before comparing amounts. |
| UNIT-B | £181 above expected | Compare the invoice tariff and billed consumption with the meter rollup. |
| UNIT-C | £50 below expected | Check for an incorrect tariff or a missing charge component. |

The [reconciliation code](reconcile.py) keeps ambiguous source records out of amount comparisons. [Tests](test_reconcile.py) cover the matching logic and the strict greater-than-£1 tolerance.
