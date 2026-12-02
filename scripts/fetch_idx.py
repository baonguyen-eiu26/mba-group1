import requests, pandas as pd, sys, os
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
F=1609459200; T=1795737600  # 2021-01-01 .. 2026-11-28
H={"User-Agent":"Mozilla/5.0"}
syms=["VNINDEX","VN30","VNFIN","VNIT","VNREAL","VNCONS","VNCOND","VNIND","VNMAT","VNENE","VNUTI","VNHEAL","VNFINLEAD","VNDIAMOND"]
res={}
for s in syms:
    try:
        j=requests.get(f"https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&symbol={s}&from={F}&to={T}",headers=H,timeout=30).json()
        if j.get("s")!="ok": print(s,"no",j.get("s")); continue
        d=pd.Series(j["c"],index=pd.to_datetime(j["t"],unit="s").normalize(),name=s); res[s]=d
        print(s,len(d),d.index.min().date(),d.index.max().date(),d.iloc[-1])
    except Exception as e: print(s,"ERR",e)
pd.DataFrame(res).to_csv(os.path.join(out,"indices_vnd.csv"))
