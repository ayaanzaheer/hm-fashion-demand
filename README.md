# H&M Fashion Demand

Which clothing styles are rising, can we forecast demand, and how would we test acting on it?

This project uses about 31 million H&M purchases from September 2018 to September 2020.

1. **SQL trends:** find rising and falling styles, including skinny vs baggy trousers
2. **Forecast:** predict weekly units 1 to 4 weeks ahead and compare to simple methods
3. **A/B test plan:** work out the sample size for a homepage test of rising styles and check the method with simulations

H&M did not run the A/B test. The data has purchases only, so this part is a test plan and not a measured result.

## Findings

**1. Skinny lost ground to baggy, but it was still the bigger seller.** Comparing the last 12 weeks to the same weeks a year earlier, skinny and slim trousers fell from 48.9% to 41.5% of adult trouser sales. Baggy and wide rose from 16.7% to 21.7%. Over the full year the change was smaller (skinny 51.9% to 47.9%, baggy 15.9% to 17.1%), so most of the shift came late in the data.

![Trouser fit by month](results/trouser_fit.png)

**2. Cardigans and blazers gained the most share. Shorts lost the most.** Blazers were also up and shorts also down in the 24 weeks before COVID. Cardigans were not, so their rise may be a lockdown effect.

![Rising styles](results/rising_styles.png)

**3. A machine learning forecast only tied a simple rule.** The model was off by 26.6% on average, and "same week last year" was off by 27.1%. For fashion, last year's season is already a strong guess.

![Forecast error](results/forecast_error.png)

**4. A homepage test would be practical.** With 386,841 recent customers, a 50/50 test over 4 weeks could detect a 2.2% change in spend per customer. Using past spend to reduce noise (CUPED) cut the needed sample by 13%. In 1,000 simulated tests with no real change, the false alarm rate was 4.1% (target 5%).

Full numbers are in [results/REPORT.md](results/REPORT.md).

## Limits

- Two years of data cannot show a 20 year fashion cycle
- 2020 changes mix fashion with COVID
- Trouser fit is read from product text, and about a third of sales do not clearly say skinny or baggy
- The data shows what sold, not what was out of stock

## How to run

1. Log in to Kaggle and accept the rules at https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations
2. From the Data tab, download only `transactions_train.csv` and `articles.csv`. Skip the images, they are huge.
3. Unzip both and put them in a folder named `data`
4. Run:

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 run.py
```

To check the code without the real data, run `python3 run.py --fake`. Those numbers are made up.

## Methods

- **Trends:** last 12 weeks vs the same 12 weeks a year earlier, using share of sales
- **Forecast:** gradient boosting, tested on 6 past periods it had not seen
- **A/B test:** power analysis, CUPED, A/A tests, and planted lifts

## Files

- `sql/` the five queries
- `src/forecast.py` forecast and testing
- `src/ab_test.py` A/B test planning
- `src/fake_data.py` fake files for checking the code
- `run.py` runs everything and writes the report

## Data

The data is from the H&M Personalized Fashion Recommendations competition on Kaggle, for non-commercial and academic use. It is not included in this repo.
