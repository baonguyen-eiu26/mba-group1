"""V4 portfolio (revised 05/12/2026, Week 5 method only: 100% stocks, no deposit).
Formation 01/10/2026: frontier point with E(r) = 15% target and minimum sigma (weights 0-40%).
Review 02/11/2026 (client pregnancy): re-estimate with data to 30/10, move to the global minimum-variance point of the same stocks.
Evaluation to 30/11/2026: HPR, EAR, Sharpe, Treynor, Jensen (lecturer), IR vs VN-Index, contribution.
usage: v4_portfolio.py BMP NT2 MWG HPG"""
import sys, os, json, numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(B, "data"); O = os.path.join(B, "analysis")
P = json.load(open(os.path.join(B, "research", "params_v4.json"), encoding="utf-8"))
TK = sys.argv[1:]; n = len(TK)
RF, MRP = P["rf"]["value"], P["mrp"]["value"]; C = P["constraints"]; DT = P["dates"]
FEE, TAX = P["fees"]["broker_fee"], P["fees"]["sell_tax"]; CAP = 200_000_000
WMIN, WMAX, TARGET, SMAX = C["min_weight"], C["max_weight"], C["target"], C["sigma_max"]
px = pd.read_csv(os.path.join(D, "prices_oct2026.csv"), index_col=0, parse_dates=True)[TK + ["VNINDEX", "VN30"]].ffill()

def inputs(end):
    e = px.loc[pd.Timestamp(end) - pd.DateOffset(years=3) + pd.Timedelta(days=1):end]
    r = e.pct_change().dropna()
    mu = (1 + r[TK].mean()) ** 252 - 1                    # Week 5 Excel: (1 + AVERAGE)^252 - 1
    cov = r[TK].cov() * 252; beta = r[TK].apply(lambda s: s.cov(r["VNINDEX"]) / r["VNINDEX"].var())
    return e, r, mu, cov, beta
EQ = {"type": "eq", "fun": lambda w: w.sum() - 1}
def opt(f, cons):
    best = None
    starts = [np.full(n, 1 / n)] + [np.where(np.arange(n) == i, WMAX, (1 - WMAX) / (n - 1)) for i in range(n)]
    for s in starts:
        res = minimize(f, s, bounds=[(WMIN, WMAX)] * n, constraints=[EQ] + cons, method="SLSQP", options={"ftol": 1e-13, "maxiter": 1000})
        if res.success and (best is None or res.fun < best.fun): best = res
    return best.x
sig = lambda w, cov: float(np.sqrt(w @ cov.values @ w))
ploss = lambda e, s: float(norm.cdf((-C["shortfall_loss"] - e) / s))

# ---------------- formation (data to 30/09/2026)
e0, r0, mu0, cov0, beta0 = inputs(DT["estimation"][1])
w_main = opt(lambda w: w @ cov0.values @ w, [{"type": "eq", "fun": lambda w: w @ mu0.values - TARGET}])
s_main = sig(w_main, cov0)
w_minv = opt(lambda w: w @ cov0.values @ w, [])
w_maxe = opt(lambda w: -(w @ mu0.values), [{"type": "ineq", "fun": lambda w: (SMAX - 1e-4) ** 2 - w @ cov0.values @ w}])
# Week 5 style random portfolios: w = RAND / SUM(RAND), 2,000 draws (same count as the Excel sheet MonteCarlo)
rng = np.random.default_rng(520); U = rng.random((2000, n)); W = U / U.sum(axis=1, keepdims=True)
sim = pd.DataFrame(W, columns=[f"w_{t}" for t in TK]); sim["E(r)"] = W @ mu0.values
sim["sigma"] = np.sqrt(np.einsum("ij,jk,ik->i", W, cov0.values, W)); sim["Max weight <= 40%"] = (W <= WMAX).all(axis=1)
pick = sim[sim["Max weight <= 40%"] & (sim["E(r)"] >= TARGET)].sort_values("sigma").head(1)
lo, hi = float(w_minv @ mu0.values), float(w_maxe @ mu0.values)
hi_all = float(opt(lambda w: -(w @ mu0.values), []) @ mu0.values)
front = []
for tg in np.linspace(lo, hi_all - 1e-4, 25):
    w = opt(lambda w: w @ cov0.values @ w, [{"type": "eq", "fun": lambda w, tg=tg: w @ mu0.values - tg}])
    front.append({"E(r)": tg, "sigma": sig(w, cov0), **{f"w_{t}": x for t, x in zip(TK, w)}})
front = pd.DataFrame(front)
beta_p = float(w_main @ beta0.values)                       # lecturer: beta_p = sum w*beta before the start
form = {"weights": dict(zip(TK, w_main)), "E(r)": TARGET, "sigma": s_main, "P(loss>15%)": ploss(TARGET, s_main),
        "mu": mu0.to_dict(), "sigma_i": dict(zip(TK, np.sqrt(np.diag(cov0)))), "beta": beta0.to_dict(), "corr": r0[TK].corr().round(4).to_dict(),
        "beta_p": beta_p, "CAPM E(r) portfolio": RF + beta_p * MRP, "CAPM k": {t: RF + beta0[t] * MRP for t in TK},
        "min_var": {"weights": dict(zip(TK, w_minv)), "E(r)": lo, "sigma": sig(w_minv, cov0)},
        "max_E_within_limits": {"weights": dict(zip(TK, w_maxe)), "E(r)": hi, "sigma": sig(w_maxe, cov0)},
        "sim_pick": pick.iloc[0].to_dict() if len(pick) else None, "sim_within_cap": int(sim["Max weight <= 40%"].sum()), "est_days": len(r0)}

# ---------------- review 02/11/2026 (data to 30/10/2026): same stocks, global minimum-variance point
e1, r1, mu1, cov1, beta1 = inputs(DT["review_data"])
w_rev = opt(lambda w: w @ cov1.values @ w, [])
E_rev, s_rev = float(w_rev @ mu1.values), sig(w_rev, cov1)
rev = {"rule": C["review_rule"], "mu": mu1.to_dict(), "sigma_i": dict(zip(TK, np.sqrt(np.diag(cov1)))), "beta": beta1.to_dict(),
       "weights": dict(zip(TK, w_rev)), "E(r)": E_rev, "sigma": s_rev, "P(loss>15%)": ploss(E_rev, s_rev),
       "old weights re-estimated": {"E(r)": float(w_main @ mu1.values), "sigma": sig(w_main, cov1)},
       "new target (rounded down to 0.5%)": float(np.floor(E_rev * 200) / 200)}

# ---------------- holding simulation 01/10 -> 30/11 (buy at 01/10 close, review trade at 02/11 close; leftover cash idle)
h = px.loc[DT["invest"]:DT["end"]]; dates = h.index; rev_day = dates[dates >= DT["review"]][0]
def simulate(w0, w_new):
    p0 = h.iloc[0][TK].values * 1000
    sh = np.floor(CAP * np.asarray(w0) / (1 + FEE) / p0)
    cost = float(sh @ p0); fees = cost * FEE; cash = CAP - cost - fees; rows, ev = [], []
    for d in dates:
        pr = h.loc[d, TK].values * 1000
        if w_new is not None and d == rev_day:
            total = float(sh @ pr) + cash
            tgt = np.floor(total * np.asarray(w_new) / pr / (1 + FEE)); delta = tgt - sh
            sells = float((np.clip(-delta, 0, None) * pr).sum()); buys = float((np.clip(delta, 0, None) * pr).sum())
            tc = sells * (FEE + TAX) + buys * FEE; cash += sells - buys - tc; sh = tgt; fees += tc
            ev.append({"date": str(d.date()), "sold value": sells, "bought value": buys, "costs": tc, "shares after": dict(zip(TK, sh.tolist()))})
        rows.append({"date": d, "Equity": float(sh @ pr), "Cash": cash, "Total": float(sh @ pr) + cash, **{f"sh_{t}": s for t, s in zip(TK, sh)}})
    return pd.DataFrame(rows).set_index("date"), fees, ev
main, fees_m, ev_m = simulate(w_main, w_rev)
nore, fees_n, _ = simulate(w_main, None)

days = (dates[-1] - dates[0]).days
EAR = lambda hpr: (1 + hpr) ** (365 / days) - 1
vni = h["VNINDEX"] / h["VNINDEX"].iloc[0]
def perf(v, beta_ex, base=None):
    # HPR measured from the capital actually invested (base = VND 200 m, so the buy fee is included); daily returns are close-to-close
    hpr = v.iloc[-1] / (base if base else v.iloc[0]) - 1
    v = v / v.iloc[0]; d = v.pct_change().dropna(); m = vni.pct_change().dropna()
    s = d.std() * np.sqrt(252); b = d.cov(m) / m.var(); ear = EAR(hpr); te = (d - m).std() * np.sqrt(252)
    return {"HPR (%)": hpr * 100, "EAR (%)": ear * 100, "Volatility (%/yr)": s * 100, "Beta (realised)": b,
            "Sharpe": (ear - RF) / s, "Treynor (%)": (ear - RF) / b * 100,
            "Jensen alpha, lecturer (%)": (ear - (RF + beta_ex * MRP)) * 100 if beta_ex is not None else None,
            "Information ratio vs VN-Index": (ear - EAR(vni.iloc[-1] - 1)) / te if te > 1e-12 else None, "Max drawdown (%)": ((v / v.cummax()) - 1).min() * 100}
vn30 = h["VN30"] / h["VN30"].iloc[0]
res = {"Portfolio (with review)": perf(main.Total, beta_p, CAP), "No review (counterfactual)": perf(nore.Total, beta_p, CAP), "VN-Index": perf(vni, None), "VN30": perf(vn30, None)}
stocks = {}
for t in TK:
    s_ = main[f"sh_{t}"]; pr = h[t] * 1000
    stocks[t] = {"HPR (%)": (h[t].iloc[-1] / h[t].iloc[0] - 1) * 100, "Oct (01/10-02/11) (%)": (h.loc[rev_day, t] / h[t].iloc[0] - 1) * 100,
                 "Nov (02/11-30/11) (%)": (h[t].iloc[-1] / h.loc[rev_day, t] - 1) * 100,
                 "Contribution (VND)": float((s_.shift(1).fillna(s_.iloc[0]) * pr.diff().fillna(0)).sum())}
attr = {"Portfolio HPR (%)": res["Portfolio (with review)"]["HPR (%)"], "VN-Index HPR (%)": res["VN-Index"]["HPR (%)"],
        "Excess vs VN-Index (pp)": res["Portfolio (with review)"]["HPR (%)"] - res["VN-Index"]["HPR (%)"],
        "Review effect (pp) = with review - no review": res["Portfolio (with review)"]["HPR (%)"] - res["No review (counterfactual)"]["HPR (%)"],
        "Fees and taxes (VND)": fees_m}
out = {"tickers": TK, "params": {"rf": RF, "mrp": MRP, "fee": FEE, "tax": TAX}, "formation": form, "review": rev, "trades": ev_m,
       "fees": {"with review": fees_m, "no review": fees_n}, "end value": {"with review": float(main.Total.iloc[-1]), "no review": float(nore.Total.iloc[-1])},
       "days": days, "review_day": str(rev_day.date()), "performance": res, "stocks": stocks, "attribution": attr}
json.dump(out, open(os.path.join(O, "v4_summary.json"), "w"), indent=1, default=float)
sim.round(6).to_csv(os.path.join(O, "v4_simulation.csv"), index_label="Portfolio #"); front.round(6).to_csv(os.path.join(O, "v4_frontier.csv"), index=False)
pd.DataFrame({"Portfolio (with review)": main.Total, "No review": nore.Total, "VN-Index (scaled)": vni * CAP}).to_csv(os.path.join(O, "v4_value_curves.csv"))
main.to_csv(os.path.join(O, "v4_holdings_main.csv"))
pd.set_option("display.width", 220)
r2 = lambda d: {k: round(v * 100, 2) for k, v in d.items()}
print("mu", r2(mu0.to_dict()), "\nsigma", r2(form["sigma_i"]), "\nbeta", {k: round(v, 3) for k, v in beta0.items()})
print("MAIN w", r2(form["weights"]), "sigma", round(s_main * 100, 2), "P(loss)", round(form["P(loss>15%)"] * 100, 2), "beta_p", round(beta_p, 3), "CAPM", round(form["CAPM E(r) portfolio"] * 100, 2))
print("minvar", r2(form["min_var"]["weights"]), round(lo * 100, 2), round(form["min_var"]["sigma"] * 100, 2), "| maxE", round(hi * 100, 2), r2(form["max_E_within_limits"]["weights"]))
print("sim pick", {k: round(v, 4) for k, v in (form["sim_pick"] or {}).items() if k != "Max weight <= 40%"})
print("REVIEW mu", r2(rev["mu"]), "\n GMV w", r2(rev["weights"]), "E", round(E_rev * 100, 2), "s", round(s_rev * 100, 2), "P", round(rev["P(loss>15%)"] * 100, 2), "old w now", r2(rev["old weights re-estimated"]))
print("end", {k: round(v) for k, v in out["end value"].items()}, "fees", {k: round(v) for k, v in out["fees"].items()}, "trades", ev_m)
print(pd.DataFrame(res).round(3).to_string()); print(pd.DataFrame(stocks).round(2).to_string()); print({k: round(v, 3) for k, v in attr.items()})
