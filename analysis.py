"""
analysis.py — UPI Transaction Analytics
SQL queries run on SQLite (same syntax as PostgreSQL/BigQuery).
"""

import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import warnings, os
warnings.filterwarnings("ignore")

os.makedirs("outputs", exist_ok=True)

df  = pd.read_csv("upi_transactions.csv")
con = sqlite3.connect(":memory:")
df.to_sql("transactions", con, index=False)
print("✅ Loaded into SQL engine\n")

def run(label, sql):
    result = pd.read_sql_query(sql, con)
    print(f"{'─'*55}\n📊 {label}\n{'─'*55}")
    print(result.to_string(index=False))
    print()
    return result

# ── Q1: Overview ──────────────────────────────────────────────────
run("Overview", """
SELECT
    COUNT(*)                                                         AS total_transactions,
    COUNT(DISTINCT user_id)                                          AS unique_users,
    ROUND(SUM(CASE WHEN status='SUCCESS' THEN amount END), 0)        AS total_gmv_inr,
    ROUND(AVG(CASE WHEN status='SUCCESS' THEN amount END), 2)        AS avg_txn_value,
    ROUND(100.0 * SUM(CASE WHEN status='SUCCESS' THEN 1 END)
          / COUNT(*), 2)                                             AS success_rate_pct
FROM transactions
""")

# ── Q2: Pareto — top user concentration (NTILE window function) ───
pareto = run("Top user concentration (Pareto)", """
WITH user_volume AS (
    SELECT user_id, SUM(amount) AS user_total
    FROM transactions WHERE status = 'SUCCESS'
    GROUP BY user_id
),
with_decile AS (
    SELECT user_id, user_total,
           NTILE(10) OVER (ORDER BY user_total DESC) AS decile
    FROM user_volume
)
SELECT
    decile,
    COUNT(*)                      AS users_in_bucket,
    ROUND(SUM(user_total), 0)    AS bucket_volume,
    ROUND(100.0 * SUM(user_total) /
        (SELECT SUM(user_total) FROM user_volume), 1) AS pct_of_total_volume
FROM with_decile
GROUP BY decile
ORDER BY decile
""")

# ── Q3: Hourly pattern ────────────────────────────────────────────
hourly = run("Hourly transaction pattern", """
SELECT
    hour,
    COUNT(*)              AS txn_count,
    ROUND(AVG(amount), 0) AS avg_amount
FROM transactions
WHERE status = 'SUCCESS'
GROUP BY hour
ORDER BY hour
""")

# ── Q4: City-wise GMV ─────────────────────────────────────────────
city = run("City-wise GMV", """
SELECT
    city,
    COUNT(*)                                                             AS transactions,
    ROUND(SUM(amount), 0)                                               AS total_gmv,
    ROUND(AVG(amount), 0)                                               AS avg_txn_value,
    ROUND(100.0 * SUM(CASE WHEN status='SUCCESS' THEN 1 END)
          / COUNT(*), 1)                                                AS success_rate
FROM transactions
GROUP BY city
ORDER BY total_gmv DESC
""")

# ── Q5: Category breakdown ────────────────────────────────────────
cat_df = run("Category breakdown", """
SELECT
    category,
    COUNT(*)              AS txn_count,
    ROUND(SUM(amount), 0) AS gmv,
    ROUND(AVG(amount), 0) AS avg_txn
FROM transactions
WHERE status = 'SUCCESS'
GROUP BY category
ORDER BY gmv DESC
""")

# ── Q6: Monthly GMV trend ─────────────────────────────────────────
monthly = run("Monthly GMV trend", """
SELECT
    month,
    COUNT(*)               AS transactions,
    ROUND(SUM(amount), 0)  AS monthly_gmv
FROM transactions
WHERE status = 'SUCCESS'
GROUP BY month
ORDER BY month
""")

# ── Q7: High-value users (LAG to track growth) ───────────────────
run("Top 10 power users", """
WITH user_stats AS (
    SELECT
        user_id,
        COUNT(*)              AS txn_count,
        ROUND(SUM(amount), 0) AS total_spent,
        ROUND(AVG(amount), 0) AS avg_txn
    FROM transactions
    WHERE status = 'SUCCESS'
    GROUP BY user_id
)
SELECT *,
       ROUND(100.0 * total_spent / (SELECT SUM(amount) FROM transactions WHERE status='SUCCESS'), 2) AS pct_of_gmv
FROM user_stats
ORDER BY total_spent DESC
LIMIT 10
""")

# ─────────────────────────────────────────────────────────────────
# VISUALISATIONS
# ─────────────────────────────────────────────────────────────────
sns.set_theme(style="whitegrid")
BLUE = "#1A56DB"

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("UPI Transaction Analytics — FY 2024", fontsize=16, fontweight="bold")

# 1 — Hourly
ax = axes[0, 0]
ax.bar(hourly["hour"], hourly["txn_count"], color=BLUE, alpha=0.8)
ax.axvspan(18.5, 21.5, alpha=0.15, color="red", label="Peak 7–10 PM")
ax.set_title("Transactions by Hour of Day", fontweight="bold")
ax.set_xlabel("Hour"); ax.set_ylabel("Transaction Count")
ax.legend(fontsize=8)

# 2 — City GMV
ax = axes[0, 1]
city_s = city.sort_values("total_gmv")
ax.barh(city_s["city"], city_s["total_gmv"] / 1e6, color=BLUE, alpha=0.8)
ax.set_title("City-wise GMV (₹ Millions)", fontweight="bold")
ax.set_xlabel("GMV (₹ Millions)")

# 3 — Category pie
ax = axes[1, 0]
colors = sns.color_palette("Blues_d", len(cat_df))
ax.pie(cat_df["gmv"], labels=cat_df["category"], autopct="%1.1f%%",
       colors=colors, startangle=90, textprops={"fontsize": 8})
ax.set_title("GMV by Category", fontweight="bold")

# 4 — Monthly trend
ax = axes[1, 1]
ax.plot(monthly["month"], monthly["monthly_gmv"] / 1e6,
        marker="o", color=BLUE, linewidth=2.5)
ax.fill_between(monthly["month"], monthly["monthly_gmv"] / 1e6, alpha=0.15, color=BLUE)
ax.set_title("Monthly GMV Trend (₹ Millions)", fontweight="bold")
ax.set_xlabel("Month"); ax.set_ylabel("GMV (₹ Millions)")
ax.set_xticks(range(1, 13))
ax.set_xticklabels(["Jan","Feb","Mar","Apr","May","Jun",
                    "Jul","Aug","Sep","Oct","Nov","Dec"], fontsize=8)

plt.tight_layout()
plt.savefig("outputs/upi_analytics_dashboard.png", dpi=150, bbox_inches="tight")
print("✅ Dashboard saved → outputs/upi_analytics_dashboard.png")