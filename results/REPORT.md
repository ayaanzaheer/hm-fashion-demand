# H&M Fashion Demand: Results

31,788,324 purchases from 2018-09-20 to 2020-09-22.

## 1. Which styles are rising?

Biggest gain in share of sales: **Cardigan** (+53.0%).
Biggest drop: **Shorts** (-38.0%).

![Rising styles](rising_styles.png)

## 2. Skinny vs baggy

Share of adult trouser sales, compared to the same weeks one year earlier:

| Period | Fit | Year earlier | Latest |
|---|---|---|---|
| Full year | Baggy / wide | 15.9% | 17.1% |
| Full year | Other / unclear | 32.2% | 35.0% |
| Full year | Skinny / slim | 51.9% | 47.9% |
| Last 12 weeks | Baggy / wide | 16.7% | 21.7% |
| Last 12 weeks | Other / unclear | 34.4% | 36.8% |
| Last 12 weeks | Skinny / slim | 48.9% | 41.5% |

Fit follows the seasons (skinny is higher in winter), so comparing two different months
would be misleading. Only the same weeks a year apart are compared here.

![Trouser fit](trouser_fit.png)

## 3. Can we forecast demand 1 to 4 weeks ahead?

**Basically a tie.** The model and the best simple method (same week last year) are within 5% of each other. It won in 4 of 6 test periods.

| method | WAPE |
|---|---|
| Model | 26.6% |
| Same week last year | 27.1% |
| Average of last 4 weeks | 35.1% |
| Repeat last week | 38.3% |

WAPE = total error / total units sold.

![Forecast error](forecast_error.png)

## 4. A/B test plan

**H&M did not run this test. This section plans one and checks the method on real customers.**

Idea: show rising styles first on the homepage. Metric: spend per customer over 4 weeks.

- Customers available: 386,841 (33.7% bought again in the window)
- Past spend and later spend have a correlation of 0.36, so CUPED cuts variance by 13.1%
- Smallest lift we could detect: 2.35% without CUPED, 2.19% with it

Customers needed per group (80% power, 5% significance):

| Lift | Without CUPED | With CUPED |
|---|---|---|
| 1% | 1,067,348 | 927,867 |
| 2% | 266,837 | 231,967 |
| 5% | 42,694 | 37,115 |

Checks, using 1,000 random splits each:

| Check | Expected | Got |
|---|---|---|
| False alarms with no real change | 5% | 4.1% |
| Detected a planted 2.19% lift, with CUPED | 80% | 79.1% |
| Detected the same lift, without CUPED | lower | 73.6% |
| 95% interval contained the true lift | 95% | 94.2% |

## Limits

- Two years of data cannot show a 20 year fashion cycle.
- COVID hit in 2020, so year over year changes mix fashion with lockdown.
- Fit comes from words in the product text, so some items are labeled wrong.
- Sales show what people bought, not what was out of stock.
- The planted lift raises spend of people who already buy. A real change could work differently.
