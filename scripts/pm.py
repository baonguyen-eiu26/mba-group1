"""Shared portfolio maths for the BUS520 group project (Week 5 method).
Annual return = (1 + mean daily)^252 - 1 ; annual sigma = daily sigma * sqrt(252) ; Rf = VN 15y gov bond 4.5219%."""
import numpy as np, pandas as pd, os
from scipy.optimize import minimize

RF = 0.045219
DAYS = 252
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "analysis")


def load_prices():
    p = pd.read_csv(os.path.join(DATA, "prices_vnd.csv"), index_col=0, parse_dates=True)
    i = pd.read_csv(os.path.join(DATA, "indices_vnd.csv"), index_col=0, parse_dates=True)
    return p.join(i, how="outer")


def sector_map():
    return pd.read_csv(os.path.join(DATA, "universe.csv")).set_index("ticker")["sector"]


def annual_stats(r):
    mu = (1 + r.mean()) ** DAYS - 1
    cov = r.cov() * DAYS
    return mu, cov


def port(w, mu, cov):
    ret = float(np.dot(w, mu))
    vol = float(np.sqrt(w @ cov.values @ w))
    return ret, vol, (ret - RF) / vol


def constraints(tickers, sectors, wmin, wmax, smax):
    n = len(tickers)
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1}]
    for s in sorted(set(sectors[t] for t in tickers)):
        idx = [k for k, t in enumerate(tickers) if sectors[t] == s]
        cons.append({"type": "ineq", "fun": lambda w, idx=idx: smax - w[idx].sum()})
    return [(wmin, wmax)] * n, cons


def max_sharpe(mu, cov, bounds, cons):
    n = len(mu)
    f = lambda w: -port(w, mu, cov)[2]
    res = minimize(f, np.repeat(1 / n, n), method="SLSQP", bounds=bounds, constraints=cons, options={"maxiter": 1000})
    return res.x


def min_var(mu, cov, bounds, cons):
    n = len(mu)
    res = minimize(lambda w: w @ cov.values @ w, np.repeat(1 / n, n), method="SLSQP", bounds=bounds, constraints=cons)
    return res.x


def frontier(mu, cov, bounds, cons, npts=40):
    wmv = min_var(mu, cov, bounds, cons)
    r0 = port(wmv, mu, cov)[0]
    # highest feasible return
    res = minimize(lambda w: -np.dot(w, mu), np.repeat(1 / len(mu), len(mu)), method="SLSQP", bounds=bounds, constraints=cons)
    r1 = float(np.dot(res.x, mu))
    pts = []
    for tr in np.linspace(r0, r1, npts):
        c2 = cons + [{"type": "eq", "fun": lambda w, tr=tr: np.dot(w, mu) - tr}]
        rr = minimize(lambda w: w @ cov.values @ w, wmv, method="SLSQP", bounds=bounds, constraints=c2)
        if rr.success:
            pts.append((port(rr.x, mu, cov)[1], tr))
    return pd.DataFrame(pts, columns=["vol", "ret"])


def monte_carlo(mu, cov, n=20000, seed=520):
    rng = np.random.default_rng(seed)
    W = rng.dirichlet(np.ones(len(mu)), n)
    ret = W @ mu.values
    vol = np.sqrt(np.einsum("ij,jk,ik->i", W, cov.values, W))
    return pd.DataFrame({"ret": ret, "vol": vol, "sharpe": (ret - RF) / vol})


def perf(port_r, bench_r, rf=RF):
    """Week 6 measures on daily simple returns; annualised as in Week 5."""
    rfd = (1 + rf) ** (1 / DAYS) - 1
    ann = lambda x: (1 + x.mean()) ** DAYS - 1
    rp, rm = ann(port_r), ann(bench_r)
    sp, sm = port_r.std() * np.sqrt(DAYS), bench_r.std() * np.sqrt(DAYS)
    beta = port_r.cov(bench_r) / bench_r.var()
    te = (port_r - bench_r).std() * np.sqrt(DAYS)
    cum = lambda x: (1 + x).prod() - 1
    return {
        "Return (%/yr)": rp * 100, "Benchmark return (%/yr)": rm * 100,
        "Holding-period return (%)": cum(port_r) * 100, "Benchmark HPR (%)": cum(bench_r) * 100,
        "Volatility (%/yr)": sp * 100, "Benchmark volatility (%/yr)": sm * 100,
        "Beta": beta,
        "Sharpe": (rp - rf) / sp, "Benchmark Sharpe": (rm - rf) / sm,
        "Treynor (%)": (rp - rf) / beta * 100, "Benchmark Treynor (%)": (rm - rf) * 100,
        "Jensen alpha (%/yr)": (rp - (rf + beta * (rm - rf))) * 100,
        "Tracking error (%/yr)": te * 100,
        "Information ratio": (rp - rm) / te,
        "Max drawdown (%)": (((1 + port_r).cumprod() / (1 + port_r).cumprod().cummax()) - 1).min() * 100,
    }
