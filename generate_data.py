"""
generate_data.py
Creates a realistic UPI transaction dataset of 50,000 rows.
Think of this like the raw data Fam's data warehouse would have.
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

np.random.seed(42)
random.seed(42)

N = 50000

cities        = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"]
categories    = ["Food & Dining", "Shopping", "Recharge & Bills", "Transport", "Entertainment", "Education", "Healthcare", "Others"]
payment_apps  = ["FamApp", "GPay", "PhonePe", "Paytm", "BHIM"]
statuses      = ["SUCCESS", "FAILED", "PENDING"]

# Weight SUCCESS heavily — realistic UPI success rate ~95%
status_weights = [0.94, 0.04, 0.02]

# Generate 5000 unique users
user_ids = [f"USR{str(i).zfill(5)}" for i in range(1, 5001)]

# Base date range: Jan 2024 – Dec 2024
start_date = datetime(2024, 1, 1)
end_date   = datetime(2024, 12, 31)

# Hour weights — transactions peak in evening (realistic behaviour)
hour_weights = [0.3,0.2,0.1,0.1,0.1,0.2,0.5,1.0,1.5,1.8,2.0,2.2,
                2.5,2.3,2.1,2.0,2.2,2.5,3.0,3.5,3.8,3.2,2.0,1.0]
hour_weights = np.array(hour_weights) / sum(hour_weights)

rows = []
for _ in range(N):
    uid       = random.choice(user_ids)
    city      = random.choice(cities)
    cat       = random.choices(categories, weights=[25,20,18,12,8,7,5,5])[0]
    app       = random.choices(payment_apps, weights=[30,25,25,15,5])[0]
    status    = random.choices(statuses, weights=status_weights)[0]
    hour      = np.random.choice(24, p=hour_weights)
    day_offset= random.randint(0, 364)
    ts        = start_date + timedelta(days=day_offset, hours=int(hour), minutes=random.randint(0,59))

    # Amount varies by category
    amount_ranges = {
        "Food & Dining": (50, 800), "Shopping": (100, 5000),
        "Recharge & Bills": (99, 2000), "Transport": (20, 500),
        "Entertainment": (100, 1500), "Education": (500, 10000),
        "Healthcare": (200, 3000), "Others": (10, 1000)
    }
    lo, hi = amount_ranges[cat]
    amount = round(np.random.exponential(scale=(hi-lo)/3) + lo, 2)
    amount = min(amount, hi)

    rows.append([uid, city, cat, app, status, ts, hour, amount])

df = pd.DataFrame(rows, columns=[
    "user_id","city","category","payment_app","status","timestamp","hour","amount"
])
df["date"]       = df["timestamp"].dt.date
df["month"]      = df["timestamp"].dt.month
df["day_of_week"]= df["timestamp"].dt.day_name()
df["week"]       = df["timestamp"].dt.isocalendar().week

df.to_csv("upi_transactions.csv", index=False)
print(f"Dataset created: {len(df)} rows, {df['user_id'].nunique()} unique users")
print(df.head(3))