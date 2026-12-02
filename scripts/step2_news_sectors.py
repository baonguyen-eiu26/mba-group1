"""Sector evidence table at a decision date: price trend (equal-weight basket), earnings growth, valuation vs history, liquidity.
usage: step2_news_sectors.py <price_date> <fs_date> <tag>"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pm import DATA, OUT
PD, FD, TAG = sys.argv[1:4]
u = pd.read_csv(os.path.join(DATA, "universe2.csv")).set_index("ticker")
p = pd.read_csv(os.path.join(DATA, "prices2_vnd.csv"), index_col=0, parse_dates=True).loc[:PD]
x = pd.read_csv(os.path.join(DATA, "ratios2_vnd_long.csv"))
d = x[x.date == PD].pivot_table(index="ticker", columns="code", values="value", aggfunc="first")
q = x[x.date == FD].pivot_table(index="ticker", columns="code", values="value", aggfunc="first")
end = p.index[-1]
def ret(months):
    s = p.loc[:end - pd.DateOffset(months=months)].iloc[-1]; return p.iloc[-1] / s - 1
r6, r12 = ret(6), ret(12)
dr = p.loc[end - pd.DateOffset(years=3):].pct_change()
rows = []
for s, g in u.groupby("sector"):
    t = [i for i in g.index if i in p]
    rows.append({"Sector": s, "Stocks": len(t),
                 "6m return (%)": r6[t].median() * 100, "12m return (%)": r12[t].median() * 100,
                 "Volatility 3y (%)": (dr[t].mean(axis=1).std() * np.sqrt(252)) * 100,
                 "Median EPS growth YoY (%)": (q.reindex(t)["EPS_TR_GRYOY"] * 100).median(),
                 "Median ROE (%)": (q.reindex(t)["ROAE_TR_AVG4Q"] * 100).median(),
                 "Median P/E": d.reindex(t)["PRICE_TO_EARNINGS"].median(),
                 "P/E vs own 5Y (median)": (d.reindex(t)["PRICE_TO_EARNINGS"] / d.reindex(t)["PRICE_TO_EARNINGS_AVG_CR_5Y"]).median(),
                 "Median value traded 20D (bn)": (d.reindex(t)["NMVALUE_AVG_CR_20D"] / 1e9).median()})
T = pd.DataFrame(rows).set_index("Sector").round(2)
T.to_csv(os.path.join(OUT, f"news_sector_evidence_{TAG}.csv"))
pd.set_option("display.width", 250); print(PD, "\n", T.sort_values("12m return (%)", ascending=False).to_string())
