"""P/E analysis with the Week 6 / lecturer formula  P/E = payout * (1 + g) / (k - g).
k   = Rf + beta * (Rm - Rf), beta from 3y daily returns vs VN-Index up to the decision date, Rm - Rf = Damodaran CRP (lecturer: 3.9%)
g*  = growth the market is pricing in, solved from the actual P/E:  g* = (k*PE - d) / (PE + d)
g_f = sustainable growth the company can fund = (1 - payout) * ROE   (checked later against real projects in the news)
Undervalued if g* < g_f (market prices in less growth than the company can deliver) and P/E below its own 5-year average.
usage: pe_kg.py <price_date> <fs_date> <tag> <rf> <mrp>"""
import sys, os, numpy as np, pandas as pd
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(B, "data"); O = os.path.join(B, "analysis")
PD, FD, TAG, RF, MRP = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
s = pd.read_csv(os.path.join(O, f"top200_screen_{TAG}.csv"), index_col=0)
x = pd.concat([pd.read_csv(os.path.join(D, f)) for f in ["ratios_hose_long.csv", "ratios_oct2026_long.csv"] if os.path.exists(os.path.join(D, f))])
q = x[x.date == FD].pivot_table(index="ticker", columns="code", values="value", aggfunc="first").reindex(s.index)
p = pd.read_csv(os.path.join(D, "prices_oct2026.csv"), index_col=0, parse_dates=True).loc[:PD]
r = p.loc[pd.Timestamp(PD) - pd.DateOffset(years=3):].pct_change()
mk = r["VNINDEX"]
beta = {t: r[t].cov(mk) / mk.var() for t in s.index if t in r and r[t].notna().sum() > 250}
t = pd.DataFrame(index=s.index)
t["Sector"] = s.Sector; t["P/E"] = s["P/E"]; t["P/E 5Y avg"] = s["P/E 5Y avg"]; t["ROE (%)"] = s["ROE (%)"]
t["EPS growth YoY (%)"] = s["EPS growth YoY (%)"]; t["Pass quality"] = ~s.Failed.fillna("").str.contains("EPS>0|ROE|Liquidity|NPL|D/E")
t["Beta (3y vs VN-Index)"] = pd.Series(beta)
# payout: reported trailing payout, else dividend yield x P/E (cash dividends), floor 5% so the formula stays defined
dy_pe = (s["Div. yield (%)"] / 100 * s["P/E"]).where(s["P/E"] > 0)
t["Payout"] = pd.concat([q["DIVIDEND_PAYOUT_TR"].clip(0, 1), dy_pe.clip(0, 1)], axis=1).max(axis=1).fillna(0).clip(lower=0.05)
t["k (%)"] = (RF + t["Beta (3y vs VN-Index)"] * MRP) * 100
k = t["k (%)"] / 100; pe = t["P/E"]; d = t["Payout"]
t["g priced in (%)"] = ((k * pe - d) / (pe + d) * 100).where(pe > 0)
t["g sustainable (%)"] = (1 - d) * t["ROE (%)"]
t["Growth gap (pp)"] = t["g sustainable (%)"] - t["g priced in (%)"]
gf = (t["g sustainable (%)"] / 100).clip(upper=k - 0.005)          # justified P/E needs g < k
t["Justified P/E (g capped < k)"] = (d.clip(lower=0.05) * (1 + gf) / (k - gf)).where(t["P/E"] > 0)
t["P/E vs own 5Y"] = t["P/E"] / t["P/E 5Y avg"]
t["Undervalued"] = (t["Growth gap (pp)"] > 0) & (t["P/E vs own 5Y"] < 1)
t.round(3).to_csv(os.path.join(O, f"pe_kg_{TAG}.csv"))
pd.set_option("display.width", 250)
show = t[t["Pass quality"]].sort_values(["Sector", "Growth gap (pp)"], ascending=[True, False])
print(f"Rf={RF:.4f} MRP={MRP:.4f}"); print(show.round(2).to_string())
