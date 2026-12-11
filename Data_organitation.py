import csv

import random

from datetime import datetime, timedelta
from token import STAR
from tracemalloc import start

random.seed(42)  

CUSTOMERS = [f"C{i:03d}" for i in range (1,51)]
CITIES = ["Cali", "Palmira", "Bogota", "Medellin", "Barranquilla"]
CHANNELS = ["app", "pse", "atm", "branch", "qr"]
TYPES = ["transfer", "payment","withdrawal", "deposit"]
START = datetime(2026,1,1)


rows = []


def add(customer, when, amount, tx_type, city, channel, label):
    rows.append({
        "customer_id": customer,
        "timestamp": when.strftime("%Y-%m-%d %H:%M:%S"),
        "amount_cop": int(amount),
        "type": tx_type,
        "city": city,
        "channel": channel,
        "is_suspicious": label,
    })


#1) Normal behavior: 1000 every day transactions 

for _ in range(1000):
    day = START + timedelta(days = random.randint(0, 89))
    when = day + timedelta(hours = random.randint(7, 21), minutes = random.randint(0, 59))
    amount = round(random.lognormvariate(11, 0.8), -2)
    add(random.choice(CUSTOMERS), when, amount, random.choice(TYPES),
    random.choice(CITIES), random.choice(CHANNELS), 0)
    

#2) Pattern A - structuring: Many deposits just below a reporting threshold
for costumer in random.sample(CUSTOMERS, 3):
    day = START + timedelta(days=random.randint(0, 89))
    for k in range(4):
        add(costumer, day + timedelta(hours = 9 + k, minutes = random.randint(0, 59)),
        random.randint(9_300_000, 9_900_000), "deposit", "Cali", "branch", 1)

#3 Pattern B -  night activity: big transfers between 2 and 4 AM

for customer in random.sample(CUSTOMERS, 3):
    day = START + timedelta(days=random.randint(0, 89))
    add(customer, day + timedelta(hours=random.randint(2, 4), minutes=random.randint(0, 59)),
        random.randint(3_000_000, 8_000_000), "transfer", "Bogota", "app", 1)


#4) Pattern C - burst: 6 app transfers in 10 minutes from different cities

for customer in random.sample(CUSTOMERS, 2):
    day = START + timedelta(days = random.randint(0, 89), hours=random.randint(10, 18))
    for k in range(6):
        add(customer, day + timedelta(minutes = 2 * k), random.randint(400_000, 900_000),
            "transfer", random.choice(CITIES), "app", 1)

rows.sort(key=lambda r: r["timestamp"])            
for i, r in enumerate(rows, start=1):
    r["transaction_id"] = i


fields = ["transaction_id", "customer_id", "timestamp", "amount_cop",
          "type", "city", "channel", "is_suspicious"]
with open("transactions.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)


print(f"Done: {len(rows)} transactions saved to transactions")               


    
