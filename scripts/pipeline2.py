"""News-driven timeline (group decision 28/11/2026):
  formation 01/12/2025 (data to 28/11/2025, Q3/2025 statements, news known by then), sigma target 15%
  6-month IPS review 01/06/2026 (data to 29/05/2026, Q1/2026 statements): sell holdings that fail the screen / red flags, replace in-sector
  evaluation to 27/11/2026, then rebalance 30/11/2026 for the client's second year (sigma target 10%).
usage: pipeline2.py <config.json>"""
import sys, os, json, numpy as np, pandas as pd
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pm
from pm import RF, DAYS, OUT, DATA, annual_stats, port, constraints, max_sharpe, min_var, frontier, monte_carlo, perf

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
sec = pd.read_csv(os.path.join(DATA, "universe2.csv")).set_index("ticker")["sector"]
p = pd.read_csv(os.path.join(DATA, "prices2_vnd.csv"), index_col=0, parse_dates=True)
idx = pd.read_csv(os.path.join(DATA, "indices_vnd.csv"), index_col=0, parse_dates=True)
p = p.join(idx, how="outer")
rfd = (1 + RF) ** (1 / DAYS) - 1
BUY, SELL = 0.0015, 0.0025
IDX = {"Banks": "VNFIN", "Securities": "VNFIN", "Steel & materials": "VNMAT", "Construction": "VNIND", "Retail": "VNCOND",
       "Oil & gas": "VNENE", "Logistics & ports": "VNIND", "IT": "VNIT", "Industrial parks": "VNREAL", "Health care": "VNHEAL",
       "Utilities": "VNUTI", "Fertilizer & chemicals": "VNMAT", "Exporters": "VNCONS", "Real estate": "VNREAL"}
ALLIDX = ["VNFIN", "VNIT", "VNREAL", "VNCONS", "VNCOND", "VNIND", "VNMAT", "VNENE", "VNUTI", "VNHEAL"]


def optimise(tag, a, b, sigma, tk):
    r = p.loc[a:b, tk].pct_change().dropna(how="all").fillna(0)
    mu, cov = annual_stats(r)
    bnd, cons = constraints(tk, sec, 0.05, 0.25, 0.40)
    wT = max_sharpe(mu, cov, bnd, cons)
    bu, cu = constraints(tk, sec, 0.0, 1.0, 1.0); wU = max_sharpe(mu, cov, bu, cu)
    rT, sT, shT = port(wT, mu, cov); y = min(1.0, sigma / sT)
    out = {"tag": tag, "window": [a, b], "n_days": len(r), "sigma_target": sigma, "assets": tk,
           "mu": mu.round(5).to_dict(), "vol": dict(zip(tk, np.sqrt(np.diag(cov)).round(5))),
           "w_tangency": dict(zip(tk, wT.round(4))), "w_unconstrained": dict(zip(tk, wU.round(4))),
           "tangency": {"ret": rT, "vol": sT, "sharpe": shT}, "unconstrained": dict(zip(["ret", "vol", "sharpe"], port(wU, mu, cov))),
           "y_risky": y, "complete": {"ret": RF + y * (rT - RF), "vol": y * sT},
           "w_complete": {**{t: round(y * w, 4) for t, w in zip(tk, wT)}, "RISK_FREE": round(1 - y, 4)}}
    json.dump(out, open(os.path.join(OUT, f"v2_portfolio_{tag}.json"), "w"), indent=1)
    frontier(mu, cov, bnd, cons).to_csv(os.path.join(OUT, f"v2_frontier_{tag}.csv"), index=False)
    frontier(mu, cov, bu, cu).to_csv(os.path.join(OUT, f"v2_frontier_unc_{tag}.csv"), index=False)
    monte_carlo(mu, cov).sample(4000, random_state=1).to_csv(os.path.join(OUT, f"v2_montecarlo_{tag}.csv"), index=False)
    r.corr().round(3).to_csv(os.path.join(OUT, f"v2_corr_{tag}.csv"))
    return out


def hold_path(w, a, b, v0):
    tk = [t for t in w if t != "RISK_FREE"]
    px = p.loc[a:b, tk].ffill(); rel = px / px.iloc[0]; n = np.arange(len(px))
    hv = rel * pd.Series({t: w[t] for t in tk}) * v0
    hv["RISK_FREE"] = w.get("RISK_FREE", 0) * v0 * (1 + rfd) ** n
    return hv


def trade_cost(cur, new):
    keys = (set(cur) | set(new)) - {"RISK_FREE"}
    s = sum(max(0, cur.get(k, 0) - new.get(k, 0)) for k in keys); b = sum(max(0, new.get(k, 0) - cur.get(k, 0)) for k in keys)
    return s * SELL + b * BUY, s, b


F = optimise("formation", cfg["est1"][0], cfg["est1"][1], cfg["sigma1"], cfg["picks1"])
w0 = F["w_complete"]; c0 = (1 - w0["RISK_FREE"]) * BUY; v0 = 1 - c0
T0, TR, T1 = cfg["t0"], cfg["review"], cfg["t1"]
h1 = hold_path(w0, T0, TR, v0)
drift = (h1.iloc[-1] / h1.iloc[-1].sum()).to_dict(); V = h1.iloc[-1].sum()
# review: replace each sold ticker by its substitute, keeping the drifted weight
w1 = dict(drift)
for old, new in cfg["review_swaps"].items():
    wt = w1.pop(old);
    if new: w1[new] = w1.get(new, 0) + wt
    else: w1["RISK_FREE"] += wt
cR, sR, bR = trade_cost(drift, w1); V1 = V * (1 - cR)
h2 = hold_path(w1, TR, T1, V1)
val = pd.concat([h1.sum(axis=1), h2.sum(axis=1).iloc[1:]])
# static comparison: no review trades
hs = hold_path(w0, T0, T1, v0).sum(axis=1)
vni = p.loc[T0:T1, "VNINDEX"]; etf = p.loc[T0:T1, "E1VFVN30"].ffill()
curves = pd.DataFrame({"Portfolio (with 6-month review)": val, "Portfolio (no review)": hs, "VN-Index": vni / vni.iloc[0], "E1VFVN30 ETF": etf / etf.iloc[0]})
curves.to_csv(os.path.join(OUT, "v2_value_curves.csv"))
ret = curves.pct_change().dropna()
rows = []
for name, (a, b) in {"H1 (01/12/25-29/05/26)": (T0, TR), "H2 (01/06/26-27/11/26)": (TR, T1), "Full year": (T0, T1)}.items():
    rr = ret.loc[pd.Timestamp(a) + pd.Timedelta(days=1):b]
    for col in ["Portfolio (with 6-month review)", "Portfolio (no review)", "E1VFVN30 ETF"]:
        d = perf(rr[col], rr["VN-Index"]); d.update(period=name, portfolio=col); rows.append(d)
P = pd.DataFrame(rows).set_index(["period", "portfolio"]); P.round(4).to_csv(os.path.join(OUT, "v2_performance.csv"))


def style_weights(a, b):
    r = p.loc[a:b, ALLIDX + ["VNINDEX"]].pct_change().dropna(); X, y = r[ALLIDX].values, r["VNINDEX"].values; n = len(ALLIDX)
    res = minimize(lambda w: ((y - X @ w) ** 2).sum(), np.repeat(1 / n, n), bounds=[(0, 1)] * n, constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}], method="SLSQP")
    return pd.Series(res.x, index=ALLIDX), 1 - ((y - X @ res.x) ** 2).sum() / ((y - y.mean()) ** 2).sum()


def brinson_monthly(hv, a, b):
    wb, r2 = style_weights(a, b)
    tk = [t for t in hv if t != "RISK_FREE"]; ix = p.loc[a:b, ALLIDX].ffill(); vn = p.loc[a:b, "VNINDEX"]
    ends = sorted(set([hv.index[0]] + [hv.index[hv.index <= d][-1] for d in hv.resample("ME").last().index] + [hv.index[-1]]))
    tot = pd.DataFrame(0.0, index=ALLIDX + ["CASH"], columns=["allocation", "selection", "interaction"])
    for s, e in zip(ends[:-1], ends[1:]):
        v0, v1 = hv.loc[s], hv.loc[e]; V0 = v0.sum(); rbs = ix.loc[e] / ix.loc[s] - 1; Rb = float((wb * rbs).sum())
        rf_sub = v1["RISK_FREE"] / v0["RISK_FREE"] - 1 if v0["RISK_FREE"] > 0 else 0.0
        for i in ALLIDX + ["CASH"]:
            mem = [t for t in tk if IDX[sec[t]] == i] if i != "CASH" else ["RISK_FREE"]
            wp = v0[mem].sum() / V0 if mem else 0.0
            rp = (v1[mem].sum() / v0[mem].sum() - 1) if (mem and v0[mem].sum() > 0) else (rf_sub if i == "CASH" else rbs[i])
            wbi = wb.get(i, 0.0); rbi = rbs[i] if i != "CASH" else rf_sub
            tot.loc[i] += [(wp - wbi) * (rbi - Rb), wbi * (rp - rbi), (wp - wbi) * (rp - rbi)]
    Rp = hv.iloc[-1].sum() / hv.iloc[0].sum() - 1; RbV = vn.iloc[-1] / vn.iloc[0] - 1; tot["total"] = tot.sum(axis=1)
    return tot, {"Rp": float(Rp), "Rb": float(RbV), "active": float(Rp - RbV), "style_R2": float(r2), "allocation": tot.allocation.sum(),
                 "selection": tot.selection.sum(), "interaction": tot.interaction.sum(), "residual": float(Rp - RbV - tot.total.sum())}


att = {}
for nm, hv, a, b in [("H1", h1, T0, TR), ("H2", h2, TR, T1)]:
    t, s = brinson_monthly(hv, a, b); t.round(5).to_csv(os.path.join(OUT, f"v2_brinson_{nm}.csv")); att[nm] = s
contrib = {}
for nm, hv in [("H1", h1), ("H2", h2)]:
    c = (hv.iloc[-1] - hv.iloc[0]) / hv.iloc[0].sum(); r = hv.iloc[-1] / hv.iloc[0] - 1
    contrib[nm] = {k: {"w0": float(hv.iloc[0][k] / hv.iloc[0].sum()), "ret": float(r[k]), "contrib": float(c[k])} for k in hv.columns}
R = optimise("rebalance", cfg["est2"][0], cfg["est2"][1], cfg["sigma2"], cfg["picks2"])
cur = (h2.iloc[-1] / h2.iloc[-1].sum()).to_dict(); cRb, sRb, bRb = trade_cost(cur, R["w_complete"])
summ = {"formation": {k: F[k] for k in ["w_complete", "tangency", "complete", "y_risky", "unconstrained"]},
        "review": {"swaps": cfg["review_swaps"], "drift": {k: round(v, 4) for k, v in drift.items()}, "after": {k: round(v, 4) for k, v in w1.items()}, "cost_pct": cR * 100},
        "attribution": att, "contrib": contrib,
        "final_value_200m": {c: float(curves[c].iloc[-1] * 200) for c in curves},
        "rebalance_now": {k: R[k] for k in ["w_complete", "tangency", "complete", "y_risky", "unconstrained"]}, "rebalance_now_cost_pct": cRb * 100}
json.dump(summ, open(os.path.join(OUT, "v2_summary.json"), "w"), indent=1, default=float)
pd.set_option("display.width", 250)
print(P.T.round(2).to_string()); print(json.dumps({k: summ[k] for k in ["formation", "review", "attribution", "final_value_200m", "rebalance_now", "rebalance_now_cost_pct"]}, indent=1, default=float))
