"""Step 2a - country selection scorecard (Week 2 Class 4, slides 59-70).
Decision date = portfolio formation 02/12/2024 -> macro data up to 2024, market data 01/12/2021-29/11/2024."""
import pandas as pd, numpy as np, os, sys
B=sys.argv[1]; D=os.path.join(B,"data"); O=os.path.join(B,"analysis")
m=pd.read_csv(os.path.join(D,"macro_wb_long.csv")).dropna()
def v(var,year): return m[(m['var']==var)&(m.year==year)].set_index('iso')['value']
def avg(var,y0,y1): return m[(m['var']==var)&(m.year.between(y0,y1))].groupby('iso')['value'].mean()
ISO=["VNM","IDN","THA","MYS","PHL","IND","CHN"]
NAME={"VNM":"Vietnam","IDN":"Indonesia","THA":"Thailand","MYS":"Malaysia","PHL":"Philippines","IND":"India","CHN":"China"}
raw=pd.DataFrame(index=ISO)
raw["GDP growth 2022-24 (%)"]=avg("gdp_growth",2022,2024)
raw["Inflation 2022-24 (%)"]=avg("inflation",2022,2024)
raw["Current account 2024 (% GDP)"]=v("cab_gdp",2024)
raw["FDI inflow 2022-24 (% GDP)"]=avg("fdi_gdp",2022,2024)
raw["Trade 2024 (% GDP)"]=v("trade_gdp",2024)
raw["GDP 2024 (USD bn)"]=v("gdp_usd",2024)/1e9
raw["Market cap 2024 (% GDP)"]=v("mcap_gdp",2024)
raw["Market cap 2024 (USD bn)"]=raw["GDP 2024 (USD bn)"]*raw["Market cap 2024 (% GDP)"]/100
raw["Population 2024 (m)"]=v("pop",2024)/1e6
t=m[(m['var']=='turnover')].sort_values('year').groupby('iso').last()
raw["Turnover ratio, latest (%)"]=t['value']
raw["Political stability 2024 (WGI)"]=v("pol_stab",2024)
fx=m[m['var']=='fx'].pivot_table(index='iso',columns='year',values='value')
raw["FX depreciation vs USD 2021-24 (%/yr)"]=((fx[2024]/fx[2021])**(1/3)-1)*100
raw["Institutions 2024 (avg RL,RQ,GE,CC)"]=pd.concat([v(k,2024) for k in ["rule_law","reg_quality","gov_eff","corruption"]],axis=1).mean(axis=1)
# market data in USD (iShares/VanEck country ETFs), estimation window
p=pd.read_csv(os.path.join(D,"country_etf_usd.csv"),index_col=0,parse_dates=True)
w=p.loc["2021-12-01":"2024-11-29"].resample("W-FRI").last().pct_change().dropna()
raw["ETF return 12/21-11/24 (%/yr, USD)"]=((1+w[ISO]).prod()**(52/len(w))-1)*100
raw["ETF volatility (%/yr, USD)"]=w[ISO].std()*np.sqrt(52)*100
raw["Correlation with MSCI World (weekly)"]=w[ISO].corrwith(w["WORLD"])
val=pd.read_csv(os.path.join(D,"country_etf_valuation.csv")).set_index("iso")
raw["Country ETF trailing P/E"]=val["trailingPE"]
# taxation / capital controls from the client's (Vietnamese resident) point of view - qualitative score 1-5
raw["Tax & access score (VN resident)"]=pd.Series({"VNM":5,"IDN":2,"THA":2,"MYS":2,"PHL":2,"IND":1,"CHN":1})
def sc(x,higher=True):
    s=(x-x.min())/(x.max()-x.min()); s=s if higher else 1-s; return (1+4*s).round(2)
S=pd.DataFrame(index=ISO)
S["Expected economic growth"]=sc(raw["GDP growth 2022-24 (%)"])
S["Market potential and size"]=sc(0.5*sc(np.log(raw["Market cap 2024 (USD bn)"]))+0.5*sc(-raw["Market cap 2024 (% GDP)"]))  # size + headroom
S["Market liquidity"]=sc(raw["Turnover ratio, latest (%)"])
S["Political stability"]=sc(raw["Political stability 2024 (WGI)"])
S["Currency stability"]=sc(raw["FX depreciation vs USD 2021-24 (%/yr)"].abs(),higher=False)
S["Investor protection/institutions"]=sc(raw["Institutions 2024 (avg RL,RQ,GE,CC)"])
S["Market valuation"]=sc(raw["Country ETF trailing P/E"],higher=False)
S["Diversification benefit"]=sc(raw["Correlation with MSCI World (weekly)"],higher=False)
S["Taxation/capital controls"]=raw["Tax & access score (VN resident)"].astype(float)
W=pd.Series([.15,.10,.10,.15,.10,.10,.15,.10,.05],index=S.columns)
S["Weighted score"]=(S[W.index]*W).sum(axis=1).round(2)
S["Rank"]=S["Weighted score"].rank(ascending=False).astype(int)
# sensitivity: drop the VN-resident tax criterion, re-weight the rest
S["Score w/o tax criterion"]=((S[W.index[:-1]]*W[:-1]).sum(axis=1)/W[:-1].sum()).round(2)
raw.index=[NAME[i] for i in raw.index]; S.index=[NAME[i] for i in S.index]
raw.round(3).to_csv(os.path.join(O,"step2_country_raw.csv")); S.sort_values("Weighted score",ascending=False).to_csv(os.path.join(O,"step2_country_scorecard.csv"))
pd.set_option('display.width',250)
print(raw.round(2).T.to_string()); print(); print(S.sort_values("Weighted score",ascending=False).T.to_string())
