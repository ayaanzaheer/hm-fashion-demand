# Runs the whole project.
#   python3 run.py          uses the real H&M files in data/
#   python3 run.py --fake   uses small fake files, only to check the code works
import os
import sys
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "src")
import ab_test
import fake_data
import forecast

FAKE = "--fake" in sys.argv
DATA = "data_fake" if FAKE else "data"
OUT = "results_fake" if FAKE else "results"
BLUE, ORANGE, INK, GRID = "#257de0", "#f47230", "#333333", "#e5e5e5"


def sql(name):
    with open(f"sql/{name}.sql") as f:
        return f.read()


def pct(x, digits=1):
    return f"{100 * x:.{digits}f}%"


def clean_axes(ax, title):
    ax.set_title(title + (" (FAKE DATA)" if FAKE else ""), loc="left", color=INK, fontsize=12)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=INK, length=0)


def save(fig, name):
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    source = "Fake data" if FAKE else "H&M purchases, Sep 2018 to Sep 2020 (Kaggle)"
    fig.text(0.01, 0.015, f"Source: {source}", fontsize=8, color="#666666")
    fig.savefig(f"{OUT}/{name}.png", dpi=150)
    plt.close(fig)


def table(df):
    # simple markdown table
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


if FAKE:
    fake_data.make(DATA)
for name in ("transactions_train.csv", "articles.csv"):
    if not os.path.exists(f"{DATA}/{name}"):
        sys.exit(f"Missing {DATA}/{name}. See docs/setup.md for the download steps.")
os.makedirs(OUT, exist_ok=True)

# ---------- 1. load ----------
print("Loading data (a few minutes on the real files)...")
db_file = f"{OUT}/hm.duckdb"
if os.path.exists(db_file):
    os.remove(db_file)
con = duckdb.connect(db_file)
# article_id has leading zeros, so read it as text
con.execute(f"""CREATE TABLE articles AS SELECT article_id, prod_name, product_type_name,
    index_group_name, detail_desc
    FROM read_csv('{DATA}/articles.csv', header=true, all_varchar=true)""")
con.execute(f"""CREATE TABLE transactions AS
    SELECT CAST(t_dat AS DATE) AS t_dat, customer_id, article_id, CAST(price AS DOUBLE) AS price
    FROM read_csv('{DATA}/transactions_train.csv', header=true, all_varchar=true)""")
n_sales, first_day, last_day = con.execute(
    "SELECT COUNT(*), MIN(t_dat), MAX(t_dat) FROM transactions").fetchone()

# ---------- 2. SQL trends ----------
print("Running SQL...")
con.execute(sql("01_weekly_sales"))
weekly = con.execute("SELECT * FROM weekly_sales ORDER BY 1, 2").df()
rising = con.execute(sql("02_rising_styles")).df()
fit = con.execute(sql("03_trouser_fit")).df()
season = con.execute(sql("05_fit_same_season")).df()
rising.to_csv(f"{OUT}/rising_styles.csv", index=False)
fit.to_csv(f"{OUT}/trouser_fit.csv", index=False)
season.to_csv(f"{OUT}/trouser_fit_same_season.csv", index=False)

show = rising if len(rising) <= 12 else rising.iloc[list(range(6)) + list(range(-6, 0))]
show = show.iloc[::-1]
fig, ax = plt.subplots(figsize=(8, 5))
colors = [BLUE if v >= 0 else ORANGE for v in show.share_change_pct]
bars = ax.barh(show.product_type_name, show.share_change_pct, color=colors, height=0.6)
ax.bar_label(bars, fmt="%+.0f%%", padding=4, color=INK)
ax.axvline(0, color=INK, lw=0.8)
ax.margins(x=0.15)
ax.set_xticks([])
clean_axes(ax, f"{rising.product_type_name.iloc[0]} gained the most share, {rising.product_type_name.iloc[-1]} lost the most\n"
           "Change in share of sales, last 12 weeks vs same weeks a year earlier")
save(fig, "rising_styles")

fig, ax = plt.subplots(figsize=(8, 4.5))
for col, label, color in (("skinny_slim_pct", "Skinny / slim", ORANGE),
                          ("baggy_wide_pct", "Baggy / wide", BLUE)):
    ax.plot(fit.month, fit[col], color=color, lw=2, label=label)
ax.set_ylim(0)
ax.set_ylabel("% of adult trouser sales", color=INK)
ax.grid(axis="y", color=GRID)
ax.legend(frameon=False)
clean_axes(ax, f"Skinny share swings between {fit.skinny_slim_pct.min():.0f}% and {fit.skinny_slim_pct.max():.0f}% "
           "with the seasons")
save(fig, "trouser_fit")

# ---------- 3. forecast ----------
print("Testing the forecast...")
units = forecast.make_table(weekly)
preds, scores, by_fold = forecast.backtest(units)
upcoming = forecast.forecast_next(units)
preds.to_csv(f"{OUT}/backtest_predictions.csv", index=False)
upcoming.to_csv(f"{OUT}/next_4_weeks.csv", index=False)
score = scores.set_index("method").WAPE
baselines = score.drop("model")
best = baselines.idxmin()
folds_won = int((by_fold.model < by_fold[best]).sum())
names = {"model": "Model", "last_week": "Repeat last week", "avg4": "Average of last 4 weeks",
         "same_week_last_year": "Same week last year"}

fig, ax = plt.subplots(figsize=(8, 3.2))
s = scores.iloc[::-1]
bars = ax.barh([names[m] for m in s.method], 100 * s.WAPE,
               color=[BLUE if m == "model" else "#a9a9a9" for m in s.method], height=0.6)
ax.bar_label(bars, fmt="%.1f%%", padding=4, color=INK)
ax.margins(x=0.12)
ax.set_xticks([])
clean_axes(ax, f"Model error is {100 * score['model']:.1f}%, best simple method is {100 * baselines[best]:.1f}%\n"
           "Total error / total units, lower is better")
save(fig, "forecast_error")

# ---------- 4. A/B test plan ----------
print("Simulating A/B tests...")
ab = ab_test.run(con.execute(sql("04_experiment_customers")).df())
con.close()

# ---------- 5. report ----------
gain = 1 - score["model"] / baselines[best]
if gain > 0.05:
    verdict = f"The model beat the best simple method ({names[best].lower()}) by {pct(gain)}."
elif gain > -0.05:
    # under 5 percent is too close to call with only 6 test periods
    verdict = (f"**Basically a tie.** The model and the best simple method "
               f"({names[best].lower()}) are within 5% of each other.")
else:
    verdict = (f"The model lost to the best simple method ({names[best].lower()}). "
               "The simple method is the better choice here.")
top = rising.iloc[0]
low = rising.iloc[-1]
score_table = scores.assign(method=scores.method.map(names), WAPE=scores.WAPE.map(pct))
fit_names = {"skinny_slim": "Skinny / slim", "baggy_wide": "Baggy / wide", "other": "Other / unclear"}
season_table = season.assign(fit=season.fit.map(fit_names))
for col in ("before_pct", "after_pct"):
    season_table[col] = season_table[col].map("{:.1f}%".format)
season_table.columns = ["Period", "Fit", "Year earlier", "Latest"]
size_rows = "\n".join(f"| {pct(r['lift'], 0)} | {r['raw']:,} | {r['cuped']:,} |" for r in ab["sizes"])
warning = "> **FAKE DATA. This only proves the code runs. Do not use these numbers.**\n\n" if FAKE else ""

report = f"""# H&M Fashion Demand: Results

{warning}{n_sales:,} purchases from {first_day} to {last_day}.

## 1. Which styles are rising?

Biggest gain in share of sales: **{top.product_type_name}** ({top.share_change_pct:+.1f}%).
Biggest drop: **{low.product_type_name}** ({low.share_change_pct:+.1f}%).

![Rising styles](rising_styles.png)

## 2. Skinny vs baggy

Share of adult trouser sales, compared to the same weeks one year earlier:

{table(season_table)}

Fit follows the seasons (skinny is higher in winter), so comparing two different months
would be misleading. Only the same weeks a year apart are compared here.

![Trouser fit](trouser_fit.png)

## 3. Can we forecast demand 1 to 4 weeks ahead?

{verdict} It won in {folds_won} of {len(by_fold)} test periods.

{table(score_table)}

WAPE = total error / total units sold.

![Forecast error](forecast_error.png)

## 4. A/B test plan

**H&M did not run this test. This section plans one and checks the method on real customers.**

Idea: show rising styles first on the homepage. Metric: spend per customer over 4 weeks.

- Customers available: {ab['customers']:,} ({pct(ab['bought_in_window'])} bought again in the window)
- Past spend and later spend have a correlation of {ab['correlation']:.2f}, so CUPED cuts variance by {pct(ab['variance_cut'])}
- Smallest lift we could detect: {pct(ab['mde_raw'], 2)} without CUPED, {pct(ab['mde_cuped'], 2)} with it

Customers needed per group (80% power, 5% significance):

| Lift | Without CUPED | With CUPED |
|---|---|---|
{size_rows}

Checks, using {ab['runs']:,} random splits each:

| Check | Expected | Got |
|---|---|---|
| False alarms with no real change | 5% | {pct(ab['aa']['cuped'])} |
| Detected a planted {pct(ab['mde_cuped'], 2)} lift, with CUPED | 80% | {pct(ab['planted']['cuped'])} |
| Detected the same lift, without CUPED | lower | {pct(ab['planted']['raw'])} |
| 95% interval contained the true lift | 95% | {pct(ab['planted']['coverage'])} |

## Limits

- Two years of data cannot show a 20 year fashion cycle.
- COVID hit in 2020, so year over year changes mix fashion with lockdown.
- Fit comes from words in the product text, so some items are labeled wrong.
- Sales show what people bought, not what was out of stock.
- The planted lift raises spend of people who already buy. A real change could work differently.
"""
with open(f"{OUT}/REPORT.md", "w") as f:
    f.write(report)
print(f"Done. Open {OUT}/REPORT.md")
