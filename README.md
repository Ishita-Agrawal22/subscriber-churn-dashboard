# Subscriber growth and churn tracker

**[Open the live dashboard](https://ishita-agrawal22.github.io/subscriber-churn-dashboard/dashboard.html)**

An interactive dashboard that shows who joins a subscription service, who leaves, and what that does to monthly revenue. Built with Python, SQL (SQLite) and plain HTML and JavaScript.

**The data is synthetic.** `src/generate_data.py` creates 6,463 subscribers of a made-up streaming service over 24 months. This is a personal portfolio project, not client or employer work. The findings below show the analysis method. They say nothing about a real business.

![Overview tab](images/overview.png)

## Open it

[Open the live dashboard](https://ishita-agrawal22.github.io/subscriber-churn-dashboard/dashboard.html). It is one file, [`dashboard.html`](dashboard.html), and also works offline. Press **Play** to move through the months and watch every number update.

| Tab | What it answers |
|---|---|
| Overview | How are revenue, subscribers and churn moving, and what caused the change? |
| Retention | How many people from each signup month are still active? |
| Churn drivers | Which groups leave fastest, and what reason do they give? |
| Subscribers | Which active subscribers are most at risk? |
| Simulator | What happens to revenue if churn, signups or prices change? |
| Checks | Do the totals agree, and does the risk score work? |

## Findings

December 2025 to November 2026.

1. **Monthly churn averaged 4.2%**: 1,506 people left over 35,787 subscriber-months. Revenue reached ₹1.83 million a month in November 2026.
2. **Low usage is the clearest warning sign.** People watching under 3 hours a week left at 7.8% a month, against 2.4% for those watching over 8 hours.
3. **Churn peaked at 6.8% in May 2026**, the month after a price rise. "Too expensive" was the reason for 44% of departures in April and May 2026, and 23% in all other months.
4. **Paid social brings the least loyal subscribers.** They left at 5.6% a month, against 2.9% for referrals.
5. **The risk score separates people well.** Scored on data up to August 2026, 21.0% of the high-risk group left in the next three months, against 4.9% of the low-risk group.

![Retention tab](images/retention.png)
![Churn drivers tab](images/churn_drivers.png)

## How it works

| File | What it does |
|---|---|
| `src/generate_data.py` | Creates `data/subscribers.csv` and `data/prices.csv` from a fixed seed |
| `sql/churn_analysis.sql` | Monthly flow, churn by group, retention and churn reasons, using CTEs and window functions |
| `src/run_sql.py` | Runs the queries in an in-memory database and prints the results |
| `src/template.html`, `src/style.css` | Dashboard layout, calculations and charts, with no chart library |
| `src/build_dashboard.py` | Combines the data, styles and template into `dashboard.html` |

It needs Python 3 with SQLite 3.28 or newer, and no other packages:

```bash
python src/generate_data.py
python src/build_dashboard.py
python src/run_sql.py
```

## Definitions

- **Monthly churn:** subscribers who left ÷ subscribers active at the start of each month, added up over the window.
- **Monthly revenue:** the monthly price of every active plan. Annual plans count at their monthly price.
- **Risk score:** churn of the subscriber's watch time, ticket, billing and signup plan groups, each relative to average, multiplied together. High is 1.8 times average or more. Low is under 0.9.

## Limits

- The patterns were built into the generator, so finding them tests the analysis, not the market.
- Watch hours and tickets are one fixed value per subscriber. Real usage changes over time.
- The simulator assumes churn and signups stay at their recent average. Its link between price and churn is a slider the user sets, not an estimate.
