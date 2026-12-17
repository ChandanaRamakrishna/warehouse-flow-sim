"""Discrete-event simulation of a pick -> pack warehouse flow. ALL DATA IS SYNTHETIC.

Run:  python warehouse_sim.py
"""
from math import factorial

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import simpy

# Assumptions (invented for illustration, not measured)
ARRIVALS_PER_HR = 65   # Poisson order arrivals
PICK_MIN = 3.0         # mean pick time per order
PACK_MIN = 1.8         # mean pack time per order
CV = 0.5               # variability of task times (std / mean)
SHIFT_MIN = 480        # orders arrive for 8 hours
REPS = 30
SCENARIOS = {"Baseline (3 pick, 2 pack)": (3, 2),
             "Add pick station (4, 2)": (4, 2),
             "Add pack station (3, 3)": (3, 3),
             "Add both (4, 3)": (4, 3)}


def make_orders(seed, rate, horizon, cv):
    """Draw arrivals and task times up front, so every design faces identical orders."""
    a_rng, pick_rng, pack_rng = [np.random.default_rng(s)
                                 for s in np.random.SeedSequence(seed).spawn(3)]
    arrivals, t = [], a_rng.exponential(60 / rate)
    while t < horizon:
        arrivals.append(t)
        t += a_rng.exponential(60 / rate)
    shape = 1 / cv**2  # gamma distribution: positive, right-skewed
    n = len(arrivals)
    return (arrivals,
            pick_rng.gamma(shape, PICK_MIN / shape, n),
            pack_rng.gamma(shape, PACK_MIN / shape, n))


def simulate(pickers, packers, seed, rate=ARRIVALS_PER_HR, horizon=SHIFT_MIN, cv=CV):
    env = simpy.Environment()
    stages = {"pick": simpy.Resource(env, pickers), "pack": simpy.Resource(env, packers)}
    arrivals, pick_t, pack_t = make_orders(seed, rate, horizon, cv)
    log = []

    def order(i):
        row = {"arrive": env.now}
        for name, duration in (("pick", pick_t[i]), ("pack", pack_t[i])):
            queued = env.now
            with stages[name].request() as req:
                yield req
                row[f"{name}_wait"] = env.now - queued
                row[f"{name}_start"] = env.now
                yield env.timeout(duration)
                row[f"{name}_end"] = env.now
        log.append(row)

    def source():
        for i, at in enumerate(arrivals):
            yield env.timeout(at - env.now)
            env.process(order(i))

    env.process(source())
    env.run()  # runs until every order is finished, so no slow order is dropped
    return pd.DataFrame(log)


def kpis(df, pickers, packers, horizon=SHIFT_MIN):
    def overlap(start, end):  # minutes of each interval that fall inside the shift
        return (end.clip(upper=horizon) - start.clip(upper=horizon)).sum()

    pick_q = overlap(df.arrive, df.pick_start) / horizon
    pack_q = overlap(df.pick_end, df.pack_start) / horizon
    cycle = df.pack_end - df.arrive
    return {"throughput_per_hr": (df.pack_end <= horizon).sum() / (horizon / 60),
            "cycle_mean_min": cycle.mean(),
            "cycle_p90_min": cycle.quantile(0.9),
            "pick_queue": pick_q,
            "pack_queue": pack_q,
            "pick_util": overlap(df.pick_start, df.pick_end) / (pickers * horizon),
            "pack_util": overlap(df.pack_start, df.pack_end) / (packers * horizon),
            "finish_after_shift_min": max(df.pack_end.max() - horizon, 0)}


def experiment(rate=ARRIVALS_PER_HR):
    rows = [{"scenario": name, "rep": r, **kpis(simulate(p, k, r, rate), p, k)}
            for name, (p, k) in SCENARIOS.items() for r in range(REPS)]
    return pd.DataFrame(rows)


def validate():
    """With exponential times (CV=1) the pick stage is an M/M/c queue with a known answer."""
    rate, c = 45, 3
    lam, mu = rate / 60, 1 / PICK_MIN
    a, rho = lam / mu, lam / (c * mu)
    top = a**c / (factorial(c) * (1 - rho))
    p_wait = top / (sum(a**n / factorial(n) for n in range(c)) + top)
    theory = p_wait / (c * mu - lam)
    sim = np.mean([simulate(c, 50, s, rate, 20000, cv=1.0).query("arrive > 1000").pick_wait.mean()
                   for s in range(10)])
    return theory, sim


if __name__ == "__main__":
    theory, sim = validate()
    print(f"Validation, mean pick wait (min): Erlang C {theory:.2f} vs simulation {sim:.2f}\n")

    raw = experiment()
    summary = raw.drop(columns="rep").groupby("scenario", sort=False).mean()
    print(summary.round(2).T.to_string())
    wide = raw.pivot(index="rep", columns="scenario", values="cycle_mean_min")
    base = wide[list(SCENARIOS)[0]]
    print("\nChange in mean cycle time vs baseline (min, paired 95% CI)")
    for name in list(SCENARIOS)[1:]:
        d = wide[name] - base
        print(f"  {name}: {d.mean():.1f} +/- {2.045 * d.std() / np.sqrt(REPS):.1f}")  # t, 29 df
    summary.round(3).to_csv("results_summary.csv")

    rates = range(45, 76, 5)
    sweep = {r: experiment(r).groupby("scenario", sort=False).cycle_mean_min.mean() for r in rates}
    sweep = pd.DataFrame(sweep).T
    sweep.round(2).to_csv("results_demand_sweep.csv", index_label="arrivals_per_hr")
    print("\nMean cycle time (min) by arrivals per hour\n", sweep.round(1).T.to_string())

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    summary[["pick_queue", "pack_queue"]].plot.bar(ax=ax[0], rot=15)
    ax[0].set(title="Average queue length (synthetic)", xlabel="", ylabel="orders waiting")
    sweep.plot(ax=ax[1], marker="o")
    ax[1].set(title="Cycle time vs demand (synthetic)", xlabel="orders per hour", ylabel="minutes")
    plt.tight_layout()
    plt.savefig("results.png", dpi=150)
