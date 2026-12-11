import csv

import sqlite3

from Data_organitation import amount

conn = sqlite3.connect("bank.db")
cur = conn.cursor()



cur.execute("DROP TABLE IF EXISTS Transactions")
cur.execute("""
    CREATE TABLE Transactions(
        Transaction_id INTEGER PRIMARY KEY,
        customer_id TEXT,
        timestamp   TEXT,
        amount_cop  INTEGER,
        type        TEXT,
        city        TEXT,
        channel     TEXT,
        is_suspicious INTEGER            
        
        )
""")


with open("transactions.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    data = [(r["transaction_id"], r["customer_id"], r["timestamp"], r["amount_cop"],
    r["type"], r["city"], r["channel"], r["is_suspicious"]) for r in reader]

cur.executemany("INSERT INTO Transactions VALUES (?,?,?,?,?,?,?,?)", data) 
conn.commit()


QUERIES = [
    ("Q1. Who moved the most Money?",
    """SELECT customer_id, SUM(amount_cop) AS total_cop
       FROM transactions GROUP by customer_id
       ORDER by total_cop DESC LIMIT 5"""),

    ("Q2. How many transactions and what average amount per channel?",
     """SELECT channel, COUNT(*) AS n, ROUND(AVG(amount_cop)) AS avg_cop
        FROM transactions GROUP BY channel ORDER BY n DESC"""),

     ("Q3. Which transictions happened at night (00:00-05:59)?",
     """SELECT transaction_id, customer_id, timestamp, amount_cop, channel
        FROM transactions
        WHERE CAST(strftime('%H', timestamp) AS INTEGER) < 6
        ORDER BY amount_cop DESC"""),

      ("Q4. Possible structuring: 3+ deposits between 9M and 10M COP, same customer, same day",
     """SELECT customer_id, date(timestamp) AS day, COUNT(*) AS n, SUM(amount_cop) AS total_cop
        FROM transactions
        WHERE type = 'deposit' AND amount_cop BETWEEN 9000000 AND 9999999
        GROUP BY customer_id, date(timestamp)
        HAVING COUNT(*) >= 3"""),    

      ("Q5. How much money moved in each city?",
     """SELECT city, SUM(amount_cop) AS total_cop
        FROM transactions
        GROUP BY city
        ORDER BY total_cop DESC"""),   
]

for question, sql in QUERIES:
    print("\n" + question)
    cur.execute(sql)
    for row in cur.fetchall():
        print("  ", row)

conn.close()
