"""Open the workbook in Microsoft Excel (COM), recalculate fully, save, and compare key values with oct_summary.json.
Run: uv run --no-project --with pywin32 python verify_excel.py"""
import os, json
import win32com.client

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "BUS520_Group01_DanhMuc_01-10-2026.xlsx")
S = json.load(open(os.path.join(os.path.dirname(HERE), "analysis", "oct_summary.json"), encoding="utf-8"))
import json as _j, os as _o
_CFG = _j.load(open(_o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))), "research", "config_oct2026.json"), encoding="utf-8"))
TK = _CFG["tickers"]
COL = "BCDEF"

xl = win32com.client.DispatchEx("Excel.Application")
xl.Visible = False; xl.DisplayAlerts = False
wb = xl.Workbooks.Open(F)
try:
    xl.CalculateFull()
    # error scan over all used ranges
    errors = []
    for ws in wb.Worksheets:
        ur = ws.UsedRange
        vals = ur.Value
        if not isinstance(vals, tuple): continue
        for i, row in enumerate(vals):
            for j, v in enumerate(row):
                if isinstance(v, int) and v < -2146820000:   # COM error codes (#DIV/0!, #NAME?, ...)
                    errors.append(f"{ws.Name}!R{ur.Row+i}C{ur.Column+j}={v}")
    g = lambda sh, ref: wb.Worksheets(sh).Range(ref).Value
    rows = []
    def cmp(label, excel, py, tol):
        diff = None if excel is None or py is None else excel - py
        ok = diff is not None and abs(diff) <= tol
        rows.append((label, excel, py, diff, "OK" if ok else "MISMATCH"))
    for k, t in enumerate(TK):
        cmp(f"mu {t}", g("ThongKe", f"{COL[k]}5"), S["mu"][t], 1e-9)
        cmp(f"sigma {t}", g("ThongKe", f"{COL[k]}7"), S["vol"][t], 1e-9)
        cmp(f"beta {t}", g("ThongKe", f"{COL[k]}8"), S["beta_vni"][t], 1e-9)
    cmp("max-Sharpe Portfolio #", g("MoPhong_CoDinh", "C5"), S["best_sim"]["row"], 0)
    for k, t in enumerate(TK):
        cmp(f"w {t}", g("MoPhong_CoDinh", f"{'EFGHI'[k]}5"), S["best_sim"]["weights"][t], 5e-7)
    cmp("best Return", g("MoPhong_CoDinh", "J5"), S["best_sim"]["Return"], 1e-6)
    cmp("best Sigma", g("MoPhong_CoDinh", "K5"), S["best_sim"]["Sigma"], 1e-6)
    cmp("best Sharpe", g("MoPhong_CoDinh", "L5"), S["best_sim"]["Sharpe"], 1e-5)
    mx = max(abs(v[0]) for v in wb.Worksheets("MoPhong_CoDinh").Range("O12:O3511").Value)
    rows.append(("max |Sharpe Excel - Python| over 3,500 rows", mx, 0, mx, "OK" if mx < 1e-4 else "MISMATCH"))
    for k, t in enumerate(TK):
        cmp(f"shares {t}", g("DanhMuc_0110", f"H{5+k}"), S["shares"][t], 0)
    cmp("cash", g("DanhMuc_0110", "B14"), S["cash"], 0.5)
    cmp("beta_p", g("DanhMuc_0110", "B16"), S["beta_p"], 1e-6)
    cmp("CAPM expected", g("DanhMuc_0110", "B19"), S["exp_capm"], 1e-6)
    P = S["perf"]["Portfolio"]
    cmp("end value", g("TheoDoi", "AD8"), S["end_value"], 0.5)
    cmp("days", g("TheoDoi", "AD10"), S["days"], 0)
    cmp("HPR", g("TheoDoi", "AD9"), P["HPR (%)"] / 100, 1e-9)
    cmp("EAR", g("TheoDoi", "AD11"), P["EAR (%)"] / 100, 1e-9)
    cmp("sigma (period, ann.)", g("TheoDoi", "AD12"), P["Volatility (%/yr)"] / 100, 1e-9)
    cmp("beta (period)", g("TheoDoi", "AD13"), P["Beta (in period)"], 1e-9)
    cmp("Sharpe", g("TheoDoi", "AD14"), P["Sharpe"], 1e-8)
    cmp("Treynor", g("TheoDoi", "AD15"), P["Treynor (%)"] / 100, 1e-8)
    cmp("Jensen alpha", g("TheoDoi", "AD18"), P["Jensen alpha, lecturer (%)"] / 100, 1e-8)
    cmp("Tracking error", g("TheoDoi", "AD19"), P["Tracking error (%/yr)"] / 100, 1e-9)
    cmp("Information ratio", g("TheoDoi", "AD20"), P["Information ratio"], 1e-8)
    cmp("VN-Index HPR", g("TheoDoi", "AE9"), S["benchmarks"]["VN-Index"]["HPR (%)"] / 100, 1e-9)
    cmp("VN30 HPR", g("TheoDoi", "AF9"), S["benchmarks"]["VN30-Index"]["HPR (%)"] / 100, 1e-9)
    cmp("VN30 IR", g("TheoDoi", "AF20"), S["benchmarks"]["VN30-Index"]["Information ratio"], 1e-8)
    for k, t in enumerate(TK):
        st = S["stocks"][t]; r = 24 + k
        cmp(f"{t} HPR", g("TheoDoi", f"AG{r}"), st["HPR (%)"] / 100, 1e-9)
        cmp(f"{t} EAR", g("TheoDoi", f"AH{r}"), st["EAR (%)"] / 100, 1e-9)
        cmp(f"{t} bench EAR", g("TheoDoi", f"AJ{r}"), st["Benchmark EAR (%)"] / 100, 1e-9)
        cmp(f"{t} beta vs own idx", g("TheoDoi", f"AN{r}"), st["Beta (in period)"], 1e-9)
        cmp(f"{t} IR", g("TheoDoi", f"AQ{r}"), st["Information ratio"], 1e-8)
    cmp("sum contributions = HPR", g("TheoDoi", "AS29"), P["HPR (%)"] / 100, 1e-9)
    rand = [g("MoPhong_RAND", r) for r in ("A5", "C5", "J5", "K5")]
    wb.Save()
finally:
    wb.Close(SaveChanges=False)
    xl.Quit()

print("Formula errors:", len(errors), errors[:20])
print(f"{'Item':45s} {'Excel':>16s} {'Python':>16s} {'Diff':>12s}")
for lab, e, p, d, s in rows:
    f = lambda x: "None" if x is None else f"{x:16.8f}"
    print(f"{lab:45s} {f(e)} {f(p)} {('' if d is None else f'{d:12.2e}')} {s}")
print("RAND sheet (this recalculation): max Sharpe %.4f at # %d, return %.4f, sigma %.4f" % tuple(rand))
print("mismatches:", sum(r[4] != "OK" for r in rows))
