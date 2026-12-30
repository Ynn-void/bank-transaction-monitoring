# Bank Transaction Monitoring

> **All data in this project is synthetic (made up).** No real bank or customer data is used.

A small project that uses Python and SQL to find suspicious bank transactions, create alerts, and measure how good the detection rules are.

I am building this to learn data analysis for banking, fraud and anti-money laundering (AML). The project grows step by step.

## Why this project?

Banks process millions of digital payments every day (apps, PSE, QR, transfers). They need people who can turn that data into useful alerts. A good alert system must catch fraud, but it must not create too many false alarms.

## What it does

1. **Generates** 1,027 fake transactions in Colombian pesos (COP).
2. **Hides** three suspicious patterns inside the data.
3. **Loads** the data into a SQLite database.
4. **Answers questions** with SQL queries.
5. **Creates alerts** using three detection rules.
6. **Measures** how many suspicious transactions the rules caught and missed.
7. **Exports** a CSV report with all the alerts.

## The three suspicious patterns

| Pattern | What it means |
|---|---|
| Structuring | A customer makes several deposits just below a limit, to avoid controls. |
| Night activity | A large transfer between 00:00 and 05:59. |
| Burst | Four or more transactions from one customer within 10 minutes. |

## Project files

| File | What it does |
|---|---|
| `generate_data.py` | Creates `transactions.csv` with fake transactions. |
| `analysis.py` | Loads the CSV into `bank.db` and runs SQL queries. |
| `alerts.py` | Applies the rules, creates the `alerts` table, measures quality and exports `alerts_report.csv`. |

## How to run it

You need Python 3. SQLite is already included in Python.

Run the files in this order:

```
python generate_data.py
python analysis.py
python alerts.py
```

## Example result

```
ALERTS PER RULE
   structuring    12
   burst           6
   night_activity  3

RULE QUALITY
   Suspicious transactions that exist : 27
   Caught by the rules                : 21
   Missed                             : 6
   False alarms (normal but flagged)  : 0
```

The rules caught 21 of 27 suspicious transactions. The 6 missed ones belong to the burst pattern: the rule only creates an alert from the 4th transaction, so the first 3 of each burst are not flagged. This is called late detection.

**Note:** I know the real answers only because I hid the fraud myself. A real bank does not have this label, so this step is only for learning.

## What I practice in this project

- SQL: `SELECT`, `WHERE`, `GROUP BY`, `HAVING`, `JOIN`, CTEs (`WITH`) and window functions (`LAG`).
- Python: working with files, SQLite and CSV.
- Fraud ideas: thresholds, false positives, false negatives and rule quality.

## Roadmap

- [x] Generate synthetic transactions
- [x] SQL analysis (4 queries)
- [x] Alerts table with 3 rules
- [ ] New rule: impossible travel (two cities in less than 30 minutes)
- [ ] Analysis and charts with pandas
- [ ] Use a sample of the PaySim public dataset
- [ ] Simple machine learning model compared with the rules
- [ ] Dashboard with Streamlit

## Tools

Python 3, SQLite, SQL. Pandas, matplotlib and Streamlit will be added later.

## Author

**Ynn-void**. I am learning data and cybersecurity for banking, and I share my progress in public.
