"""Post-mortem: buy at 01/10/2026 close, compare with the latest price; split each stock's move into
market part (beta x its group index move, CAPM single-index) and stock-specific part; list the biggest daily moves.
Also check whether the screen worked across the top-200 universe (undervalued vs not, red-flag names)."""
import json, os, sys, numpy as np, pandas as pd
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(B, "data"); A = os.path.join(B, "analysis")
TAGX = sys.argv[1] if len(sys.argv) > 1 else ""
S = json.load(open(os.path.join(A, f"oct_summary{TAGX}.json")))
VN30 = set(S["config"]["vn30"]); TK = S["config"]["tickers"]
p = pd.read_csv(os.path.join(D, "prices_oct2026.csv"), index_col=0, parse_dates=True)
h = p.loc["2026-10-01":].ffill(); last = h.index[-1]
rows = []
for t in TK:
    idx = "VN30" if t in VN30 else "VNINDEX"
    b = S["beta_group"][t]; r_s = h[t].iloc[-1] / h[t].iloc[0] - 1; r_i = h[idx].iloc[-1] / h[idx].iloc[0] - 1
    r30 = h[t].loc[:"2026-11-30"].iloc[-1] / h[t].iloc[0] - 1
    rows.append({"Ticker": t, "Index": "VN30-Index" if idx == "VN30" else "VN-Index", "Weight (%)": S["best_sim"]["weights"][t] * 100,
                 "Buy 01/10 (VND)": h[t].iloc[0] * 1000, "30/11 (VND)": h[t].loc[:"2026-11-30"].iloc[-1] * 1000, f"Latest {last:%d/%m} (VND)": h[t].iloc[-1] * 1000,
                 "Return to 30/11 (%)": r30 * 100, "Return to latest (%)": r_s * 100, "Index return (%)": r_i * 100, "Beta (pre-01/10)": b,
                 "Market part (%)": b * r_i * 100, "Stock-specific part (%)": (r_s - b * r_i) * 100,
                 "Peak (VND)": h[t].max() * 1000, "Peak date": h[t].idxmax().strftime("%d/%m"), "Trough (VND)": h[t].min() * 1000, "Trough date": h[t].idxmin().strftime("%d/%m")})
T = pd.DataFrame(rows).set_index("Ticker")
T.round(2).to_csv(os.path.join(A, f"postmortem_stocks{TAGX}.csv"))
dr = h[TK + ["VNINDEX", "VN30"]].pct_change().dropna()
big = []
for t in TK:
    for d, v in dr[t].abs().nlargest(4).items():
        big.append({"Ticker": t, "Date": d.strftime("%d/%m/%Y"), "Stock (%)": dr.loc[d, t] * 100, "VN-Index (%)": dr.loc[d, "VNINDEX"] * 100})
BG = pd.DataFrame(big); BG.round(2).to_csv(os.path.join(A, f"postmortem_bigmoves{TAGX}.csv"), index=False)
# portfolio value to latest
sh = S["shares"]; val = sum(h[t] * 1000 * sh[t] for t in TK) + S["cash"]
# screen check over the top-200 universe at 30/09
s = pd.read_csv(os.path.join(A, "top200_screen_o2026.csv"), index_col=0); k = pd.read_csv(os.path.join(A, "pe_kg_o2026.csv"), index_col=0)
ret = (h.loc[:"2026-11-30"].iloc[-1] / h.iloc[0] - 1).reindex(s.index) * 100
g = pd.DataFrame({"ret": ret, "quality": k["Pass quality"], "under": k["Undervalued"] & k["Pass quality"]})
chk = {"All top-200 median (%)": g.ret.median(), "Pass quality + undervalued median (%)": g[g.under].ret.median(),
       "Others median (%)": g[~g.under].ret.median(), "n under": int(g.under.sum()), "n others": int((~g.under).sum())}
RED = ["PNJ", "VCG", "PC1", "DGC", "POW", "STB", "VIX", "CTS"]
red = (h.loc[:"2026-11-30"].iloc[-1] / h.iloc[0] - 1).reindex(RED) * 100
ALT = ["PVP", "PVT", "PLX", "DGW", "MBB", "VCB", "DCM", "FPT", "GAS", "VNM"]
alt = (h.loc[:"2026-11-30"].iloc[-1] / h.iloc[0] - 1).reindex(ALT) * 100
out = {"latest_date": last.strftime("%d/%m/%Y"), "portfolio_latest": float(val.iloc[-1]), "portfolio_3011": float(val.loc[:"2026-11-30"].iloc[-1]),
       "vni_latest_ret": float(h["VNINDEX"].iloc[-1] / h["VNINDEX"].iloc[0] - 1) * 100, "screen_check": chk,
       "red_flag_returns": red.round(2).to_dict(), "alternates_returns": alt.round(2).to_dict()}
json.dump(out, open(os.path.join(A, f"postmortem_summary{TAGX}.json"), "w"), indent=1, default=float)
pd.set_option("display.width", 250)
print(T.round(2).T.to_string()); print(BG.round(2).to_string()); print(json.dumps(out, indent=1, default=float))
