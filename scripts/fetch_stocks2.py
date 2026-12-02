"""Expanded universe (news-driven sectors). Prices from VNDirect dchart, point-in-time ratios at 3 decision dates."""
import requests, pandas as pd, os, sys
B=sys.argv[1]; D=os.path.join(B,"data"); H={"User-Agent":"Mozilla/5.0"}
U={"Banks":["VCB","BID","CTG","TCB","MBB","ACB","VPB","HDB","STB","VIB","TPB","SHB","LPB","SSB","MSB","OCB","EIB"],
   "Securities":["SSI","VCI","HCM","VND","VIX","FTS","CTS"],
   "Retail":["MWG","FRT","DGW","PNJ","MSN"],
   "Steel & materials":["HPG","HSG","NKG","HT1","BMP","KSB","DHA"],
   "Construction":["VCG","HHV","CII","LCG","FCN","CTD","PC1","CTI"],
   "Oil & gas":["GAS","PVD","BSR","PLX","PVT"],
   "Logistics & ports":["GMD","VSC","HAH","SCS"],
   "IT":["FPT","CMG","ELC"],
   "Industrial parks":["KBC","SZC","BCM","GVR","SIP","PHR"],
   "Health care":["DHG","IMP","DBD"],
   "Utilities":["REE","NT2","GEG"],
   "Exporters":["TCM","MSH","VHC","ANV","PTB"],
   "Real estate":["VHM","VIC","NVL","KDH","NLG","DXG"]}
uni=pd.DataFrame([(s,t) for s,l in U.items() for t in l],columns=["sector","ticker"]); uni.to_csv(os.path.join(D,"universe2.csv"),index=False)
old=pd.read_csv(os.path.join(D,"prices_vnd.csv"),index_col=0,parse_dates=True)
px={}
for t in uni.ticker:
    if t in old: px[t]=old[t].dropna(); continue
    j=requests.get(f"https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&symbol={t}&from=1609459200&to=1795737600",headers=H,timeout=30).json()
    if j.get("s")=="ok": px[t]=pd.Series(j["c"],index=pd.to_datetime(j["t"],unit="s").normalize())
    else: print("noprice",t)
for t in ["E1VFVN30","FUEVFVND"]: px[t]=old[t]
pd.DataFrame(px).to_csv(os.path.join(D,"prices2_vnd.csv"))
rows=[]
for t in uni.ticker:
    for d in ["2025-11-28","2025-09-30","2026-05-29","2026-03-31","2026-11-27","2026-09-30"]:
        try:
            j=requests.get(f"https://api-finfo.vndirect.com.vn/v4/ratios?q=code:{t}~reportDate:{d}&size=1000",headers=H,timeout=30).json()
            for r in j["data"]: rows.append(dict(ticker=t,date=d,code=r.get("ratioCode"),value=r.get("value")))
        except Exception as e: print(t,d,"ERR",e)
    print(t,end=" ",flush=True)
pd.DataFrame(rows).to_csv(os.path.join(D,"ratios2_vnd_long.csv"),index=False); print("\nrows",len(rows))
x=pd.DataFrame(rows); print(x[x.code=="EXCHANGE"].pivot_table(index="ticker",columns="date",values="value").to_string())
