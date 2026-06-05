# 📊 UPI Transaction Analytics

**Tools:** Python · SQL (SQLite/PostgreSQL syntax) · Pandas · Matplotlib · Seaborn

## Overview
End-to-end analytics project on 50,000 simulated UPI transactions across 8 Indian cities and 5000 users (FY 2024). Mirrors real-world fintech data analysis work.

## Key Findings
| Insight | Finding |
|---|---|
| Total GMV | ₹4.23 Crore |
| Success Rate | 94% |
| Peak Hours | 7 PM – 10 PM (highest transaction volume) |
| Top city | Chennai by GMV |
| Top category by GMV | Shopping (₹1.56 Cr) |
| Top category by avg txn | Education (₹3,491 avg) |
| User concentration | Top 20% users → 38% of GMV |

## SQL Techniques Used
- `CTEs` (WITH clause) for multi-step analysis
- `Window Functions` — NTILE(), LAG(), OVER()
- `CASE WHEN` for conditional aggregation
- `GROUP BY` with multi-metric rollups
- Subqueries for percentage calculations

## Files
```
upi-analytics/
├── generate_data.py      # Dataset generation (50K rows)
├── analysis.py           # All SQL queries + visualisations
├── upi_transactions.csv  # Generated dataset
└── outputs/
    └── upi_analytics_dashboard.png
```

## How to Run
```bash
pip install pandas matplotlib seaborn
python generate_data.py
python analysis.py
```