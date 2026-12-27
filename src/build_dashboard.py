"""Put the CSV data and styles into the template, giving one offline HTML file."""
import csv
import json
from pathlib import Path

from generate_data import BILLING, CHANNELS, DATA, MONTHS, PLANS, PRICE_AFTER, PRICE_BEFORE, REASONS, REGIONS, RISE

SRC = Path(__file__).resolve().parent


def code(values, v):
    return values.index(v) if v else -1


with open(DATA / "subscribers.csv") as f:
    rows = [[code(MONTHS, r["signup_month"]), code(MONTHS, r["churn_month"]), code(PLANS, r["signup_plan"]),
             code(REGIONS, r["region"]), code(CHANNELS, r["channel"]), code(BILLING, r["billing"]),
             float(r["weekly_hours"]), int(r["tickets"]), code(REASONS, r["churn_reason"]),
             code(MONTHS, r["plan_change_month"]), code(PLANS, r["current_plan"])] for r in csv.DictReader(f)]
data = json.dumps({"price": [PRICE_BEFORE, PRICE_AFTER], "rise": RISE, "rows": rows}, separators=(",", ":"))
html = (SRC / "template.html").read_text().replace("/*CSS*/", (SRC / "style.css").read_text()).replace("/*DATA*/", data)
(SRC.parent / "dashboard.html").write_text(html)
print(f"dashboard.html written, {len(rows)} subscribers")
