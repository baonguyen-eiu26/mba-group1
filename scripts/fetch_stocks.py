"""Download daily prices (VNDirect dchart) and point-in-time ratios (VNDirect finfo) for the candidate universe."""
import requests, pandas as pd, os, sys, time
B=sys.argv[1]; D=os.path.join(B,"data"); H={"User-Agent":"Mozilla/5.0"}
U={"IT":["FPT","CMG","ELC"],
   "Banks":["VCB","BID","CTG","TCB","MBB","ACB","VPB","HDB","STB","VIB","TPB","SHB","LPB"],
   "Retail":["MWG","PNJ","FRT","DGW"],
   "Industrial parks":["KBC","SZC","BCM","GVR","PHR","D2D","TIP","LHG","SIP"],
   "Health care":["DHG","IMP","DBD","TNH","DMC"]}
pd.DataFrame([(s,t) for s,l in U.items() for t in l],columns=["sector","ticker"]).to_csv(os.path.join(D,"universe.csv"),index=False)
px={}
for t in [t for l in U.values() for t in l]+["E1VFVN30","FUEVFVND"]:
    j=requests.get(f"https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&symbol={t}&from=1609459200&to=1795737600",headers=H,timeout=30).json()
    if j.get("s")=="ok": px[t]=pd.Series(j["c"],index=pd.to_datetime(j["t"],unit="s").normalize())
    print(t,len(px.get(t,[])),end="; ")
pd.DataFrame(px).to_csv(os.path.join(D,"prices_vnd.csv")); print()
rows=[]
for t in [t for l in U.values() for t in l]:
    for d in ["2024-11-29","2024-09-30","2023-12-31","2025-11-28","2025-09-30","2024-12-31","2026-11-27","2026-09-30"]:
        try:
            j=requests.get(f"https://api-finfo.vndirect.com.vn/v4/ratios?q=code:{t}~reportDate:{d}&size=1000",headers=H,timeout=30).json()
            for r in j["data"]: rows.append(dict(ticker=t,date=d,code=r.get("ratioCode"),value=r.get("value")))
        except Exception as e: print(t,d,"ERR",e)
    print(t,end=" ",flush=True)
pd.DataFrame(rows).to_csv(os.path.join(D,"ratios_vnd_long.csv"),index=False); print("\nrows",len(rows))
