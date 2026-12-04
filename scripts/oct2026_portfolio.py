"""Lecturer timeline: client invests for 2 years from 01/10/2026; the first 2 months (to 30/11/2026) are used to evaluate performance.
Step 3b: 3,500 random portfolios (Excel-style: w = RAND / sum RAND), keep the max-Sharpe portfolio on the simulated frontier.
Step 4: actual return, EAR, Sharpe, Treynor, Jensen (lecturer: EAR - [Rf + beta_p*(Rm-Rf)], beta_p = sum w*beta before 01/10),
Information ratio; each stock vs its own index group (VN30-Index for VN30 members, VN-Index otherwise).
usage: oct2026_portfolio.py <config.json>"""
import sys, os, json, numpy as np, pandas as pd
from scipy.optimize import minimize
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(B, "data"); O = os.path.join(B, "analysis")
cfg = json.load(open(sys.argv[1], encoding="utf-8"))
TK, RF, MRP, CAP = cfg["tickers"], cfg["rf"], cfg["mrp"], cfg["capital"]
VN30 = set(cfg["vn30"])
p = pd.read_csv(os.path.join(D, "prices_oct2026.csv"), index_col=0, parse_dates=True)
est = p.loc[cfg["est"][0]:cfg["est"][1], TK + ["VNINDEX", "VN30"]].ffill()
r = est.pct_change().dropna()
mu = (1 + r[TK].mean()) ** 252 - 1; cov = r[TK].cov() * 252; vol = np.sqrt(np.diag(cov))
beta_vni = {t: r[t].cov(r["VNINDEX"]) / r["VNINDEX"].var() for t in TK}
beta_grp = {t: r[t].cov(r["VN30" if t in VN30 else "VNINDEX"]) / r["VN30" if t in VN30 else "VNINDEX"].var() for t in TK}
# --- 3,500 random portfolios, Excel style
rng = np.random.default_rng(cfg["seed"]); U = rng.random((cfg["n_sim"], len(TK))); W = U / U.sum(axis=1, keepdims=True)
ret = W @ mu.values; sd = np.sqrt(np.einsum("ij,jk,ik->i", W, cov.values, W)); sh = (ret - RF) / sd
sim = pd.DataFrame(W, columns=[f"w_{t}" for t in TK]); sim["Return"] = ret; sim["Sigma"] = sd; sim["Sharpe"] = sh
# simulated frontier: highest return in each sigma bin, kept only if above the minimum-variance point
bins = pd.cut(sim.Sigma, 40); env = sim.loc[sim.groupby(bins, observed=True)["Return"].idxmax()].sort_values("Sigma")
env = env[env.Return >= sim.loc[sim.Sigma.idxmin(), "Return"]]
sim["On frontier"] = sim.index.isin(env.index)
CAPW = cfg.get("max_weight")  # optional client cap per stock (None = lecturer's unconstrained Excel method)
ok = sim[[f"w_{t}" for t in TK]].max(axis=1) <= CAPW if CAPW else pd.Series(True, index=sim.index)
sim["Within cap"] = ok
best = sim.loc[sim[ok].Sharpe.idxmax()]
w = pd.Series({t: best[f"w_{t}"] for t in TK})
# exact optimum for comparison (long-only)
res = minimize(lambda x: -((x @ mu.values - RF) / np.sqrt(x @ cov.values @ x)), np.repeat(1 / len(TK), len(TK)),
               bounds=[(0, CAPW or 1)] * len(TK), constraints=[{"type": "eq", "fun": lambda x: x.sum() - 1}], method="SLSQP")
w_opt = pd.Series(res.x, index=TK)
PB = cfg.get("port_bench", "VN-Index")  # client may ask for one benchmark (VN30-Index when every stock is a VN30 member)
beta_vn30 = {t: r[t].cov(r["VN30"]) / r["VN30"].var() for t in TK}
beta_p = float((w * pd.Series(beta_vni if PB == "VN-Index" else beta_vn30)).sum())
exp_capm = RF + beta_p * MRP
# --- buy on 01/10/2026 close, round to 100-share lots, hold to 30/11/2026
h = p.loc[cfg["start"]:cfg["end"], TK + ["VNINDEX", "VN30"]].ffill()
px0 = h.iloc[0] * 1000          # VNDirect prices are in thousand VND
LOT = cfg.get("lot", 1)  # HOSE allows odd lots (1-99 shares)
shares = {t: int((CAP * w[t]) // (px0[t] * LOT)) * LOT for t in TK}
cash = CAP - sum(shares[t] * px0[t] for t in TK)
val = sum(h[t] * 1000 * shares[t] for t in TK) + cash
port = pd.DataFrame({"Portfolio": val / val.iloc[0], "VN-Index": h["VNINDEX"] / h["VNINDEX"].iloc[0], "VN30-Index": h["VN30"] / h["VN30"].iloc[0]})
for t in TK: port[t] = h[t] / h[t].iloc[0]
dr = port.pct_change().dropna()
days = (h.index[-1] - h.index[0]).days
ear = lambda hpr: (1 + hpr) ** (365 / days) - 1
def metrics(col, bench):
    hpr = port[col].iloc[-1] - 1; hb = port[bench].iloc[-1] - 1
    s = dr[col].std() * np.sqrt(252); b = dr[col].cov(dr[bench]) / dr[bench].var()
    te = (dr[col] - dr[bench]).std() * np.sqrt(252)
    return {"HPR (%)": hpr * 100, "EAR (%)": ear(hpr) * 100, "Benchmark": bench, "Benchmark HPR (%)": hb * 100, "Benchmark EAR (%)": ear(hb) * 100,
            "Volatility (%/yr)": s * 100, "Beta (in period)": b, "Sharpe": (ear(hpr) - RF) / s, "Treynor (%)": (ear(hpr) - RF) / b * 100,
            "Information ratio": (ear(hpr) - ear(hb)) / te if te > 0 else None, "Tracking error (%/yr)": te * 100, "Max drawdown (%)": ((port[col] / port[col].cummax()) - 1).min() * 100}
perf = {"Portfolio": metrics("Portfolio", PB)}
perf["Portfolio"]["Jensen alpha, lecturer (%)"] = (ear(perf["Portfolio"]["HPR (%)"] / 100) - exp_capm) * 100
perf["Portfolio"]["Expected return CAPM (%)"] = exp_capm * 100
perf["Portfolio"]["Beta ex-ante (sum w*beta)"] = beta_p
bm = {"VN-Index": metrics("VN-Index", "VN-Index"), "VN30-Index": metrics("VN30-Index", "VN-Index")}
stocks = {t: {**metrics(t, "VN30-Index" if t in VN30 else "VN-Index"), "Group": "VN30" if t in VN30 else "VN-Index",
              "Weight target": w[t], "Shares": shares[t], "Buy price": px0[t], "End price": h[t].iloc[-1] * 1000,
              "Contribution (pp)": shares[t] * (h[t].iloc[-1] * 1000 - px0[t]) / CAP * 100} for t in TK}
out = {"config": cfg, "days": days, "trading_days": len(dr), "est_days": len(r), "mu": mu.to_dict(), "vol": dict(zip(TK, vol)),
       "beta_vni": beta_vni, "beta_vn30": beta_vn30, "beta_group": beta_grp, "port_bench": PB, "corr": r[TK].corr().round(3).to_dict(),
       "best_sim": {"weights": w.to_dict(), "Return": best.Return, "Sigma": best.Sigma, "Sharpe": best.Sharpe, "row": int(best.name)},
       "optimum": {"weights": w_opt.round(4).to_dict(), "Return": float(w_opt @ mu.values), "Sigma": float(np.sqrt(w_opt @ cov.values @ w_opt))},
       "min_var_sim": sim.loc[sim.Sigma.idxmin(), ["Return", "Sigma", "Sharpe"]].to_dict(),
       "beta_p": beta_p, "exp_capm": exp_capm, "shares": shares, "cash": cash, "start_value": CAP, "end_value": float(val.iloc[-1]),
       "perf": perf, "benchmarks": bm, "stocks": stocks}
tag = cfg.get("tag", "")
json.dump(out, open(os.path.join(O, f"oct_summary{tag}.json"), "w"), indent=1, default=float)
sim.round(6).to_csv(os.path.join(O, f"oct_simulation{tag}.csv"), index_label="Portfolio #")
port.to_csv(os.path.join(O, f"oct_value_curves{tag}.csv"))
pd.set_option("display.width", 220)
print("mu", (mu * 100).round(1).to_dict(), "\nvol", dict(zip(TK, (vol * 100).round(1))), "\nbeta", {k: round(v, 2) for k, v in beta_vni.items()})
print("best sim", w.round(3).to_dict(), round(best.Return * 100, 1), round(best.Sigma * 100, 1), round(best.Sharpe, 2))
print("optimum ", w_opt.round(3).to_dict(), "\nbeta_p", round(beta_p, 3), "CAPM exp", round(exp_capm * 100, 2))
print("shares", shares, "cash", round(cash), "end", round(val.iloc[-1]))
print(pd.DataFrame({**{k: v for k, v in perf.items()}, **bm}).round(3).to_string())
print(pd.DataFrame(stocks).T[["Group", "Weight target", "HPR (%)", "Benchmark HPR (%)", "Contribution (pp)", "Beta (in period)"]].round(3).to_string())
