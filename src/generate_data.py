"""Generate the synthetic subscriber data. The fixed seed makes every run identical."""
import csv
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
MONTHS = [f"{2024 + (11 + i) // 12}-{(11 + i) % 12 + 1:02d}" for i in range(24)]  # Dec 2024 to Nov 2026
RISE = 16  # April 2026: every plan gets more expensive

PLANS = ["Mobile", "Basic", "Standard", "Premium"]
PRICE_BEFORE = [149, 299, 499, 799]
PRICE_AFTER = [169, 329, 549, 849]
REGIONS = ["North", "South", "East", "West"]
CHANNELS = ["Organic", "Paid social", "Referral", "Partner bundle"]
BILLING = ["Monthly", "Annual"]
REASONS = ["Too expensive", "Not enough content", "App problems", "Stopped watching", "Payment failed"]
SEASON = [0, .18, .05, 0, -.04, -.08, 0, .02, 0, .05, .22, .14]  # January to December

# Multipliers on a 4% base monthly churn rate
BASE_CHURN = .040
PLAN_X = [1.3, 1.08, .85, .72]
CHANNEL_X = [.82, 1.42, .6, 1.12]
REGION_X = [1, .9, 1.18, 1]
BILLING_X = [1, .35]
TICKET_X = [.88, 1, 1.6, 2.1]

rng = random.Random(5521)


def pick(weights):
    return rng.choices(range(len(weights)), weights)[0]


def churn_chance(t, age, plan, channel, region, billing, hours, tickets):
    tenure = 1.55 if age <= 3 else 1 if age <= 12 else .7
    usage = 1.85 if hours < 3 else 1 if hours < 8 else .55
    price_shock = 1.65 if t in (RISE, RISE + 1) else 1
    return (BASE_CHURN * PLAN_X[plan] * CHANNEL_X[channel] * REGION_X[region] * BILLING_X[billing]
            * tenure * usage * TICKET_X[tickets] * price_shock)


def subscriber(start):
    signup_plan = plan = pick([30, 34, 24, 12])
    region, channel, billing = pick([29, 30, 17, 24]), pick([32, 34, 16, 18]), pick([76, 24])
    hours, tickets = round(min(30, rng.gammavariate(2.1, 3.1)), 1), pick([55, 27, 12, 6])
    churn = change = reason = None
    for t in range(start + 1, 24):
        if rng.random() < churn_chance(t, t - start, plan, channel, region, billing, hours, tickets):
            churn = t
            shock = 3 if t in (RISE, RISE + 1) else 1
            reason = pick([18 * shock, 16, 8 + 16 * tickets, 34 if hours < 3 else 9, 13])
            break
        if change is None:  # at most one plan change each
            x = rng.random()
            if x < .009 and plan < 3:
                change, plan = t, plan + 1
            elif x > .9955 and plan > 0:
                change, plan = t, plan - 1
    month = lambda t: "" if t is None else MONTHS[t]
    return [month(start), month(churn), PLANS[signup_plan], REGIONS[region], CHANNELS[channel], BILLING[billing],
            hours, tickets, "" if reason is None else REASONS[reason], month(change), PLANS[plan]]


def main():
    rows = []
    for s in range(24):
        dip = .86 if s in (RISE, RISE + 1) else 1
        signups = round((150 + 9.5 * s) * (1 + SEASON[(s + 11) % 12]) * dip * rng.uniform(.94, 1.06))
        rows += [subscriber(s) for _ in range(signups)]
    DATA.mkdir(exist_ok=True)
    with open(DATA / "subscribers.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow("subscriber_id signup_month churn_month signup_plan region channel billing weekly_hours "
                     "tickets churn_reason plan_change_month current_plan".split())
        out.writerows([f"S{10001 + i}", *r] for i, r in enumerate(rows))
    with open(DATA / "prices.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["month", "plan", "price"])
        out.writerows([m, p, (PRICE_AFTER if t >= RISE else PRICE_BEFORE)[i]]
                      for t, m in enumerate(MONTHS) for i, p in enumerate(PLANS))
    print(f"{len(rows)} subscribers written")


if __name__ == "__main__":
    main()
