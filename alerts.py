"""Build an alerts table with 3 detection rules, then measure how good the rules are."""
import csv
import sqlite3

conn = sqlite3.connect("bank.db")
cur = conn.cursor()

# 1) Create an empty alerts table (start clean every run)
cur.execute("DROP TABLE IF EXISTS alerts")
cur.execute("""
    CREATE TABLE alerts (
        alert_id       INTEGER PRIMARY KEY AUTOINCREMENT,
        rule           TEXT,
        customer_id    TEXT,
        transaction_id INTEGER,
        timestamp      TEXT,
        amount_cop     INTEGER,
        reason         TEXT
    )
""")

# 2) Detection rules. Each rule inserts the transactions it finds into alerts.
RULES = {
    "structuring": """
        WITH risky_days AS (
            SELECT customer_id, date(timestamp) AS day
            FROM transactions
            WHERE type = 'deposit' AND amount_cop BETWEEN 9000000 AND 9999999
            GROUP BY customer_id, date(timestamp)
            HAVING COUNT(*) >= 3
        )
        INSERT INTO alerts (rule, customer_id, transaction_id, timestamp, amount_cop, reason)
        SELECT 'structuring', t.customer_id, t.transaction_id, t.timestamp, t.amount_cop,
               '3+ deposits just below the threshold in one day'
        FROM transactions t
        JOIN risky_days r
          ON r.customer_id = t.customer_id AND r.day = date(t.timestamp)
        WHERE t.type = 'deposit' AND t.amount_cop BETWEEN 9000000 AND 9999999
    """,

    "night_activity": """
        INSERT INTO alerts (rule, customer_id, transaction_id, timestamp, amount_cop, reason)
        SELECT 'night_activity', customer_id, transaction_id, timestamp, amount_cop,
               'Large transaction between 00:00 and 05:59'
        FROM transactions
        WHERE CAST(strftime('%H', timestamp) AS INTEGER) < 6
          AND amount_cop >= 1000000
    """,

    "burst": """
        WITH ordered AS (
            SELECT *,
                   LAG(timestamp, 3) OVER (
                       PARTITION BY customer_id ORDER BY timestamp
                   ) AS ts_3_back
            FROM transactions
        )
        INSERT INTO alerts (rule, customer_id, transaction_id, timestamp, amount_cop, reason)
        SELECT 'burst', customer_id, transaction_id, timestamp, amount_cop,
               '4 transactions within 10 minutes'
        FROM ordered
        WHERE ts_3_back IS NOT NULL
          AND (julianday(timestamp) - julianday(ts_3_back)) * 24 * 60 <= 10
    """,
}

for name, sql in RULES.items():
    cur.execute(sql)
conn.commit()

# 3) Summary: how many alerts per rule?
print("ALERTS PER RULE")
cur.execute("SELECT rule, COUNT(*) FROM alerts GROUP BY rule ORDER BY COUNT(*) DESC")
for row in cur.fetchall():
    print("  ", row)

# 4) Grade the rules. We only know the answers because WE hid the fraud.
#    A real bank has no is_suspicious column, so this step is a luxury of the exercise.
cur.execute("SELECT COUNT(*) FROM transactions WHERE is_suspicious = 1")
total_fraud = cur.fetchone()[0]

cur.execute("""
    SELECT COUNT(DISTINCT a.transaction_id)
    FROM alerts a JOIN transactions t ON t.transaction_id = a.transaction_id
    WHERE t.is_suspicious = 1
""")
caught = cur.fetchone()[0]

cur.execute("""
    SELECT COUNT(DISTINCT a.transaction_id)
    FROM alerts a JOIN transactions t ON t.transaction_id = a.transaction_id
    WHERE t.is_suspicious = 0
""")
false_alarms = cur.fetchone()[0]

print("\nRULE QUALITY")
print(f"   Suspicious transactions that exist : {total_fraud}")
print(f"   Caught by the rules                : {caught}")
print(f"   Missed                             : {total_fraud - caught}")
print(f"   False alarms (normal but flagged)  : {false_alarms}")

# 5) Export the alerts to a CSV, the file an analyst would send to the risk team
cur.execute("""
    SELECT alert_id, rule, customer_id, transaction_id, timestamp, amount_cop, reason
    FROM alerts ORDER BY timestamp
""")
rows = cur.fetchall()
with open("alerts_report.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["alert_id", "rule", "customer_id", "transaction_id",
                     "timestamp", "amount_cop", "reason"])
    writer.writerows(rows)
print(f"\nSaved {len(rows)} alerts to alerts_report.csv")

conn.close()
