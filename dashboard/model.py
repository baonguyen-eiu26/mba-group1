"""Portfolio model behind the dashboard (same method as the report and the Excel workbook).

Formation 01/10/2026: point on the efficient frontier with E(r) = target and minimum sigma (weights 0..max_weight).
Review 02/11/2026: re-estimate with data to 30/10/2026 and apply the scenario's review rule.
Evaluation to 30/11/2026: whole shares, 0.15% fee per side, 0.1% tax on sales, leftover cash earns 0%.
"""
from __future__ import annotations
import copy
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm

HERE = Path(__file__).parent
CAP = 200_000_000
FEE, TAX = 0.0015, 0.001
LOSS = 0.15                       # shortfall: loss of more than 15% in one year
DATES = {"est_end": "2026-09-30", "invest": "2026-10-01", "review_data": "2026-10-30",
         "review": "2026-11-02", "end": "2026-11-30"}

BASE = {  # the submitted case; every scenario starts from these values
    "stocks": ["BMP", "NT2", "MWG", "HPG"], "target": 0.15, "sigma_max": 0.25, "max_weight": 0.40,
    "ploss_max": 0.15, "rf": 0.0455, "mrp": 0.0372, "er_method": "hist", "mu_shift": {}, "vol_mult": 1.0,
    "corr_add": 0.0, "review_rule": "gmv", "price_shock": [],
    "capital": CAP, "cash_flows": [], "liquidate_date": None, "withdraw_mode": "prorata", "reserve": 0.0,
}


def load_prices() -> pd.DataFrame:
    return pd.read_csv(HERE / "data" / "prices.csv", index_col=0, parse_dates=True).ffill()


def merge(scn: dict) -> dict:
    p = copy.deepcopy(BASE)
    for k, v in scn.items():
        if k in p:
            p[k] = v
    return p


def apply_shocks(px: pd.DataFrame, shocks: list) -> pd.DataFrame:
    """Hypothetical event: the stock's price jumps by pct on `date` and stays shifted afterwards."""
    px = px.copy()
    for s in shocks or []:
        if s["ticker"] in px:
            px.loc[pd.Timestamp(s["date"]):, s["ticker"]] *= 1 + s["pct"]
    return px


def inputs(px, tk, end, p):
    e = px.loc[pd.Timestamp(end) - pd.DateOffset(years=3) + pd.Timedelta(days=1):end]
    r = e.pct_change().dropna()
    beta = r[tk].apply(lambda s: s.cov(r["VNINDEX"]) / r["VNINDEX"].var())
    hist = (1 + r[tk].mean()) ** 252 - 1                       # Week 5: (1 + AVERAGE)^252 - 1
    capm = p["rf"] + beta * p["mrp"]
    mu = {"hist": hist, "capm": capm, "blend": 0.5 * hist + 0.5 * capm}[p["er_method"]].copy()
    for t, d in (p["mu_shift"] or {}).items():
        if t in mu:
            mu[t] += d
    sd = r[tk].std() * np.sqrt(252) * p["vol_mult"]
    corr = r[tk].corr().values
    if p["corr_add"]:
        corr = corr + p["corr_add"] * (1 - corr)                  # push every correlation towards 1
    cov = pd.DataFrame(np.outer(sd, sd) * corr, index=tk, columns=tk)
    return {"mu": mu, "cov": cov, "sd": sd, "beta": beta, "hist": hist, "capm": capm, "n": len(r),
            "corr": pd.DataFrame(corr, index=tk, columns=tk)}


def _opt(f, n, wmax, cons):
    best = None
    starts = [np.full(n, 1 / n)] + [np.where(np.arange(n) == i, min(wmax, 1.0), (1 - min(wmax, 1.0)) / max(n - 1, 1)) for i in range(n)]
    for s in starts:
        res = minimize(f, s, bounds=[(0, wmax)] * n, constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}] + cons,
                       method="SLSQP", options={"ftol": 1e-13, "maxiter": 1000})
        if res.success and (best is None or res.fun < best.fun):
            best = res
    return None if best is None else best.x


def sigma(w, cov):
    return float(np.sqrt(w @ cov.values @ w))


def ploss(e, s):
    return float(norm.cdf((-LOSS - e) / s))


def choose(inp, p, rule="target"):
    """Return weights and a note. rule: 'target' (E = target, min sigma, IPS fallback) or 'gmv'."""
    mu, cov, n, wmax = inp["mu"].values, inp["cov"], len(inp["mu"]), p["max_weight"]
    if n * wmax < 1 - 1e-9:
        return None, "Không khả thi: số mã × tỷ trọng tối đa < 100%."
    var = lambda w: w @ cov.values @ w
    gmv = _opt(var, n, wmax, [])
    if rule == "gmv":
        return gmv, "Danh mục phương sai nhỏ nhất (GMV) của các mã đang giữ."
    smax, z = p["sigma_max"], norm.ppf(p["ploss_max"])
    limits = [{"type": "ineq", "fun": lambda w: (smax - 1e-4) ** 2 - var(w)},              # sigma < limit
              {"type": "ineq", "fun": lambda w: w @ mu + LOSS + z * np.sqrt(var(w)) - 1e-6}]  # P(loss>15%) <= limit
    lim_txt = f"σ < {smax:.0%} và P(lỗ>15%) ≤ {p['ploss_max']:.0%}"
    if p["target"] < float(gmv @ mu):
        w = gmv; note = "Mục tiêu thấp hơn E(r) của GMV: dùng GMV (điểm hiệu quả có σ thấp nhất)."
    else:
        w = _opt(var, n, wmax, [{"type": "eq", "fun": lambda w: w @ mu - p["target"]}])
        note = f"Điểm trên đường biên: E(r) = {p['target']:.1%}, σ thấp nhất."
    if w is not None and sigma(w, cov) < smax and ploss(float(w @ mu), sigma(w, cov)) <= p["ploss_max"] + 1e-6:
        return w, note
    maxe = _opt(lambda w: -(w @ mu), n, wmax, limits)
    if maxe is None:
        return gmv, f"Không danh mục nào thoả {lim_txt}: dùng GMV (rủi ro thấp nhất có thể)."
    return maxe, (f"Không đạt được E(r) {p['target']:.1%} với {lim_txt}. "
                  f"Theo IPS: lấy E(r) cao nhất trong giới hạn ({float(maxe @ mu):.1%}).")


def frontier(inp, p, npts=25):
    mu, cov, n, wmax = inp["mu"].values, inp["cov"], len(inp["mu"]), p["max_weight"]
    var = lambda w: w @ cov.values @ w
    gmv = _opt(var, n, wmax, [])
    top = _opt(lambda w: -(w @ mu), n, wmax, [])
    if gmv is None or top is None:
        return pd.DataFrame(columns=["E(r)", "sigma"])
    rows = []
    for tg in np.linspace(float(gmv @ mu), float(top @ mu) - 1e-4, npts):
        w = _opt(var, n, wmax, [{"type": "eq", "fun": lambda w, tg=tg: w @ mu - tg}])
        if w is not None:
            rows.append({"E(r)": tg, "sigma": sigma(w, cov)})
    return pd.DataFrame(rows)


def random_cloud(inp, k=2000, seed=520):
    n = len(inp["mu"]); U = np.random.default_rng(seed).random((k, n)); W = U / U.sum(axis=1, keepdims=True)
    return pd.DataFrame({"E(r)": W @ inp["mu"].values,
                         "sigma": np.sqrt(np.einsum("ij,jk,ik->i", W, inp["cov"].values, W)),
                         "max_w": W.max(axis=1)})


def simulate(h, tk, w0, w_new, rev_day, cap=CAP, flows=None, liquidate=False, reserve=0.0, mode="prorata"):
    """flows: {date: amount} (+ client adds cash, - client withdraws). liquidate: sell everything on the last day.
    reserve: cash set aside at the review (not reinvested). mode for withdrawals: 'prorata' (sell every stock in
    proportion), 'smart' (sell the stocks above their target weight first), 'all' (sell everything, keep the rest in cash)."""
    flows = flows or {}
    p0 = h.iloc[0][tk].values * 1000
    sh = np.floor(cap * np.asarray(w0) / (1 + FEE) / p0)
    cost = float(sh @ p0); fees = cost * FEE; cash = cap - cost - fees; rows, trade = [], None
    w_cur = np.asarray(w0)
    for d in h.index:
        pr = h.loc[d, tk].values * 1000
        amt = float(flows.get(d, 0.0))
        if amt > 0:
            cash += amt
        if d == rev_day and (w_new is not None or reserve > 0):   # review: re-weight (new cash in, reserve kept aside)
            w_cur = np.asarray(w_new) if w_new is not None else w_cur
            total = float(sh @ pr) + cash - reserve
            tgt = np.floor(total * w_cur / pr / (1 + FEE)); delta = tgt - sh
            sells = float((np.clip(-delta, 0, None) * pr).sum()); buys = float((np.clip(delta, 0, None) * pr).sum())
            tc = sells * (FEE + TAX) + buys * FEE; cash += sells - buys - tc; sh = tgt; fees += tc
            trade = {"sold": sells, "bought": buys, "costs": tc}
        elif amt > 0:                                    # new cash on another day: buy at the current weights
            add = np.floor(amt * w_cur / pr / (1 + FEE)); b = float(add @ pr)
            cash -= b * (1 + FEE); fees += b * FEE; sh = sh + add
        if amt < 0 and mode == "all":                    # sell everything, client takes what is needed
            sv = float(sh @ pr); tc = sv * (FEE + TAX); cash += sv - tc; fees += tc; sh = sh * 0
        elif amt < 0 and mode == "smart" and -amt > cash:  # sell what is above the target weights first
            after = float(sh @ pr) + cash + amt
            sell = np.clip(sh - np.floor(max(after, 0.0) * w_cur / pr), 0, None)
            sv = float(sell @ pr); tc = sv * (FEE + TAX); cash += sv - tc; fees += tc; sh = sh - sell
        if amt < 0:                                      # withdrawal: use idle cash first, then sell pro rata
            need = -amt - max(cash, 0.0)
            if need > 0:
                val = float(sh @ pr)
                frac = min(1.0, need / (val * (1 - FEE - TAX)))
                sell = np.minimum(sh, np.ceil(sh * frac)); sv = float(sell @ pr); tc = sv * (FEE + TAX)
                cash += sv - tc; fees += tc; sh = sh - sell
            cash -= -amt
        if liquidate and d == h.index[-1]:
            sv = float(sh @ pr); tc = sv * (FEE + TAX); cash += sv - tc; fees += tc; sh = sh * 0
        rows.append({"date": d, "Total": float(sh @ pr) + cash, "Flow": amt, "Cash": cash,
                     **{f"sh_{t}": s for t, s in zip(tk, sh)}})
    df = pd.DataFrame(rows).set_index("date")
    # time-weighted index (removes the effect of client cash flows), first value after the initial buying fees
    r = (df.Total - df.Flow) / df.Total.shift(1) - 1
    r.iloc[0] = df.Total.iloc[0] / cap - 1
    df["TWR"] = (1 + r).cumprod()
    return df, fees, trade


def perf(v, vni, rf, days, base=None, beta_ex=None, mrp=None):
    ear_f = lambda x: (1 + x) ** (365 / days) - 1
    hpr = v.iloc[-1] / (base if base else v.iloc[0]) - 1
    v = v / v.iloc[0]; d = v.pct_change().dropna(); m = vni.pct_change().dropna()
    s = d.std() * np.sqrt(252); b = d.cov(m) / m.var(); ear = ear_f(hpr); te = (d - m).std() * np.sqrt(252)
    return {"HPR": hpr, "EAR": ear, "Vol": s, "Beta": b, "Sharpe": (ear - rf) / s,
            "Treynor": (ear - rf) / (b if beta_ex is None else beta_ex),     # portfolio: ex-ante beta (as Jensen); indices: regression beta
            "Jensen": None if beta_ex is None else ear - (rf + beta_ex * mrp),
            "IR": (ear - ear_f(vni.iloc[-1] - 1)) / te if te > 1e-12 else None,
            "MDD": float(((v / v.cummax()) - 1).min())}


def run(scn: dict, px_all: pd.DataFrame | None = None, with_frontier=True) -> dict:
    p = merge(scn)
    tk = list(p["stocks"])
    px = apply_shocks(px_all if px_all is not None else load_prices(), p["price_shock"])
    px = px[tk + ["VNINDEX", "VN30"]]
    out = {"params": p, "tickers": tk}
    # formation
    i0 = inputs(px, tk, DATES["est_end"], p)
    w0, note0 = choose(i0, p, "target")
    if w0 is None:
        out["error"] = note0
        return out
    e0, s0 = float(w0 @ i0["mu"].values), sigma(w0, i0["cov"])
    beta_p = float(w0 @ i0["beta"].values)
    out["formation"] = {"w": dict(zip(tk, w0)), "E": e0, "sigma": s0, "P": ploss(e0, s0), "beta_p": beta_p,
                        "capm_p": p["rf"] + beta_p * p["mrp"], "note": note0, "inputs": i0}
    if with_frontier:
        out["frontier"] = frontier(i0, p); out["cloud"] = random_cloud(i0)
        gmv = _opt(lambda w: w @ i0["cov"].values @ w, len(tk), p["max_weight"], [])
        out["gmv"] = {"E": float(gmv @ i0["mu"].values), "sigma": sigma(gmv, i0["cov"])}
    # review
    i1 = inputs(px, tk, DATES["review_data"], p)
    if p["review_rule"] == "none":
        w1, note1 = None, "Không review: giữ nguyên số cổ phiếu ban đầu."
    else:
        w1, note1 = choose(i1, p, "gmv" if p["review_rule"] == "gmv" else "target")
    rev = {"rule": p["review_rule"], "note": note1, "old_E": float(w0 @ i1["mu"].values), "old_sigma": sigma(w0, i1["cov"])}
    if w1 is not None:
        e1, s1 = float(w1 @ i1["mu"].values), sigma(w1, i1["cov"])
        rev.update({"w": dict(zip(tk, w1)), "E": e1, "sigma": s1, "P": ploss(e1, s1), "beta_p": float(w1 @ i1["beta"].values)})
    out["review"] = rev
    # holding and performance
    end = p["liquidate_date"] or DATES["end"]
    h = px.loc[DATES["invest"]:end]
    rev_day = h.index[h.index >= DATES["review"]]
    rev_day = rev_day[0] if len(rev_day) else None
    if rev_day is None:
        w1 = None; out["review"] = {"rule": "none", "note": "Đã bán toàn bộ trước ngày review."}
    flows = {}
    for fl in p["cash_flows"] or []:
        d = h.index[h.index >= pd.Timestamp(fl["date"])]
        if len(d):
            flows[d[0]] = flows.get(d[0], 0.0) + fl["amount"]
    cap, liq = p["capital"], bool(p["liquidate_date"])
    kw = {"reserve": float(p["reserve"] or 0), "mode": p["withdraw_mode"]}
    main, fees, trade = simulate(h, tk, w0, w1, rev_day, cap, flows, liq, **kw)
    hold, fees_h, _ = simulate(h, tk, w0, None, rev_day, cap, flows, liq, **kw)
    days = (h.index[-1] - h.index[0]).days
    vni, vn30 = h["VNINDEX"] / h["VNINDEX"].iloc[0], h["VN30"] / h["VN30"].iloc[0]
    out["perf"] = {"Danh mục": perf(main.TWR * cap, vni, p["rf"], days, cap, beta_p, p["mrp"]),
                   "Không review": perf(hold.TWR * cap, vni, p["rf"], days, cap, beta_p, p["mrp"]),
                   "VN-Index": perf(vni, vni, p["rf"], days), "VN30": perf(vn30, vni, p["rf"], days)}
    contrib = {}
    for t in tk:
        s_, pr = main[f"sh_{t}"], h[t] * 1000
        contrib[t] = {"HPR": h[t].iloc[-1] / h[t].iloc[0] - 1,
                      "Đóng góp (VND)": float((s_.shift(1).fillna(s_.iloc[0]) * pr.diff().fillna(0)).sum())}
    pf = out["perf"]["Danh mục"]; rm = out["perf"]["VN-Index"]["HPR"]
    out["attribution"] = {"contrib": contrib, "fees": fees, "trade": trade,
                          "market_part": pf["Beta"] * rm, "specific_part": pf["HPR"] - pf["Beta"] * rm,
                          "excess": pf["HPR"] - rm, "review_effect": pf["HPR"] - out["perf"]["Không review"]["HPR"]}
    out["curves"] = pd.DataFrame({"Danh mục": main.TWR - 1, "Không review": hold.TWR - 1,
                                  "VN-Index": vni - 1, "VN30": vn30 - 1})
    out["end_value"] = float(main.Total.iloc[-1]); out["days"] = days; out["rev_day"] = rev_day
    out["money"] = {"capital": cap, "added": sum(v for v in flows.values() if v > 0),
                    "withdrawn": -sum(v for v in flows.values() if v < 0), "end": out["end_value"],
                    "profit": out["end_value"] - cap - sum(flows.values()), "end_date": h.index[-1], "liquidated": liq,
                    "value": main.Total}
    # IPS checks at formation
    out["checks"] = [("E(r) đạt mục tiêu", f"{e0:.1%} vs {p['target']:.0%}", e0 >= p["target"] - 1e-6),
                     ("σ dưới giới hạn", f"{s0:.1%} vs < {p['sigma_max']:.0%}", s0 < p["sigma_max"]),
                     ("P(lỗ > 15%/năm)", f"{ploss(e0, s0):.1%} vs ≤ {p['ploss_max']:.0%}", ploss(e0, s0) <= p["ploss_max"]),
                     ("Tỷ trọng mỗi mã", f"tối đa {max(w0):.1%} vs ≤ {p['max_weight']:.0%}", max(w0) <= p["max_weight"] + 1e-6)]
    return out


# ---------------- event: the client needs money earlier than planned ----------------
EVENT_OPTIONS = {
    "A": ("A. Bán toàn bộ danh mục khi cần tiền", {"withdraw_mode": "all"}),
    "B": ("B. Bán đều các mã, vừa đủ số tiền cần", {"withdraw_mode": "prorata"}),
    "C": ("C. Bán mã đang vượt tỷ trọng mục tiêu (vừa rút vừa tái cân bằng)", {"withdraw_mode": "smart"}),
    "D": ("D. Lập quỹ dự phòng ngay khi biết tin (review 02/11)", {"withdraw_mode": "prorata", "reserve": True}),
}


def event_scn(scn, opt, amount, date):
    s = dict(scn); o = EVENT_OPTIONS[opt][1]
    s.update({"cash_flows": list(scn.get("cash_flows", [])) + [{"date": str(date), "amount": -float(amount)}],
              "withdraw_mode": o["withdraw_mode"], "reserve": float(amount) if o.get("reserve") else 0.0})
    return s


def event_compare(scn, amount, px_all=None):
    """Run every handling option for every possible need date after the review; wealth left on the last day."""
    p = merge(scn); R = run(scn, px_all, with_frontier=False)
    tk = R["tickers"]; w0 = np.array([R["formation"]["w"][t] for t in tk])
    w1 = np.array([R["review"]["w"][t] for t in tk]) if R["review"].get("w") else None
    px = apply_shocks(px_all if px_all is not None else load_prices(), p["price_shock"])
    h = px.loc[DATES["invest"]:DATES["end"]]; rev_day = R["rev_day"]
    base_flows = {}
    for fl in p["cash_flows"] or []:
        d = h.index[h.index >= pd.Timestamp(fl["date"])]
        if len(d): base_flows[d[0]] = base_flows.get(d[0], 0.0) + fl["amount"]
    rows = []
    for d in h.index[h.index > rev_day]:
        for k, (name, o) in EVENT_OPTIONS.items():
            fl = dict(base_flows); fl[d] = fl.get(d, 0.0) - amount
            df, fees, _ = simulate(h, tk, w0, w1, rev_day, p["capital"], fl, False,
                                   float(amount) if o.get("reserve") else 0.0, o["withdraw_mode"])
            rows.append({"Ngày cần tiền": d, "opt": k, "Phương án": name, "Tài sản còn lại": float(df.Total.iloc[-1]),
                         "Phí + thuế": fees, "Tiền mặt nhàn rỗi cuối kỳ": float(df.Cash.iloc[-1])})
    return pd.DataFrame(rows)


def event_rank(cmp):
    g = cmp.groupby(["opt", "Phương án"]).agg(**{"Xấu nhất": ("Tài sản còn lại", "min"), "Trung bình": ("Tài sản còn lại", "mean"),
                                                 "Tốt nhất": ("Tài sản còn lại", "max"), "Phí TB": ("Phí + thuế", "mean")}).reset_index()
    g["Chênh lệch tốt–xấu"] = g["Tốt nhất"] - g["Xấu nhất"]
    # client's ability to bear risk has fallen: maximise the worst case, then the average
    return g.sort_values(["Xấu nhất", "Trung bình"], ascending=False).reset_index(drop=True)


# ---------------- stress test (lecturer: 1–2 inputs, Base/Best/Worst, frontier redrawn) ----------------
def stress_scn(cfg: dict, case: str, vals: dict | None = None) -> dict:
    """Scenario overrides for one stress case; vals = {variable id: value in the variable's unit} (sliders)."""
    s = copy.deepcopy(cfg["scenarios"][case].get("overrides", {}))
    for v in cfg["variables"]:
        x = (vals or {}).get(v["id"], v["values"][case]) * v.get("scale", 1)
        if v["param"].startswith("mu_shift."):
            s["mu_shift"] = {**s.get("mu_shift", {}), v["param"].split(".", 1)[1]: x}
        else:
            s[v["param"]] = x
    return s
