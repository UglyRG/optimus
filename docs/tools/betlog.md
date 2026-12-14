# Betlog

Betlog tracks placed bets and betting performance.

## Data

Each saved row represents one selection. Combo bets can repeat the same `bet_id`, stake, return, and metadata across multiple rows so individual selections remain analyzable.

Money metrics count stake and return once per unique bet ID, so combo rows do not double-count totals.

For the selected date range, Avg odds averages all selection odds, including each leg of a combo. Open bets counts each open bet ID once.

Data is persisted in Postgres under the `betlog_bets` app data key.

## Import

CSV import expects:

- `date`
- `time`
- `bet_id`
- `bet_type`
- `stake`
- `free_bet`
- `status`
- `return_amount`
- `selection`
- `odds`
- `market`
- `match`
- `score`
- `outcome_type`
- `legs`

A combo can be submitted as one row with pipe-separated values in `odds`, `selection`, `market`, `match`, and `score`, in leg order. The score column may also be empty. Supply the shared bet ID and set `legs` to the number of prices. Betlog saves one selection per leg and reports the number of saved selections.

## Export

In **Bet history**, choose CSV or JSON and click **Export all**. The download includes every saved selection across all dates and pages, regardless of grouping. CSV uses the import template columns. JSON contains a `bets` array with all saved fields, including row IDs and creation timestamps. Unsaved edits are excluded.

## Analysis

The UI shows month-to-date, year-to-date, and custom-range statistics. AI performance insights use `ANTHROPIC_API_KEY` and the configured Anthropic chat model, with a summary computed locally. Optimus sends overall and single-leg versus multi-leg metrics across the full history, plus monthly metrics for the latest 12 active months. Raw selections and identifiers stay local. Totals count each bet ID once. Settled profit excludes open bets.

Saved insight runs are persisted and included in backup/restore.
