"""Quantitative sector scan + in-sector ratio screen for the top-200 HOSE universe at one decision date.
usage: scan_top200.py <price_date> <fs_date> <tag>"""
import sys, os, numpy as np, pandas as pd
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(B, "data"); O = os.path.join(B, "analysis")
PD, FD, TAG = sys.argv[1:4]
u = pd.read_csv(os.path.join(D, "universe_top200.csv")).set_index("code")
x = pd.read_csv(os.path.join(D, "ratios_hose_long.csv"))
_new = os.path.join(D, "ratios_oct2026_long.csv")
if os.path.exists(_new): x = pd.concat([x, pd.read_csv(_new)], ignore_index=True)
_mc = x[(x.date == PD) & (x.code == "MARKETCAP")].groupby("ticker")["value"].first().reindex(u.index)
u = u[u.index.isin(_mc.sort_values(ascending=False).index[:200])]  # top 200 by market cap on the decision date
MERGE = {"Oil & Gas Producers": "Oil & Gas", "Oil Equipment, Services & Distribution": "Oil & Gas",
         "Health Care Equipment & Services": "Health care", "Pharmaceuticals & Biotechnology": "Health care",
         "Fixed Line Telecommunications": "Technology & telecom", "Technology Hardware & Equipmen": "Technology & telecom", "Software & Computer Services": "Technology & telecom",
         "General Industrials": "Other industrials", "Support Services": "Other industrials", "Media": "Other industrials", "Mining": "Other industrials",
         "Electronic & Electrical Equipment": "Other industrials"}
u["sector"] = u.L3.map(lambda s: MERGE.get(s, s)).fillna("Other industrials")
d = x[x.date == PD].pivot_table(index="ticker", columns="code", values="value", aggfunc="first").reindex(u.index)
q = x[x.date == FD].pivot_table(index="ticker", columns="code", values="value", aggfunc="first").reindex(u.index)
prev = str(int(FD[:4]) - 1) + FD[4:]
qp = x[(x.date == prev) & (x.code == "EPS_TR")].set_index("ticker")["value"].reindex(u.index)
_pp = os.path.join(D, "prices_oct2026.csv")
p = pd.read_csv(_pp if os.path.exists(_pp) else os.path.join(D, "prices_top200.csv"), index_col=0, parse_dates=True).loc[:PD]
end = p.index[-1]
r6 = p.iloc[-1] / p.loc[:end - pd.DateOffset(months=6)].iloc[-1] - 1
r12 = p.iloc[-1] / p.loc[:end - pd.DateOffset(months=12)].iloc[-1] - 1
t = pd.DataFrame(index=u.index); t["Sector"] = u.sector; t["Name"] = u.shortName
FIN = ["Banks", "General Financial", "Nonlife Insurance"]
fin = t.Sector.isin(FIN)
t["Mkt cap (bn)"] = d["MARKETCAP"] / 1e9
t["P/E"] = d["PRICE_TO_EARNINGS"]; t["P/B"] = d["PRICE_TO_BOOK"]; t["P/S"] = d["PRICE_TO_SALES"].where(~fin)
cfo = q["CFO_TO_SALES_TR"] * q["NET_SALES_TR"]  # trailing-4Q operating cash flow (VND)
t["P/CF"] = (d["MARKETCAP"] / cfo).where((cfo > 0) & ~fin)
t["P/E 5Y avg"] = d["PRICE_TO_EARNINGS_AVG_CR_5Y"]; t["P/B 5Y avg"] = d["PRICE_TO_BOOK_AVG_CR_5Y"]
t["ROE (%)"] = q["ROAE_TR_AVG4Q"] * 100
eg = q["EPS_TR_GRYOY"] * 100; t["EPS growth YoY (%)"] = eg.fillna(((q["EPS_TR"] / qp - 1) * 100).where(qp > 0))
t["Sales growth (%)"] = q["NET_SALES_TR_GRYOY"] * 100; t["Net margin (%)"] = q["NET_MARGIN_TR"] * 100
t["D/E"] = q["DEBT_TO_EQUITY_AQ"]; t["NPL (%)"] = q["BAD_LOANS_RATIO_AQ"] * 100
t["Div. yield (%)"] = d["DIVIDEND_YIELD"] * 100; t["Beta"] = d["BETA"]; t["Value traded 20D (bn)"] = d["NMVALUE_AVG_CR_20D"] / 1e9
t["6m (%)"] = r6.reindex(t.index) * 100; t["12m (%)"] = r12.reindex(t.index) * 100
for c in ["P/E", "P/B", "P/S", "P/CF"]:
    t[c + " / sector"] = t[c] / t.groupby("Sector")[c].transform("median")
t["P/E / own 5Y"] = t["P/E"] / t["P/E 5Y avg"]; t["P/B / own 5Y"] = t["P/B"] / t["P/B 5Y avg"]
rel = [c for c in t.columns if c.endswith("/ sector") or c.endswith("/ own 5Y")]
t["Valuation score"] = t[rel].mean(axis=1)
f = pd.DataFrame(index=t.index)
f["EPS>0"] = t["P/E"] > 0; f["ROE>=10%"] = t["ROE (%)"] >= 10; f["Liquidity>=10bn"] = t["Value traded 20D (bn)"] >= 10
f["NPL<=3%"] = (t.Sector != "Banks") | (t["NPL (%)"] <= 3); f["D/E<=1.5"] = fin | t["D/E"].isna() | (t["D/E"] <= 1.5)
f["Valuation<1.15"] = t["Valuation score"] < 1.15
t["Pass"] = f.all(axis=1); t["Failed"] = f.apply(lambda r: ", ".join(k for k, v in r.items() if not v), axis=1)
g = t.groupby("Sector")
t["Score"] = (0.5 * g["Valuation score"].rank(pct=True, ascending=False) + 0.3 * g["ROE (%)"].rank(pct=True) + 0.2 * g["EPS growth YoY (%)"].rank(pct=True)).round(3)
t.round(3).to_csv(os.path.join(O, f"top200_screen_{TAG}.csv"))
# sector table (cap-weighted price momentum + medians)
rows = []
for s, gg in t.groupby("Sector"):
    w = gg["Mkt cap (bn)"].fillna(0); w = w / w.sum() if w.sum() > 0 else w
    rows.append({"Sector": s, "Stocks": len(gg), "Pass": int(gg.Pass.sum()), "Mkt cap (bn)": gg["Mkt cap (bn)"].sum(),
                 "6m cap-wt (%)": (gg["6m (%)"].fillna(0) * w).sum(), "12m cap-wt (%)": (gg["12m (%)"].fillna(0) * w).sum(),
                 "Median EPS growth (%)": gg["EPS growth YoY (%)"].median(), "Median ROE (%)": gg["ROE (%)"].median(),
                 "Median P/E": gg["P/E"].where(gg["P/E"] > 0).median(), "P/E vs own 5Y": gg["P/E / own 5Y"].where(gg["P/E"] > 0).median(),
                 "Median value traded (bn)": gg["Value traded 20D (bn)"].median()})
S = pd.DataFrame(rows).set_index("Sector")
# quant sector score: momentum 30%, earnings growth 30%, cheapness vs history 25%, ROE 15% (percentile ranks)
S["Quant score"] = (0.3 * S["12m cap-wt (%)"].rank(pct=True) + 0.3 * S["Median EPS growth (%)"].rank(pct=True)
                    + 0.25 * S["P/E vs own 5Y"].rank(pct=True, ascending=False) + 0.15 * S["Median ROE (%)"].rank(pct=True)).round(2)
S = S.sort_values("Quant score", ascending=False); S.round(2).to_csv(os.path.join(O, f"top200_sectors_{TAG}.csv"))
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 30)
print(PD, "\n", S.round(1).to_string())
top = t[t.Pass].sort_values(["Sector", "Score"], ascending=[True, False]).groupby("Sector").head(3)
print(top[["Sector", "P/E", "P/E 5Y avg", "ROE (%)", "EPS growth YoY (%)", "D/E", "Value traded 20D (bn)", "12m (%)", "Valuation score", "Score"]].round(1).to_string())
