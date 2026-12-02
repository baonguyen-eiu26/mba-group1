"""Step 3a (news-driven version): ratio screen + relative valuation inside the sectors chosen from the news review.
usage: step3_news_screen.py <price_date> <fs_date> <tag> <sector:n;sector:n> <redflags comma>"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pm import DATA, OUT
PD, FD, TAG, SECS, RED = sys.argv[1:6]
N = {k: int(v) for k, v in (s.split(":") for s in SECS.split(";"))}
RED = set(RED.split(",")) if RED else set()
u = pd.read_csv(os.path.join(DATA, "universe2.csv")).set_index("ticker")
u = u[u.sector.isin(N)]
x = pd.read_csv(os.path.join(DATA, "ratios2_vnd_long.csv"))
d = x[x.date == PD].pivot_table(index="ticker", columns="code", values="value", aggfunc="first").reindex(u.index)
q = x[x.date == FD].pivot_table(index="ticker", columns="code", values="value", aggfunc="first").reindex(u.index)
px = pd.read_csv(os.path.join(DATA, "prices2_vnd.csv"), index_col=0, parse_dates=True).loc[:PD]
t = pd.DataFrame(index=u.index); t["Sector"] = u.sector
fin = t.Sector.isin(["Banks", "Securities"])
t["P/E"] = d["PRICE_TO_EARNINGS"]; t["P/B"] = d["PRICE_TO_BOOK"]; t["P/S"] = d["PRICE_TO_SALES"].where(~fin)
cfps = q["CFO_TO_SALES_TR"] * q["NET_SALES_TR"] / q["OUTSTANDING_SHARES"].fillna(d.get("OUTSTANDING_SHARES"))
price = d["MARKETCAP"] / d.get("OUTSTANDING_SHARES", q["OUTSTANDING_SHARES"])
t["P/CF"] = (price / cfps).where((cfps > 0) & ~fin)
t["P/E 5Y avg"] = d["PRICE_TO_EARNINGS_AVG_CR_5Y"]; t["P/B 5Y avg"] = d["PRICE_TO_BOOK_AVG_CR_5Y"]
t["ROE (%)"] = q["ROAE_TR_AVG4Q"] * 100; t["EPS growth YoY (%)"] = q["EPS_TR_GRYOY"] * 100
# fill missing YoY EPS growth from trailing EPS one year earlier (both ratio files)
prev = str(int(FD[:4]) - 1) + FD[4:]
xa = pd.concat([x, pd.read_csv(os.path.join(DATA, "ratios_vnd_long.csv"))])
ep = xa[(xa.code == "EPS_TR") & (xa.date == prev)].groupby("ticker")["value"].first().reindex(t.index)
calc = (q["EPS_TR"] / ep - 1).where(ep > 0) * 100
t["EPS growth YoY (%)"] = t["EPS growth YoY (%)"].fillna(calc)
t["Net margin (%)"] = q["NET_MARGIN_TR"] * 100; t["D/E"] = q.get("DEBT_TO_EQUITY_AQ"); t["NPL (%)"] = q.get("BAD_LOANS_RATIO_AQ") * 100
t["Div. yield (%)"] = d["DIVIDEND_YIELD"] * 100; t["Value traded 20D (bn)"] = d["NMVALUE_AVG_CR_20D"] / 1e9
t["6m return (%)"] = (px.iloc[-1] / px.loc[:px.index[-1] - pd.DateOffset(months=6)].iloc[-1] - 1).reindex(t.index) * 100
for c in ["P/E", "P/B", "P/S", "P/CF"]:
    t[c + " / sector"] = t[c] / t.groupby("Sector")[c].transform("median")
t["P/E / own 5Y"] = t["P/E"] / t["P/E 5Y avg"]; t["P/B / own 5Y"] = t["P/B"] / t["P/B 5Y avg"]
rel = [c for c in t.columns if c.endswith("/ sector") or c.endswith("/ own 5Y")]
t["Valuation score"] = t[rel].mean(axis=1)
f = pd.DataFrame(index=t.index)
f["EPS>0"] = t["P/E"] > 0
f["ROE>=10%"] = t["ROE (%)"] >= 10
f["Liquidity>=10bn"] = t["Value traded 20D (bn)"] >= 10
f["NPL<=3%"] = (t.Sector != "Banks") | (t["NPL (%)"] <= 3)
f["D/E<=1.5"] = fin | t["D/E"].isna() | (t["D/E"] <= 1.5)
f["No red flag (news)"] = ~t.index.isin(RED)
t["Pass"] = f.all(axis=1); t["Failed"] = f.apply(lambda r: ", ".join(k for k, v in r.items() if not v), axis=1)
g = t.groupby("Sector")
t["Score"] = (0.5 * g["Valuation score"].rank(pct=True, ascending=False) + 0.3 * g["ROE (%)"].rank(pct=True)
              + 0.2 * g["EPS growth YoY (%)"].rank(pct=True)).round(3)
sel = []
for s, n in N.items():
    c = t[(t.Sector == s) & t.Pass & (t["Valuation score"] < 1.15)].sort_values("Score", ascending=False)
    sel += list(c.index[:n])
t["Selected"] = t.index.isin(sel)
t.round(3).to_csv(os.path.join(OUT, f"news_screen_{TAG}.csv"))
pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40)
cols = ["Sector", "P/E", "P/E 5Y avg", "P/B", "ROE (%)", "EPS growth YoY (%)", "NPL (%)", "D/E", "Value traded 20D (bn)", "6m return (%)", "Valuation score", "Score", "Failed", "Selected"]
print(t[cols].sort_values(["Sector", "Score"], ascending=[True, False]).round(2).to_string()); print("SELECTED", sel)
