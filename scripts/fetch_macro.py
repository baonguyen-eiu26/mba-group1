import requests, pandas as pd, sys, os, yfinance as yf
out=sys.argv[1]
C="VNM;IDN;THA;MYS;PHL;IND;CHN"
ind={"gdp_growth":"NY.GDP.MKTP.KD.ZG","gdp_usd":"NY.GDP.MKTP.CD","inflation":"FP.CPI.TOTL.ZG","cab_gdp":"BN.CAB.XOKA.GD.ZS",
"fdi_gdp":"BX.KLT.DINV.WD.GD.ZS","mcap_gdp":"CM.MKT.LCAP.GD.ZS","turnover":"CM.MKT.TRNR","fx":"PA.NUS.FCRF","trade_gdp":"NE.TRD.GNFS.ZS",
"pol_stab":"PV.EST","rule_law":"RL.EST","reg_quality":"RQ.EST","gov_eff":"GE.EST","manuf_gdp":"NV.IND.MANF.ZS","pop":"SP.POP.TOTL"}
rows=[]
for k,code in ind.items():
    src="&source=3" if code.endswith(".EST") else ""
    j=requests.get(f"https://api.worldbank.org/v2/country/{C}/indicator/{code}?format=json&date=2019:2025&per_page=500{src}",timeout=60).json()
    if len(j)<2 or not j[1]: print(k,"none",j[0]); continue
    for r in j[1]: rows.append(dict(var=k,iso=r["countryiso3code"],year=int(r["date"]),value=r["value"]))
    print(k,"ok")
df=pd.DataFrame(rows); df.to_csv(os.path.join(out,"macro_wb_long.csv"),index=False)
w=df.dropna().sort_values("year").pivot_table(index=["var","iso"],columns="year",values="value"); w.to_csv(os.path.join(out,"macro_wb_wide.csv"))
yt={"IDN":"^JKSE","THA":"^SET.BK","MYS":"^KLSE","PHL":"PSEI.PS","IND":"^NSEI","CHN":"000001.SS","USA":"^GSPC","WORLD":"URTH"}
p=yf.download(list(yt.values()),start="2021-01-01",end="2026-11-28",auto_adjust=True,progress=False)["Close"]
p=p.rename(columns={v:k for k,v in yt.items()}); p.to_csv(os.path.join(out,"country_indices_yahoo.csv"))
print(p.notna().sum())
etf={"VNM":"VNM","IDN":"EIDO","THA":"THD","MYS":"EWM","PHL":"EPHE","IND":"INDA","CHN":"MCHI"}
r=[]
for k,t in etf.items():
    try: i=yf.Ticker(t).info; r.append(dict(iso=k,etf=t,trailingPE=i.get("trailingPE"),pb=i.get("priceToBook"),yield_=i.get("yield")))
    except Exception as e: r.append(dict(iso=k,etf=t))
pd.DataFrame(r).to_csv(os.path.join(out,"country_etf_valuation.csv"),index=False); print(pd.DataFrame(r))
