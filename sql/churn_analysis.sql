-- SQLite. Run with: python src/run_sql.py
-- A subscriber is active from signup_month up to, but not including, churn_month.

-- name: 1. Monthly subscribers, churn and revenue
WITH months AS (SELECT DISTINCT month FROM prices),
active AS (
  SELECT m.month, COUNT(*) AS subscribers, SUM(p.price) AS revenue
  FROM months m
  JOIN subscribers s ON s.signup_month <= m.month AND (s.churn_month IS NULL OR m.month < s.churn_month)
  JOIN prices p ON p.month = m.month
   AND p.plan = CASE WHEN m.month >= s.plan_change_month THEN s.current_plan ELSE s.signup_plan END
  GROUP BY m.month
),
lost AS (SELECT churn_month AS month, COUNT(*) AS churned FROM subscribers WHERE churn_month IS NOT NULL GROUP BY 1),
joined AS (SELECT signup_month AS month, COUNT(*) AS joined FROM subscribers GROUP BY 1)
SELECT a.month, LAG(a.subscribers) OVER w AS opening, j.joined, COALESCE(l.churned, 0) AS churned, a.subscribers,
       ROUND(100.0 * COALESCE(l.churned, 0) / LAG(a.subscribers) OVER w, 2) AS churn_pct, a.revenue
FROM active a LEFT JOIN lost l USING (month) LEFT JOIN joined j USING (month)
WINDOW w AS (ORDER BY a.month)
ORDER BY a.month;

-- name: 2. Monthly churn by group, last 12 months
WITH months AS (SELECT DISTINCT month FROM prices WHERE month >= '2025-12'),
at_risk AS (  -- one row per subscriber per month they started as an active subscriber
  SELECT s.*, m.month, s.churn_month IS NOT NULL AND s.churn_month = m.month AS left_now
  FROM months m
  JOIN subscribers s ON s.signup_month < m.month AND (s.churn_month IS NULL OR m.month <= s.churn_month)
),
grouped AS (
  SELECT 'Watch time' AS factor, CASE WHEN weekly_hours < 3 THEN 'Under 3 h' WHEN weekly_hours < 8 THEN '3 to 8 h' ELSE 'Over 8 h' END AS grp, left_now FROM at_risk
  UNION ALL SELECT 'Tickets', CASE WHEN tickets >= 2 THEN '2 or more' ELSE CAST(tickets AS TEXT) END, left_now FROM at_risk
  UNION ALL SELECT 'Billing', billing, left_now FROM at_risk
  UNION ALL SELECT 'Channel', channel, left_now FROM at_risk
  UNION ALL SELECT 'Signup plan', signup_plan, left_now FROM at_risk
  UNION ALL SELECT 'Region', region, left_now FROM at_risk
  UNION ALL SELECT 'All', 'All', left_now FROM at_risk
)
SELECT factor, grp, COUNT(*) AS subscriber_months, SUM(left_now) AS churned, ROUND(100.0 * AVG(left_now), 2) AS churn_pct
FROM grouped GROUP BY factor, grp ORDER BY factor, churn_pct DESC;

-- name: 3. Retention by signup month, percent still active
WITH ages AS (
  SELECT signup_month,
         (substr(COALESCE(churn_month, '2026-12'), 1, 4) - substr(signup_month, 1, 4)) * 12
         + substr(COALESCE(churn_month, '2026-12'), 6, 2) - substr(signup_month, 6, 2) AS months_active,
         (2026 - substr(signup_month, 1, 4)) * 12 + 11 - substr(signup_month, 6, 2) AS months_seen
  FROM subscribers
)
SELECT signup_month, COUNT(*) AS joined,
       ROUND(100.0 * AVG(months_active > 1)) AS month_1,
       CASE WHEN MIN(months_seen) >= 3 THEN ROUND(100.0 * AVG(months_active > 3)) END AS month_3,
       CASE WHEN MIN(months_seen) >= 6 THEN ROUND(100.0 * AVG(months_active > 6)) END AS month_6,
       CASE WHEN MIN(months_seen) >= 11 THEN ROUND(100.0 * AVG(months_active > 11)) END AS month_11
FROM ages WHERE months_seen >= 1 GROUP BY signup_month ORDER BY signup_month;

-- name: 4. Churn reasons, price-rise months against the rest
SELECT churn_reason, SUM(churn_month IN ('2026-04', '2026-05')) AS price_rise_months,
       ROUND(100.0 * SUM(churn_month IN ('2026-04', '2026-05')) / SUM(SUM(churn_month IN ('2026-04', '2026-05'))) OVER ()) AS pct_price_rise,
       ROUND(100.0 * SUM(churn_month NOT IN ('2026-04', '2026-05')) / SUM(SUM(churn_month NOT IN ('2026-04', '2026-05'))) OVER ()) AS pct_other_months
FROM subscribers WHERE churn_month IS NOT NULL GROUP BY churn_reason ORDER BY price_rise_months DESC;
