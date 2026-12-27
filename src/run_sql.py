"""Load the CSVs into an in-memory SQLite database and print the result of every query."""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE subscribers (subscriber_id TEXT PRIMARY KEY, signup_month TEXT, churn_month TEXT, signup_plan TEXT,
  region TEXT, channel TEXT, billing TEXT, weekly_hours REAL, tickets INTEGER, churn_reason TEXT,
  plan_change_month TEXT, current_plan TEXT);
CREATE TABLE prices (month TEXT, plan TEXT, price INTEGER, PRIMARY KEY (month, plan));
""")
for table in ("subscribers", "prices"):
    with open(ROOT / "data" / f"{table}.csv") as f:
        rows = list(csv.reader(f))[1:]
    db.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(rows[0]))})",
                   [[v or None for v in r] for r in rows])

for query in (ROOT / "sql" / "churn_analysis.sql").read_text().split("-- name: ")[1:]:
    title, sql = query.split("\n", 1)
    cur = db.execute(sql)
    print(f"\n{title}\n" + " | ".join(c[0] for c in cur.description))
    for row in cur:
        print(" | ".join("" if v is None else str(v) for v in row))
