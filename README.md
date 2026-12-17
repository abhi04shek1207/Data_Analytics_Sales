# Retail Returns Lab

How much billed revenue remains after full refunds and handling costs? Explore a simulated 2025 Indian retail ledger with five filters, a cost scenario and CSV export.

## Run locally

Use Python 3.12 from this directory.

    python -m pip install -r requirements.txt
    python build.py

Open dashboard.html in a browser. No server or credentials required. The build regenerates synthetic data and overwrites generated outputs. Use only the built-in generator. The template expects its fixed text vocabulary.

## Try it

Choose Footwear. Expect 265 returns across 1,518 orders. Reset and set the handling reduction to 20% to see INR 13,659.40 in modeled savings. Actual recorded figures stay unchanged.

## Analysis

- build.py generates raw.csv, standardizes region labels, quarantines invalid dates and refunds, drops exact duplicates, checks conflicting IDs and writes data/lab.db.
- sql/analysis.sql implements SQLite views for refund exposure, delivery outcomes and month-to-month changes. Three summary CSVs in data/ show expected outputs.
- template.html is the dashboard source. The build embeds clean records locally.
- sql/oracle.sql and bi/measures.dax are optional, untested ports. For Oracle, import orders.csv by column position with YYYY-MM-DD dates. In Power BI import as orders and format Return Rate as a percentage.
- Run node test.cjs (Node 18+) after building for logic and CSV tests. For optional end-to-end checks install Playwright with python -m pip install playwright and python -m playwright install chromium, then run python verify.py.

## Baseline and limits

6,060 input rows minus 48 duplicates and 12 rejected rows leave 6,000 orders. INR 14,930,100 billed less 1,570,000 refunded and 68,297 handling leaves 13,291,803. This excludes product costs and taxes. Return probabilities are simulated using category, delay and channel. Associations are illustrative.

The three supplied retail analytics reports by Rishank inspired the academic format. All records come from the seeded Python generator. The analysis and implementation were developed with AI assistance.
