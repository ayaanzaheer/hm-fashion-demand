# Forecast weekly units for each product type, 1 to 4 weeks ahead.
# Every test week comes after the data the model was trained on.
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

HORIZONS = [1, 2, 3, 4]
FOLDS = 6          # number of times we pretend it is "today" and forecast
FEATURES = ["horizon", "last_vs_avg4", "avg4_vs_avg12",
            "year_ago_ratio", "week_of_year", "log_avg4"]


def make_table(weekly, top_n=40):
    # rows = weeks, columns = product types, values = units
    table = weekly.pivot(index="week_num", columns="product_type_name", values="units")
    table = table.reindex(range(int(weekly.week_num.max()) + 1)).fillna(0)
    table = table.drop(columns=["Unknown"], errors="ignore")
    # pick the biggest types using only weeks before the first test
    first_test = len(table) - 1 - FOLDS * 4
    biggest = table.loc[:first_test].sum().nlargest(top_n).index
    return table[biggest]


def make_rows(table, origin):
    # origin = the last week we are allowed to look at
    last = table.loc[origin]
    avg4 = table.loc[origin - 3:origin].mean()
    avg12 = table.loc[origin - 11:origin].mean()
    rows = []
    for h in HORIZONS:
        target = origin + h
        # same season last year: how did the target week compare to
        # the 4 weeks that led up to this same point
        if origin - 55 >= 0:
            year_ago = table.loc[target - 52]
            year_ago_avg4 = table.loc[origin - 55:origin - 52].mean()
            ratio = np.log((year_ago + 1) / (year_ago_avg4 + 1))
        else:
            year_ago = pd.Series(np.nan, index=table.columns)
            ratio = year_ago
        actual = table.loc[target] if target in table.index else np.nan
        rows.append(pd.DataFrame({
            "product_type_name": table.columns,
            "origin": origin,
            "horizon": h,
            "actual": actual,
            "avg4": avg4.values,
            "last_vs_avg4": np.log((last + 1) / (avg4 + 1)).values,
            "avg4_vs_avg12": np.log((avg4 + 1) / (avg12 + 1)).values,
            "year_ago_ratio": ratio.values,
            "week_of_year": target % 52,
            "log_avg4": np.log(avg4 + 1).values,
            # simple baselines the model has to beat
            "last_week": last.values,
            "same_week_last_year": year_ago.values,
        }))
    return pd.concat(rows, ignore_index=True)


def train(table, origin):
    # only use past origins whose answers were already known at this origin
    parts = [make_rows(table, o) for o in range(11, origin)]
    data = pd.concat(parts, ignore_index=True)
    data = data[data.origin + data.horizon <= origin]
    # predict growth compared to the recent 4 week average
    y = np.log((data.actual + 1) / (data.avg4 + 1))
    model = HistGradientBoostingRegressor(
        loss="absolute_error", learning_rate=0.05, max_iter=200,
        max_leaf_nodes=15, min_samples_leaf=40, random_state=0)
    model.fit(data[FEATURES], y, sample_weight=np.sqrt(data.avg4 + 1))
    return model


def predict(model, rows):
    guess = (rows.avg4 + 1) * np.exp(model.predict(rows[FEATURES])) - 1
    return guess.clip(lower=0)


def wape(actual, guess):
    # total error / total units. 0.20 means off by 20 percent overall
    return float(np.abs(actual - guess).sum() / actual.sum())


def backtest(table):
    last = int(table.index.max())
    origins = [last - 4 * k for k in range(FOLDS, 0, -1)]
    results = []
    for origin in origins:
        rows = make_rows(table, origin)
        rows["model"] = predict(train(table, origin), rows)
        results.append(rows)
    preds = pd.concat(results, ignore_index=True)

    names = ["model", "last_week", "avg4", "same_week_last_year"]
    scores = pd.DataFrame(
        [{"method": n, "WAPE": wape(preds.actual, preds[n])} for n in names])
    by_fold = pd.DataFrame(
        [{"origin": o, **{n: wape(g.actual, g[n]) for n in names}}
         for o, g in preds.groupby("origin")])
    return preds, scores.sort_values("WAPE"), by_fold


def forecast_next(table):
    # train on everything, then forecast the 4 weeks after the data ends
    last = int(table.index.max())
    rows = make_rows(table, last)
    rows["forecast"] = predict(train(table, last), rows)
    out = rows.groupby("product_type_name").agg(
        recent_weekly_units=("avg4", "first"), forecast_weekly_units=("forecast", "mean"))
    out["change_pct"] = 100 * (out.forecast_weekly_units / out.recent_weekly_units - 1)
    return out.sort_values("change_pct", ascending=False).round(1).reset_index()
