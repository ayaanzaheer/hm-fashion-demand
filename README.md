# H&M Fashion Demand

**Did baggy really replace skinny? I analyzed 31.8 million H&M purchases to find out which styles were rising, whether demand can be forecast, and how a store could test acting on it.**

| Question | Answer |
|---|---|
| Did baggy gain on skinny? | Yes. Skinny fell from 48.9% to 41.5% of adult trouser sales in a year, and baggy rose from 16.7% to 21.7% |
| Can machine learning forecast demand? | Only about as well as using the same week last year (26.6% vs 27.1% error) |
| Could a store test this? | Yes. A 4 week A/B test could detect a 2.2% change in spend per customer |

**Tools:** SQL (DuckDB), Python, pandas, scikit-learn, Matplotlib

## Findings

**1. Skinny lost ground to baggy, but it was still the bigger seller.** Comparing the last 12 weeks to the same weeks a year earlier, skinny and slim trousers fell from 48.9% to 41.5% of adult trouser sales. Baggy and wide rose from 16.7% to 21.7%. Over the full year the change was smaller (skinny 51.9% to 47.9%, baggy 15.9% to 17.1%), so most of the shift came late in the data.

![Trouser fit by month](results/trouser_fit.png)

**2. Cardigans and blazers gained the most share. Shorts lost the most.** Blazers were also up and shorts also down in the 24 weeks before COVID. Cardigans were not, so their rise may be a lockdown effect.

![Rising styles](results/rising_styles.png)

**3. A machine learning forecast only tied a simple rule.** The model was off by 26.6% on average, and "same week last year" was off by 27.1%. For fashion, last year's season is already a strong guess.

![Forecast error](results/forecast_error.png)

**4. A homepage test would be practical.** With 386,841 recent customers, a 50/50 test over 4 weeks could detect a 2.2% change in spend per customer. Using past spend to reduce noise (CUPED) cut the needed sample by 13%. In 1,000 simulated tests with no real change, the false alarm rate was 4.1% (target 5%).

Full numbers are in [results/REPORT.md](results/REPORT.md).

## How it works

- **Trends:** SQL compares the last 12 weeks to the same weeks a year earlier, so seasons do not look like trends
- **Forecast:** a gradient boosting model, tested on 6 past periods it had not seen and compared to 3 simple methods
- **A/B test:** sample size planning with CUPED, checked with simulated tests. H&M did not run this test, so it is a plan and not a measured result

The code is in [`sql/`](sql) and [`src/`](src). To run it yourself, see the [setup guide](docs/setup.md).

Data: [H&M Personalized Fashion Recommendations](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations) on Kaggle, for non-commercial and academic use. It is not included in this repo.

## Limits

- Two years of data cannot show a 20 year fashion cycle
- 2020 changes mix fashion with COVID
- Trouser fit is read from product text, and about a third of sales do not clearly say skinny or baggy
- The data shows what sold, not what was out of stock
