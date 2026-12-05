"""Step 2 - market performance across regions and Vietnamese sectors, using ONLY data available before the
investment date 01/10/2026 (all windows end at the last close on or before 30/09/2026).

Outputs (relative to the project folder 'other'):
  analysis/step2_regions_2026.csv   Vietnam vs regional / global equity markets
  analysis/step2_sectors_2026.csv   Vietnam sector performance (HOSE sector indices + equal-weight ICB baskets)
  final/fig/fig0_market_perf.png    two-panel figure (regions 1Y; VN sector baskets 1Y)

Sources
  Vietnam indices and stocks : VNDirect dchart  https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&symbol=<SYM>&from=<unix>&to=<unix>
  Foreign indices, ETFs, FX  : Yahoo Finance    https://query1.finance.yahoo.com/v8/finance/chart/<TICKER>?period1=<unix>&period2=<unix>&interval=1d

Windows
  1Y  : close <= 30/09/2025  -> close <= 30/09/2026
  YTD : close <= 31/12/2025  -> close <= 30/09/2026
  3Y  : daily returns from close <= 30/09/2023 to close <= 30/09/2026
        3Y ann. (arith.) = (1 + mean daily return)^252 - 1   (same convention as step2_sector.py)
        3Y CAGR          = (P_end / P_start)^(1/3) - 1
        sigma            = std(daily return) * sqrt(252)
usage: uv run --no-project --with pandas --with numpy --with requests --with matplotlib python scripts/step2_market_perf.py
"""
import os, time
import numpy as np, pandas as pd, requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = os.path.join(B, "analysis"); F = os.path.join(B, "final", "fig")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}
RF = 0.0455                                   # project risk-free rate (VND)
START, END = "2023-06-01", "2026-09-30"        # download range; nothing after 30/09/2026 is used
A3, A1, AY = "2023-09-30", "2025-09-30", "2025-12-31"
U0, U1 = int(pd.Timestamp(START).timestamp()), int(pd.Timestamp("2026-10-01").timestamp())
DCHART = "https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&symbol={s}&from={a}&to={b}"
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={a}&period2={b}&interval=1d"


def dchart(sym):
    for _ in range(3):
        try:
            j = requests.get(DCHART.format(s=sym, a=U0, b=U1), headers=H, timeout=60).json()
            if j.get("s") == "ok" and j.get("t"):
                s = pd.Series(j["c"], index=pd.to_datetime(j["t"], unit="s").normalize(), dtype=float)
                return s[~s.index.duplicated()].loc[:END].dropna()
            return None
        except Exception:
            time.sleep(2)
    return None


def yahoo(sym):
    j = requests.get(YAHOO.format(s=requests.utils.quote(sym), a=U0, b=U1), headers=H, timeout=60).json()["chart"]["result"][0]
    off = j["meta"].get("gmtoffset", 0)       # convert UTC timestamps to the exchange's local trading date
    idx = pd.to_datetime(np.array(j["timestamp"]) + off, unit="s").normalize()
    s = pd.Series(j["indicators"]["quote"][0]["close"], index=idx, dtype=float).dropna()
    return s[~s.index.duplicated(keep="last")].loc[:END], j["meta"].get("currency")


def at(s, d):                                 # last close on or before date d
    x = s.loc[:d]; return x.iloc[-1], x.index[-1]


def stats(s):
    pE, dE = at(s, END); p1, d1 = at(s, A1); pY, _ = at(s, AY); p3, d3 = at(s, A3)
    r = s.loc[d3:].pct_change().dropna()
    yrs = (dE - d3).days / 365.25
    a = (1 + r.mean()) ** 252 - 1; sd = r.std() * np.sqrt(252)
    return {"1Y return (%)": (pE / p1 - 1) * 100, "YTD 2026 (%)": (pE / pY - 1) * 100,
            "3Y ann. return, arith. (%)": a * 100, "3Y CAGR (%)": ((pE / p3) ** (1 / yrs) - 1) * 100,
            "3Y ann. sigma (%)": sd * 100, "Return/sigma (3Y)": a / sd, "Sharpe-like (Rf 4.55%)": (a - RF) / sd,
            "Start date (3Y)": d3.date(), "End date": dE.date(), "Obs (3Y)": len(r)}


# ---------------------------------------------------------------- 1) regions
REG = [  # market, ticker, source, kind, FX ticker (local per USD) for USD conversion
    ("Vietnam", "VNINDEX", "dchart", "Index (VN-Index, HOSE)", "VND=X"),
    ("Vietnam (large caps)", "VN30", "dchart", "Index (VN30)", "VND=X"),
    ("United States", "^GSPC", "yahoo", "Index (S&P 500)", None),
    ("Japan", "^N225", "yahoo", "Index (Nikkei 225)", "JPY=X"),
    ("Hong Kong", "^HSI", "yahoo", "Index (Hang Seng)", "HKD=X"),
    ("China", "000001.SS", "yahoo", "Index (Shanghai Composite)", "CNY=X"),
    ("South Korea", "^KS11", "yahoo", "Index (KOSPI)", "KRW=X"),
    ("Taiwan", "^TWII", "yahoo", "Index (TAIEX)", "TWD=X"),
    ("India", "^BSESN", "yahoo", "Index (BSE Sensex)", "INR=X"),
    ("Singapore", "^STI", "yahoo", "Index (Straits Times)", "SGD=X"),
    ("Malaysia", "^KLSE", "yahoo", "Index (FTSE Bursa Malaysia KLCI)", "MYR=X"),
    ("Indonesia", "^JKSE", "yahoo", "Index (Jakarta Composite)", "IDR=X"),
    ("Thailand (proxy)", "THD", "yahoo", "ETF (iShares MSCI Thailand, USD) - SET index not available", None),
    ("Emerging markets (proxy)", "EEM", "yahoo", "ETF (iShares MSCI Emerging Markets, USD)", None),
    ("Vietnam (USD, foreign-investor view)", "VNM", "yahoo", "ETF (VanEck Vietnam, USD)", None),
]
rows, reg_series = [], {}
for mkt, tic, src, kind, fx in REG:
    if src == "dchart":
        s, ccy = dchart(tic), "VND"
    else:
        s, ccy = yahoo(tic)
    reg_series[tic] = s
    d = {"Market": mkt, "Index / ticker": tic, "Type": kind, "Currency": ccy, "Source": "VNDirect dchart" if src == "dchart" else "Yahoo Finance"}
    d.update(stats(s))
    if ccy == "USD":
        d["1Y return in USD (%)"] = d["1Y return (%)"]
    elif fx:
        f, _ = yahoo(fx)
        d["1Y return in USD (%)"] = ((1 + d["1Y return (%)"] / 100) * at(f, A1)[0] / at(f, END)[0] - 1) * 100
    rows.append(d)
    print("ok", tic, ccy, len(s))
R = pd.DataFrame(rows)
cols = ["Market", "Index / ticker", "Type", "Currency", "1Y return (%)", "1Y return in USD (%)", "YTD 2026 (%)",
        "3Y ann. return, arith. (%)", "3Y CAGR (%)", "3Y ann. sigma (%)", "Return/sigma (3Y)", "Sharpe-like (Rf 4.55%)",
        "Start date (3Y)", "End date", "Obs (3Y)", "Source"]
R = R[cols]
R.round(2).to_csv(os.path.join(O, "step2_regions_2026.csv"), index=False, encoding="utf-8-sig")

# ---------------------------------------------------------------- 2) Vietnam sectors
MACRO = {  # ICB level-3 sector (top-200 screen) -> macro factor sector used in the report
    "Industrial Metals": "Public investment -> steel & construction materials",
    "Construction & Materials": "Public investment -> steel & construction materials",
    "General Retailers": "Consumption -> retail",
    "Electricity": "Industrial output / power demand -> electricity",
    "Industrial Transportation": "Exports & FDI -> ports & logistics",
}
CHOSEN = {"Industrial Metals": "HPG", "Construction & Materials": "BMP", "General Retailers": "MWG", "Electricity": "NT2"}
HOSE = {"VNINDEX": ("VN-Index (benchmark)", None, ""), "VN30": ("VN30 large caps", None, ""),
        "VNFIN": ("Financials", None, ""), "VNREAL": ("Real estate", None, ""), "VNIT": ("Information technology", None, ""),
        "VNCONS": ("Consumer staples", None, ""), "VNHEAL": ("Health care", None, ""), "VNENE": ("Energy", None, ""),
        "VNMAT": ("Materials (incl. steel)", "Public investment -> steel & construction materials", "HPG"),
        "VNIND": ("Industrials (incl. construction, ports & logistics)", "Public investment / Exports & FDI", "BMP (constr. materials)"),
        "VNCOND": ("Consumer discretionary (incl. retail)", "Consumption -> retail", "MWG"),
        "VNUTI": ("Utilities (incl. power)", "Industrial output / power demand -> electricity", "NT2")}
srows = []
for sym, (name, macro, ch) in HOSE.items():
    s = dchart(sym)
    if s is None or s.loc[:A3].empty:
        print("missing HOSE index", sym); continue
    d = {"Level": "HOSE sector index", "Sector": name, "Symbol / basket": sym, "Macro factor sector": macro or "",
         "Chosen (stock)": ch, "Stocks": ""}
    d.update(stats(s)); srows.append(d)
    if sym == "VNINDEX": vni = s

scr = pd.read_csv(os.path.join(O, "top200_screen_v4.csv"), usecols=["code", "Sector"])
px = {}
for c in scr.code:
    s = dchart(c)
    if s is not None and len(s) > 20: px[c] = s
P = pd.DataFrame(px).sort_index().loc[:END]
P = P.loc[P.index.isin(vni.index)]          # HOSE trading days only
print("stock prices", P.shape, "missing:", sorted(set(scr.code) - set(px)))
ret = P.loc[at(vni, A3)[1]:].ffill().pct_change(fill_method=None)   # suspended days -> 0 return; leading NaN kept
for sec, g in scr.groupby("Sector"):
    m = [c for c in g.code if c in P]
    rr = ret[m].mean(axis=1, skipna=True).fillna(0)          # equal-weight, daily-rebalanced basket
    idx = (1 + rr).cumprod() * 100
    full3 = sum(P[c].loc[:A3].notna().any() for c in m)
    d = {"Level": "Equal-weight ICB basket (top-200)", "Sector": sec, "Symbol / basket": f"EW {sec}",
         "Macro factor sector": MACRO.get(sec, ""), "Chosen (stock)": CHOSEN.get(sec, ""),
         "Stocks": f"{len(m)} ({full3} with full 3Y history)"}
    d.update(stats(idx)); srows.append(d)
for sec, c in list(CHOSEN.items()) + [("Industrial Transportation", "GMD")]:
    d = {"Level": "Stock (chosen)" if sec in CHOSEN else "Stock (considered, not picked)", "Sector": sec, "Symbol / basket": c,
         "Macro factor sector": MACRO[sec], "Chosen (stock)": c if sec in CHOSEN else "", "Stocks": "1"}
    d.update(stats(P[c].dropna())); srows.append(d)
S = pd.DataFrame(srows)
S = S[["Level", "Sector", "Symbol / basket", "Macro factor sector", "Chosen (stock)", "Stocks", "1Y return (%)", "YTD 2026 (%)",
       "3Y ann. return, arith. (%)", "3Y CAGR (%)", "3Y ann. sigma (%)", "Sharpe-like (Rf 4.55%)", "Start date (3Y)", "End date", "Obs (3Y)"]]
S.round(2).to_csv(os.path.join(O, "step2_sectors_2026.csv"), index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(R[["Market", "Index / ticker", "Currency", "1Y return (%)", "1Y return in USD (%)", "YTD 2026 (%)", "3Y ann. return, arith. (%)",
         "3Y CAGR (%)", "3Y ann. sigma (%)", "Sharpe-like (Rf 4.55%)", "End date"]].round(2).to_string(index=False))
print(S[["Level", "Sector", "Macro factor sector", "Chosen (stock)", "Stocks", "1Y return (%)", "YTD 2026 (%)", "3Y ann. return, arith. (%)",
         "3Y ann. sigma (%)", "Sharpe-like (Rf 4.55%)"]].round(2).to_string(index=False))

# ---------------------------------------------------------------- 3) figure
from matplotlib.patches import Patch
GREY, VNC, LBLUE, ORANGE, DARK = "#B8BCC4", "#C0392B", "#7FA7D9", "#E07B26", "#333333"
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False})
SHORT = {"VNINDEX": "Vietnam: VN-Index", "^GSPC": "US: S&P 500", "^N225": "Japan: Nikkei 225", "^HSI": "Hong Kong: Hang Seng",
         "000001.SS": "China: Shanghai Comp.", "^KS11": "Korea: KOSPI", "^TWII": "Taiwan: TAIEX", "^BSESN": "India: Sensex",
         "^STI": "Singapore: STI", "^KLSE": "Malaysia: KLCI", "^JKSE": "Indonesia: JCI", "THD": "Thailand: THD ETF (USD)*",
         "EEM": "MSCI EM: EEM ETF (USD)", "VNM": "Vietnam: VNM ETF (USD)"}


def bars(ax, labels, vals, colors):
    ax.barh(labels, vals, color=colors, height=0.72)
    span = max(vals.max(), 0) - min(vals.min(), 0)
    for y, v in enumerate(vals):
        ax.text(v + (0.012 * span if v >= 0 else -0.012 * span), y, f"{v:.1f}", va="center",
                ha="left" if v >= 0 else "right", fontsize=7.5, color=DARK)
    ax.set_xlim(min(vals.min(), 0) - 0.13 * span, max(vals.max(), 0) + 0.10 * span)
    ax.axvline(0, color=DARK, lw=0.6); ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Return 30/09/2025 to 30/09/2026 (%)"); ax.grid(axis="x", color="#E5E5E5", lw=0.6); ax.set_axisbelow(True)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 6.4), dpi=150, gridspec_kw={"width_ratios": [1, 1.1], "wspace": 0.55})
r1 = R[R["Index / ticker"] != "VN30"].sort_values("1Y return (%)")
bars(a1, [SHORT[t] for t in r1["Index / ticker"]], r1["1Y return (%)"].values,
     [VNC if t in ("VNINDEX", "VNM") else GREY for t in r1["Index / ticker"]])
a1.set_title("A. Equity markets, 1Y return\n(local currency; ETFs in USD)", fontsize=10, loc="left", fontweight="bold")

s2 = S[S["Level"].str.startswith("Equal-weight")].sort_values("1Y return (%)")
vn1 = S.loc[S["Symbol / basket"] == "VNINDEX", "1Y return (%)"].iloc[0]
labs = [f"{x} [{CHOSEN[x]}]" if x in CHOSEN else (f"{x} [considered]" if x in MACRO else x) for x in s2["Sector"]]
labs = [l.replace("Real Estate Investment & Services", "Real Estate") for l in labs]
bars(a2, labs, s2["1Y return (%)"].values, [ORANGE if x in CHOSEN else (LBLUE if x in MACRO else GREY) for x in s2["Sector"]])
a2.axvline(vn1, color=VNC, lw=1, ls="--")
a2.text(vn1 + 1.0, -1.3, f"VN-Index {vn1:.1f}%", color=VNC, fontsize=7.5, ha="left", va="center")
a2.set_ylim(-1.8, len(s2) - 0.4)
a2.set_title("B. Vietnam sectors, 1Y return (VND)\n(equal-weight baskets, top-200 HOSE stocks)", fontsize=10, loc="left", fontweight="bold")
fig.legend(handles=[Patch(color=VNC, label="Vietnam"), Patch(color=ORANGE, label="Macro-factor sector, stock chosen [ticker]"),
                    Patch(color=LBLUE, label="Macro-factor sector, considered only"), Patch(color=GREY, label="Other market / sector")],
           loc="lower center", ncol=4, fontsize=7.8, frameon=False, bbox_to_anchor=(0.5, 0.035))
fig.text(0.01, 0.008, "Sources: VNDirect dchart (VN-Index, HOSE stocks); Yahoo Finance (foreign indices, ETFs). Data up to 30/09/2026 only "
         "(investment date 01/10/2026). *SET index not available from the API; THD ETF used as Thailand proxy.", fontsize=6.8, color="#555555")
fig.subplots_adjust(left=0.17, right=0.98, top=0.9, bottom=0.17)
fig.savefig(os.path.join(F, "fig0_market_perf.png"), dpi=150)
print("saved")
