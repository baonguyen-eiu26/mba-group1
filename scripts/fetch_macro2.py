import requests, pandas as pd, sys, os, yfinance as yf
out=sys.argv[1]; C="VNM;IDN;THA;MYS;PHL;IND;CHN"
df=pd.read_csv(os.path.join(out,"macro_wb_long.csv"))
rows=[]
for k,code in {"pol_stab":"PV","rule_law":"RL","reg_quality":"RQ","gov_eff":"GE","corruption":"CC","voice":"VA"}.items():
    j=requests.get(f"https://api.worldbank.org/v2/country/{C}/indicator/GOV_WGI_{code}.EST?format=json&source=3&date=2019:2025&per_page=500",timeout=60).json()
    for r in j[1]: rows.append(dict(var=k,iso=r["countryiso3code"],year=int(r["date"]),value=r["value"]))
    print(k,"ok")
df=pd.concat([df,pd.DataFrame(rows)]); df.to_csv(os.path.join(out,"macro_wb_long.csv"),index=False)
df.dropna().pivot_table(index=["var","iso"],columns="year",values="value").to_csv(os.path.join(out,"macro_wb_wide.csv"))
etf={"VNM":"VNM","IDN":"EIDO","THA":"THD","MYS":"EWM","PHL":"EPHE","IND":"INDA","CHN":"MCHI","WORLD":"URTH"}
p=yf.download(list(etf.values()),start="2021-01-01",end="2026-11-28",auto_adjust=True,progress=False)["Close"]
p=p.rename(columns={v:k for k,v in etf.items()}); p.to_csv(os.path.join(out,"country_etf_usd.csv")); print(p.notna().sum())
