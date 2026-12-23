# Makes small FAKE files with the same columns as the H&M data.
# Only for checking that the code runs. Never report results from it.
import os
import numpy as np
import pandas as pd


def make(folder, n_customers=20000, n_sales=600000, seed=0):
    os.makedirs(folder, exist_ok=True)
    rng = np.random.default_rng(seed)
    types = ["Trousers", "Dress", "Sweater", "T-shirt", "Top", "Blouse", "Jacket",
             "Shorts", "Skirt", "Hoodie", "Shirt", "Cardigan", "Bra", "Socks", "Coat"]
    rows = []
    for i in range(1500):
        kind = types[i % len(types)]
        fit = ["Skinny", "Wide", "Regular"][(i // len(types)) % 3]
        rows.append([f"{100000000 + i:010d}", f"{fit} {kind}", kind,
                     ["Ladieswear", "Menswear", "Divided"][i % 3], f"{kind} with a {fit.lower()} fit"])
    articles = pd.DataFrame(rows, columns=["article_id", "prod_name", "product_type_name",
                                           "index_group_name", "detail_desc"])
    articles.to_csv(f"{folder}/articles.csv", index=False)

    days = pd.date_range("2018-09-20", "2020-09-22")
    d = rng.integers(0, len(days), n_sales)
    t = rng.integers(0, len(types), n_sales)
    # planted pattern 1: seasons, plus hoodies growing and skirts shrinking
    season = 1 + 0.5 * np.sin(2 * np.pi * d / 365 + t)
    trend = np.where(t == 9, 0.5 + d / len(days), np.where(t == 8, 1.5 - d / len(days), 1.0))
    keep = rng.random(n_sales) < season * trend / 2.3
    d, t = d[keep], t[keep]
    # planted pattern 2: wide fits go from 20 to 60 percent of sales
    wide = rng.random(len(d)) < 0.2 + 0.4 * d / len(days)
    fit = np.where(wide, 1, rng.choice([0, 2], len(d)))
    article = t + len(types) * (fit + 3 * rng.integers(0, 33, len(d)))
    # some customers buy a lot more than others
    weight = rng.gamma(0.7, 1, n_customers)
    buyer = rng.choice(n_customers, len(d), p=weight / weight.sum())
    sales = pd.DataFrame({
        "t_dat": days[d].strftime("%Y-%m-%d"),
        "customer_id": [f"c{b:06d}" for b in buyer],
        "article_id": articles.article_id.to_numpy()[article],
        "price": rng.gamma(4, 0.007, len(d)).round(5),
        "sales_channel_id": rng.integers(1, 3, len(d))})
    sales.sort_values("t_dat").to_csv(f"{folder}/transactions_train.csv", index=False)
