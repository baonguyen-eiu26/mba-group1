"""V4 (05/12/2026): sectors from macro factors -> quality + undervalued screen -> all 4-stock combinations -> lecturer's frontier point
(E(r) = client target 15%, minimum sigma). Data only up to 30/09/2026. Parameters from research/params_v4.json (all sourced).
usage: v4_select.py"""
import os, json, itertools, numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(B, "data"); O = os.path.join(B, "analysis")
P = json.load(open(os.path.join(B, "research", "params_v4.json"), encoding="utf-8"))
RF, MRP = P["rf"]["value"], P["mrp"]["value"]; C = P["constraints"]
TARGET, SMAX, WMAX, WMIN = C["target"], C["sigma_max"], C["max_weight"], C["min_weight"]
s = pd.read_csv(os.path.join(O, "top200_screen_v4.csv"), index_col=0)
k = pd.read_csv(os.path.join(O, "pe_kg_v4.csv"), index_col=0)
# 1) sectors chosen from macro factors (sources in research/macro_jun_sep2026.json)
SECT = {"Industrial Metals": "Steel & construction (public investment)", "Construction & Materials": "Steel & construction (public investment)",
        "General Retailers": "Retail (consumption & tourism)", "Electricity": "Power (industrial output & power demand)",
        "Industrial Transportation": "Ports & logistics (exports & FDI)"}
EXCL = C["excluded_stocks"]
t = s[s.Sector.isin(SECT)].copy(); t["Macro sector"] = t.Sector.map(SECT)
t = t.join(k[["Beta (3y vs VN-Index)", "Payout", "Normalised P/E vs own 5Y", "P/E vs own 5Y", "g sustainable (%)"]])
beta = t["Beta (3y vs VN-Index)"]
t["k (%)"] = (RF + beta * MRP) * 100
# 2) quality
q = pd.DataFrame(index=t.index)
q["EPS>0"] = t["P/E"] > 0; q["ROE>=10%"] = t["ROE (%)"] >= 10; q["Liquidity>=9bn"] = t["Value traded 20D (bn)"] >= C["liquidity_bn"]
q["D/E<=1.5"] = t["D/E"].isna() | (t["D/E"] <= 1.5); q["Not excluded"] = ~t.index.isin(list(EXCL))
t["Quality pass"] = q.all(axis=1); t["Quality failed"] = q.apply(lambda r: ", ".join(c for c, v in r.items() if not v), axis=1)
# 3) undervalued (Week 6: P = E/k + PVGO; lecturer: P/E high is fair only if k low and g high)
kk = t["k (%)"] / 100
t["No-growth P/E = 1/k"] = 1 / kk
t["PVGO share of price (%)"] = (1 - 1 / (kk * t["P/E"])) * 100
u = pd.DataFrame(index=t.index)
u["P/E < own 5Y avg"] = t["P/E vs own 5Y"] < 1
u["Normalised P/E < own 5Y avg"] = t["Normalised P/E vs own 5Y"] < 1
u["PVGO share <= 50%"] = t["PVGO share of price (%)"] <= 50
u["EPS growth > 0"] = t["EPS growth YoY (%)"] > 0
t["Undervalued"] = u.all(axis=1); t["Undervalued failed"] = u.apply(lambda r: ", ".join(c for c, v in r.items() if not v), axis=1)
t = t.join(u).join(q)
cand = t[t["Quality pass"] & t["Undervalued"]].index.tolist()
# 4) inputs: 3-year daily history to 30/09/2026
px = pd.read_csv(os.path.join(D, "prices_oct2026.csv"), index_col=0, parse_dates=True)
est = px.loc[P["dates"]["estimation"][0]:P["dates"]["estimation"][1]]
r = est[cand + ["VNINDEX"]].pct_change().dropna(how="all")
mu = (1 + r[cand].mean()) ** 252 - 1; cov = r[cand].cov() * 252; sd = np.sqrt(np.diag(cov))
t["Hist. return (%/yr)"] = (mu * 100).reindex(t.index); t["Hist. sigma (%/yr)"] = pd.Series(sd * 100, index=cand).reindex(t.index)
t["CAPM E(r) (%/yr)"] = t["k (%)"]

def solve(ix, target=None):
    m, S = mu[ix].values, cov.loc[ix, ix].values; n = len(ix)
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1}]
    if target is not None: cons.append({"type": "eq", "fun": lambda w: w @ m - target})
    obj = (lambda w: w @ S @ w)
    res = minimize(obj, np.full(n, 1 / n), bounds=[(WMIN, WMAX)] * n, constraints=cons, method="SLSQP", options={"ftol": 1e-12, "maxiter": 500})
    return res

rows = []
for comb in itertools.combinations(cand, 4):
    secs = t.loc[list(comb), "Macro sector"]
    if secs.nunique() < 3: continue                     # 4 stocks in 3-4 sectors (max 2 per sector)
    ix = list(comb); m = mu[ix].values
    # max attainable return under the weight bounds (greedy fill of the highest returns)
    order = np.argsort(-m); w = np.full(4, WMIN); left = 1 - 4 * WMIN
    for i in order: add = min(WMAX - WMIN, left); w[i] += add; left -= add
    emax = w @ m
    rec = {"Stocks": " ".join(ix), "Sectors": secs.nunique(), "Max E(r) (%)": emax * 100}
    if emax >= TARGET:
        res = solve(ix, TARGET)
        if res.success:
            w = res.x; sig = np.sqrt(w @ cov.loc[ix, ix].values @ w)
            rec.update({"Feasible 15%": True, "sigma at 15% (%)": sig * 100, "P(loss>15%) (%)": norm.cdf((-C["shortfall_loss"] - TARGET) / sig) * 100,
                        **{f"w_{s_}": round(x, 4) for s_, x in zip(ix, w)}})
    rows.append(rec)
R = pd.DataFrame(rows)
R["OK"] = R.get("Feasible 15%", False).fillna(False) & (R["sigma at 15% (%)"] < SMAX * 100) & (R["P(loss>15%) (%)"] <= C["shortfall_prob_max"] * 100)
R = R.sort_values(["OK", "sigma at 15% (%)"], ascending=[False, True])
R.round(3).to_csv(os.path.join(O, "v4_combos.csv"), index=False)
t.round(4).to_csv(os.path.join(O, "v4_screen.csv"))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
cols = ["Macro sector", "P/E", "P/E 5Y avg", "ROE (%)", "EPS growth YoY (%)", "k (%)", "PVGO share of price (%)", "Normalised P/E vs own 5Y", "Quality failed", "Undervalued failed"]
print("RF", RF, "MRP", MRP); print(t[t["Quality pass"]][cols].round(2).sort_values("Macro sector").to_string())
print("\ncandidates", cand); print(t.loc[cand, ["Macro sector", "Hist. return (%/yr)", "Hist. sigma (%/yr)", "CAPM E(r) (%/yr)"]].round(2).to_string())
print("\ncombos", len(R), "feasible", int(R.get("Feasible 15%", pd.Series(dtype=bool)).fillna(False).sum()), "OK", int(R.OK.sum()))
print(R.head(12).round(2).to_string())

# 5) 15% not attainable -> highest E(r) with sigma < 25% and P(loss>15%) <= 15% for every combination (agreed rule)
def max_ret(ix):
    m, S = mu[ix].values, cov.loc[ix, ix].values; n = len(ix)
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1},
            {"type": "ineq", "fun": lambda w: (SMAX - 1e-4) ** 2 - w @ S @ w},
            {"type": "ineq", "fun": lambda w: C["shortfall_prob_max"] - norm.cdf((-C["shortfall_loss"] - w @ m) / np.sqrt(w @ S @ w))}]
    best = None
    for x0 in [np.full(n, 1 / n)] + [np.eye(n)[i] * (WMAX - WMIN) * 0 + np.full(n, (1 - WMAX) / (n - 1)) + np.eye(n)[i] * (WMAX - (1 - WMAX) / (n - 1)) for i in range(n)]:
        res = minimize(lambda w: -(w @ m), x0, bounds=[(WMIN, WMAX)] * n, constraints=cons, method="SLSQP", options={"ftol": 1e-12, "maxiter": 500})
        if res.success and (best is None or -res.fun > -best.fun): best = res
    return best
rows = []
for comb in itertools.combinations(cand, 4):
    ix = list(comb)
    if t.loc[ix, "Macro sector"].nunique() < 3: continue
    b = max_ret(ix)
    if b is None: continue
    w = b.x; sig = np.sqrt(w @ cov.loc[ix, ix].values @ w)
    rows.append({"Stocks": " ".join(ix), "Max E(r) with sigma<25% (%)": -b.fun * 100, "sigma (%)": sig * 100, **{f"w_{a}": round(x, 4) for a, x in zip(ix, w)}})
M = pd.DataFrame(rows).sort_values("Max E(r) with sigma<25% (%)", ascending=False)
M.round(3).to_csv(os.path.join(O, "v4_maxret.csv"), index=False)
print("\nHighest E(r) within the risk limits, per combination"); print(M.round(2).to_string())
