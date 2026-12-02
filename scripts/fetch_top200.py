"""Top-200 HOSE stocks by market cap at each decision date, ICB sectors, point-in-time ratios (bulk), daily prices."""
import requests, pandas as pd, os, sys, json
B = sys.argv[1]; D = os.path.join(B, "data"); H = {"User-Agent": "Mozilla/5.0"}
API = "https://api-finfo.vndirect.com.vn/v4"


def get(url):
    return requests.get(url, headers=H, timeout=60).json()


hose = pd.DataFrame(get(f"{API}/stocks?q=type:STOCK~status:LISTED~floor:HOSE&size=2000")["data"])[["code", "shortName", "companyNameEng"]]
print("HOSE listed", len(hose))
icb = {}
for lvl in (2, 3, 4):
    for r in get(f"{API}/industry_classification?q=industryLevel:{lvl}&size=500")["data"]:
        for c in (r.get("codeList") or "").split(","):
            if c: icb.setdefault(c, {})[f"L{lvl}"] = r["englishName"]
hose["L2"] = hose.code.map(lambda c: icb.get(c, {}).get("L2")); hose["L3"] = hose.code.map(lambda c: icb.get(c, {}).get("L3")); hose["L4"] = hose.code.map(lambda c: icb.get(c, {}).get("L4"))
DAILY = ["MARKETCAP", "PRICE_TO_EARNINGS", "PRICE_TO_BOOK", "PRICE_TO_SALES", "PRICE_TO_EARNINGS_AVG_CR_5Y", "PRICE_TO_BOOK_AVG_CR_5Y",
         "NMVALUE_AVG_CR_20D", "DIVIDEND_YIELD", "OUTSTANDING_SHARES", "BETA"]
QTR = ["ROAE_TR_AVG4Q", "EPS_TR", "EPS_TR_GRYOY", "NET_MARGIN_TR", "DEBT_TO_EQUITY_AQ", "BAD_LOANS_RATIO_AQ", "CFO_TO_SALES_TR", "NET_SALES_TR",
       "NET_SALES_TR_GRYOY", "NET_PROFIT_TR_GRYOY", "OUTSTANDING_SHARES"]
rows = []
for d in ["2025-11-28", "2026-05-29", "2026-11-27"]:
    for c in DAILY:
        for r in get(f"{API}/ratios?q=ratioCode:{c}~reportDate:{d}&size=3000")["data"]: rows.append((r["code"], d, c, r["value"]))
for d in ["2024-09-30", "2025-09-30", "2026-03-31", "2025-03-31", "2026-09-30"]:
    for c in QTR:
        for r in get(f"{API}/ratios?q=ratioCode:{c}~reportDate:{d}&size=3000")["data"]: rows.append((r["code"], d, c, r["value"]))
    print(d, end=" ", flush=True)
x = pd.DataFrame(rows, columns=["ticker", "date", "code", "value"])
x = x[x.ticker.isin(hose.code)]
x.to_csv(os.path.join(D, "ratios_hose_long.csv"), index=False)
top = {}
for d in ["2025-11-28", "2026-11-27"]:
    mc = x[(x.date == d) & (x.code == "MARKETCAP")].set_index("ticker")["value"].sort_values(ascending=False)
    top[d] = list(mc.index[:200])
uni = sorted(set(top["2025-11-28"]) | set(top["2026-11-27"]))
hose["top200_2025"] = hose.code.isin(top["2025-11-28"]); hose["top200_2026"] = hose.code.isin(top["2026-11-27"])
hose[hose.code.isin(uni)].to_csv(os.path.join(D, "universe_top200.csv"), index=False)
print("\nunion", len(uni), "| no ICB:", hose[hose.code.isin(uni) & hose.L3.isna()].code.tolist())
old = pd.read_csv(os.path.join(D, "prices2_vnd.csv"), index_col=0, parse_dates=True)
px = {t: old[t].dropna() for t in uni if t in old}
for t in uni:
    if t in px: continue
    j = get(f"https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&symbol={t}&from=1609459200&to=1795737600")
    if j.get("s") == "ok": px[t] = pd.Series(j["c"], index=pd.to_datetime(j["t"], unit="s").normalize())
    else: print("noprice", t)
pd.DataFrame(px).to_csv(os.path.join(D, "prices_top200.csv")); print("prices", len(px))
print(hose[hose.code.isin(uni)].groupby("L3").size().sort_values(ascending=False).to_string())
