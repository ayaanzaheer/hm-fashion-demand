# Plan an A/B test on real customers and prove the method works.
# H&M did NOT run this test. No real treatment effect is measured here.
#
# Idea to test: show rising styles first on the homepage.
# Metric: spend per customer over 4 weeks.
import numpy as np
from scipy import stats

ALPHA = 0.05
POWER = 0.80
Z_SUM = stats.norm.ppf(1 - ALPHA / 2) + stats.norm.ppf(POWER)   # 1.96 + 0.84 = 2.80


def cuped(post, pre):
    # CUPED removes the part of spend we could already guess from past spend.
    # theta = cov(pre, post) / var(pre)
    theta = np.cov(pre, post)[0, 1] / np.var(pre, ddof=1)
    return post - theta * (pre - pre.mean())


def z_test(values, treated):
    a, b = values[~treated], values[treated]
    diff = b.mean() - a.mean()
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    p = 2 * stats.norm.sf(abs(diff / se))
    return diff, se, p


def needed_per_group(values, lift):
    # n = 2 * (z_alpha + z_power)^2 * variance / (lift * mean)^2
    return int(np.ceil(2 * Z_SUM**2 * values.var(ddof=1) / (lift * values.mean())**2))


def smallest_lift(values):
    # smallest lift we would catch 80 percent of the time with a 50/50 split
    n = len(values) / 2
    return float(Z_SUM * np.sqrt(2 * values.var(ddof=1) / n) / values.mean())


def simulate(post, pre, lift, runs, seed):
    # split customers at random, add a known lift, count how often we detect it
    rng = np.random.default_rng(seed)
    n = len(post)
    raw_hits = cuped_hits = covered = 0
    for _ in range(runs):
        treated = np.zeros(n, dtype=bool)
        treated[rng.choice(n, n // 2, replace=False)] = True
        y = np.where(treated, post * (1 + lift), post)
        raw_hits += z_test(y, treated)[2] < ALPHA
        diff, se, p = z_test(cuped(y, pre), treated)
        cuped_hits += p < ALPHA
        # does the 95 percent interval contain the true effect
        covered += abs(diff - lift * post.mean()) < 1.96 * se
    return {"raw": raw_hits / runs, "cuped": cuped_hits / runs, "coverage": covered / runs}


def run(customers, runs=1000):
    pre = customers.pre_spend.to_numpy(float)
    post = customers.post_spend.to_numpy(float)
    adjusted = cuped(post, pre)
    lift = smallest_lift(adjusted)
    return {
        "customers": len(post),
        "bought_in_window": float((post > 0).mean()),
        "correlation": float(np.corrcoef(pre, post)[0, 1]),
        "variance_cut": float(1 - adjusted.var() / post.var()),
        "mde_raw": smallest_lift(post),
        "mde_cuped": lift,
        "sizes": [{"lift": x, "raw": needed_per_group(post, x),
                   "cuped": needed_per_group(adjusted, x)} for x in (0.01, 0.02, 0.05)],
        "runs": runs,
        # A/A test: no lift at all, so "wins" should happen about 5 percent of the time
        "aa": simulate(post, pre, 0.0, runs, seed=1),
        # known lift: CUPED should catch it about 80 percent of the time
        "planted": simulate(post, pre, lift, runs, seed=2),
    }
