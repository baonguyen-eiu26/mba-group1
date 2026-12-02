"""Data for the lecturer's timeline: invest 01/10/2026, evaluate to 30/11/2026.
Point-in-time ratios at 30/09/2026 (prices) and 30/06/2026 (latest statements published before 01/10), prior-year 30/06/2025,
plus daily prices for the top-200 HOSE universe and indices up to 30/11/2026."""
import requests, pandas as pd, os, sys
B = sys.argv[1]; D = os.path.join(B, "data"); H = {"User-Agent": "Mozilla/5.0"}
API = "https://api-finfo.vndirect.com.vn/v4"
get = lambda u: requests.get(u, headers=H, timeout=60).json()
DAILY = ["MARKETCAP", "PRICE_TO_EARNINGS", "PRICE_TO_BOOK", "PRICE_TO_SALES", "PRICE_TO_EARNINGS_AVG_CR_5Y", "PRICE_TO_BOOK_AVG_CR_5Y",
         "NMVALUE_AVG_CR_20D", "DIVIDEND_YIELD", "BETA"]
QTR = ["ROAE_TR_AVG4Q", "ROAA_TR_AVG4Q", "EPS_TR", "EPS_TR_GRYOY", "NET_MARGIN_TR", "GROSS_MARGIN_TR", "DEBT_TO_EQUITY_AQ", "BAD_LOANS_RATIO_AQ",
       "CFO_TO_SALES_TR", "NET_SALES_TR", "NET_SALES_TR_GRYOY", "NET_PROFIT_TR_GRYOY", "DIVIDEND_PAYOUT_TR", "CURRENT_RATIO_AQ",
       "INTEREST_COVERAGE_TR", "LOANS_TO_DEPOSIT_AQ", "BVPS_CR", "NET_PROFIT_TR_GR3YR", "EPS_TR_GR3YR"]
uni = pd.read_csv(os.path.join(D, "universe_top200.csv"))
codes = set(uni.code)
rows = []
for d in ["2026-09-30"]:
    for c in DAILY:
        for r in get(f"{API}/ratios?q=ratioCode:{c}~reportDate:{d}&size=3000")["data"]:
            if r["code"] in codes: rows.append((r["code"], d, c, r["value"]))
for d in ["2026-06-30", "2025-06-30"]:
    for c in QTR:
        for r in get(f"{API}/ratios?q=ratioCode:{c}~reportDate:{d}&size=3000")["data"]:
            if r["code"] in codes: rows.append((r["code"], d, c, r["value"]))
    print(d, end=" ", flush=True)
x = pd.DataFrame(rows, columns=["ticker", "date", "code", "value"])
x.to_csv(os.path.join(D, "ratios_oct2026_long.csv"), index=False); print("\nratio rows", len(x), x.groupby(["date", "code"]).size().min())
px = {}
for t in sorted(codes) + ["VNINDEX", "VN30", "HNX", "E1VFVN30", "FUEVFVND"]:
    j = get(f"https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&symbol={t}&from=1609459200&to=1796400000")
    if j.get("s") == "ok": px[t] = pd.Series(j["c"], index=pd.to_datetime(j["t"], unit="s").normalize())
    else: print("noprice", t)
P = pd.DataFrame(px).sort_index(); P.to_csv(os.path.join(D, "prices_oct2026.csv"))
print("prices", P.shape, P.index.max().date(), "VN30 last", P["VN30"].dropna().index.max().date())
