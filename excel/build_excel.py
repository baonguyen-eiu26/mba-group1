"""Build BUS520_Group01_DanhMuc_01-10-2026.xlsx (Week 5 style, every number is an Excel formula the lecturer can trace).

Run:  uv run --no-project --with openpyxl --with pandas python build_excel.py
Then: uv run --no-project --with pywin32 python verify_excel.py   (Excel recalculation + comparison with oct_summary.json)

Price source: the two CSVs in this folder are rounded to 2 decimals (thousand VND). The Python model
(scripts/oct2026_portfolio.py) used the full 3-decimal adjusted prices in ../data/prices_oct2026.csv.
To match Python exactly the workbook uses that full-precision file when it exists (same dates and tickers;
the script checks that it rounds to the CSVs). Set USE_FULL_PRECISION = False to use the 2-decimal CSVs only.
"""
import os, json
import pandas as pd
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.chart import ScatterChart, LineChart, Reference, Series
from openpyxl.chart.marker import Marker

USE_FULL_PRECISION = True
HERE = os.path.dirname(os.path.abspath(__file__))
OTHER = os.path.dirname(HERE)
OUT = os.path.join(HERE, "BUS520_Group01_DanhMuc_01-10-2026.xlsx")
import json as _j, os as _o
_CFG = _j.load(open(_o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))), "research", "config_oct2026.json"), encoding="utf-8"))
TK = _CFG["tickers"]
IDX = ["VNINDEX", "VN30"]
COLS = TK + IDX
VN30_MEMBERS = set(TK) & set(_CFG["vn30"])
NAMES = {"VNINDEX": "VN-Index", "VN30": "VN30-Index"}
PB = _CFG.get("port_bench", "VN-Index")  # benchmark of the whole portfolio
PB30 = PB == "VN30-Index"
PB_SHORT = "VN30" if PB30 else "VNI"

# ---------------------------------------------------------------- data
est = pd.read_csv(os.path.join(HERE, "prices_estimation_2023-10_2026-09.csv"), index_col=0, parse_dates=True)[COLS]
hold = pd.read_csv(os.path.join(HERE, "prices_holding_2026-10_2026-11.csv"), index_col=0, parse_dates=True)[COLS]
hold = hold.loc["2026-10-01":"2026-11-30"]
src_note = "CSV 2 chữ số thập phân"
full_path = os.path.join(OTHER, "data", "prices_oct2026.csv")
if USE_FULL_PRECISION and os.path.exists(full_path):
    full = pd.read_csv(full_path, index_col=0, parse_dates=True)[COLS]
    fe, fh = full.loc[est.index].ffill(), full.loc[hold.index].ffill()
    assert ((fe.round(2) - est).abs().max().max() < 0.0051) and ((fh.round(2) - hold).abs().max().max() < 0.0051)
    est, hold = fe, fh
    src_note = "giá điều chỉnh đầy đủ 3 chữ số thập phân (data/prices_oct2026.csv, cùng ngày với file CSV)"
assert not est.isna().any().any() and not hold.isna().any().any()
sim = pd.read_csv(os.path.join(OTHER, "analysis", "oct_simulation.csv"))
S = json.load(open(os.path.join(OTHER, "analysis", "oct_summary.json"), encoding="utf-8"))
NSIM = len(sim)
BEST = S["best_sim"]["row"]
assert int(sim.iloc[BEST]["Portfolio #"]) == BEST

# ---------------------------------------------------------------- styles
BOLD = Font(bold=True)
TITLE = Font(bold=True, size=14, color="1F3864")
HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(bold=True, color="FFFFFF")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
KEY_FILL = PatternFill("solid", fgColor="E2EFDA")
HILITE = PatternFill("solid", fgColor="FFFF00")
NOTE = Font(italic=True, color="595959")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
PCT, PCT4, NUM4, NUM6 = "0.00%", "0.0000%", "0.0000", "0.000000"
VND, PX, DATE = "#,##0", "#,##0.000", "dd/mm/yyyy"

wb = Workbook()


def hdr(ws, row, col, labels):
    for k, lab in enumerate(labels):
        c = ws.cell(row, col + k, lab)
        c.font, c.fill, c.border = HDR_FONT, HDR_FILL, BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def put(ws, ref, value, fmt=None, bold=False, fill=None):
    c = ws[ref]
    c.value = value
    if fmt: c.number_format = fmt
    if bold: c.font = BOLD
    if fill: c.fill = fill
    c.border = BOX
    return c


def widths(ws, d):
    for col, w in d.items():
        ws.column_dimensions[col].width = w


def fix_overlay(chart):
    """keep chart/axis titles and legend outside the plot area"""
    chart.title.overlay = False
    chart.x_axis.title.overlay = False
    chart.y_axis.title.overlay = False
    chart.legend.position = "b"
    chart.legend.overlay = False


def title(ws, text, note=None):
    ws["A1"] = text; ws["A1"].font = TITLE
    if note:
        ws["A2"] = note; ws["A2"].font = NOTE


# ================================================================ 1. Huong dan
ws = wb.active; ws.title = "Huong dan"
title(ws, "BUS520 – Nhóm 01 – Danh mục đầu tư 01/10/2026 → 30/11/2026 (phương pháp Week 5)")
lines = [
    ("Mục đích", "Tệp Excel này tái hiện toàn bộ tính toán của mô hình Python để giảng viên kiểm tra từng bước: mọi con số (trừ giá gốc và 3.500 bộ tỷ trọng cố định) đều là công thức Excel."),
    ("Dữ liệu", f"Giá đóng cửa ngày (nghìn VND) của " + ", ".join(TK) + ", VN-Index, VN30-Index. Giai đoạn ước lượng 02/10/2023 – 30/09/2026; giai đoạn nắm giữ 01/10/2026 – 30/11/2026. Nguồn: {src_note}."),
    ("Tham số", "Rf = 4,55% (TPCP 15 năm, phiên đấu thầu thành công gần nhất 08/2026, Báo Đấu Thầu 17/09/2026); Rm − Rf = 3,90% (Damodaran, phần bù rủi ro quốc gia Việt Nam, 01/2026); vốn 200.000.000 VND; 252 ngày giao dịch/năm."),
    ("", "Nhóm chỉ số: " + ", ".join(t for t in TK if t in VN30_MEMBERS) + " thuộc VN30 → so với VN30-Index; " + (", ".join(t for t in TK if t not in VN30_MEMBERS) or "không có mã nào") + " không thuộc VN30 → so với VN-Index; danh mục → so với " + PB + (" (khách hàng yêu cầu mọi mã thuộc VN30 để dùng một benchmark)." if PB30 else ".")),
    ("", ""),
    ("CÁC BƯỚC", ""),
    ("Bước 1 – Inputs", "Tham số đặt tên: Rf, MRP, Capital, Days252 (ô màu vàng)."),
    ("Bước 2 – Gia", "Giá đóng cửa giai đoạn ước lượng."),
    ("Bước 3 – LoiNhuan", "Lợi nhuận ngày: r_t = P_t / P_{t−1} − 1."),
    ("Bước 4 – ThongKe", "Lợi nhuận TB ngày, lợi nhuận năm, σ ngày/năm, β so với VN-Index, ma trận hiệp phương sai (năm) và ma trận tương quan."),
    ("Bước 5 – MoPhong_RAND", "Mô phỏng sống 3.500 danh mục bằng RAND() (thay đổi mỗi lần nhấn F9) và tìm danh mục Sharpe lớn nhất."),
    ("Bước 6 – MoPhong_CoDinh", "3.500 danh mục cố định do Python sinh (seed 520) – Excel tính lại Return/σ/Sharpe để đối chiếu; dòng tô vàng là danh mục Sharpe lớn nhất được chọn."),
    ("Bước 7 – BieuDo", "Biểu đồ tán xạ σ – lợi nhuận của 3.500 danh mục, danh mục Sharpe lớn nhất và từng cổ phiếu."),
    ("Bước 8 – DanhMuc_0110", "Mua tại giá đóng cửa 01/10/2026: số cổ phiếu, tiền mặt còn lại, β danh mục và lợi nhuận kỳ vọng CAPM."),
    ("Bước 9 – TheoDoi", "Theo dõi giá trị danh mục hằng ngày đến 30/11/2026, đánh giá hiệu quả (HPR, EAR, Sharpe, Treynor, Jensen α, IR) và so sánh từng cổ phiếu với chỉ số tham chiếu."),
    ("", ""),
    ("CÔNG THỨC", ""),
    ("Lợi nhuận ngày", "r_t = P_t / P_{t−1} − 1"),
    ("Lợi nhuận năm", "μ = (1 + lợi nhuận TB ngày)^252 − 1"),
    ("Độ lệch chuẩn năm", "σ_năm = σ_ngày × √252   (σ_ngày = STDEV.S)"),
    ("Hiệp phương sai năm", "Cov_năm(i,j) = COVARIANCE.S(r_i, r_j) × 252;   tương quan = CORREL(r_i, r_j)"),
    ("Beta", "β_i = SLOPE(r_i, r_VN-Index) (dòng 8) và β_i = SLOPE(r_i, r_chỉ số nhóm) (dòng 10)"),
    ("Tỷ trọng ngẫu nhiên", "w_i = RAND_i / SUM(RAND của cả dòng)  → tổng tỷ trọng = 100%, không bán khống"),
    ("Lợi nhuận danh mục", "R_p = SUMPRODUCT(w, μ)"),
    ("Rủi ro danh mục", "σ_p = SQRT(wᵀ Σ w) = SQRT(Σ_i w_i² σ_i² + 2 Σ_{i<j} w_i w_j Cov_ij)"),
    ("Hệ số Sharpe", "Sharpe = (R_p − Rf) / σ_p;  chọn danh mục có Sharpe lớn nhất trong các danh mục có mỗi tỷ trọng ≤ MaxW = 40% (cột P: IF(MAX(w) <= MaxW; Sharpe; −99), rồi MAX + MATCH + INDEX)"),
    ("Beta danh mục", "β_p = Σ w_i β_i  (β so với " + PB + ", ước lượng trước 01/10/2026)"),
    ("Lợi nhuận kỳ vọng CAPM", "E(R_p) = Rf + β_p × (Rm − Rf)"),
    ("Số cổ phiếu", "Số CP = ROUNDDOWN(Capital × w / giá, 0)  (HOSE cho phép lô lẻ); tiền mặt = Capital − Σ thành tiền"),
    ("Giá trị danh mục", "V_t = Σ số CP_i × giá_i,t × 1000 + tiền mặt"),
    ("HPR", "HPR = V_cuối / V_đầu − 1"),
    ("EAR", "EAR = (1 + HPR)^(365 / số ngày) − 1   (số ngày lịch 01/10 → 30/11 = 60)"),
    ("σ trong kỳ", "σ_năm = STDEV.S(lợi nhuận ngày) × √252;  β trong kỳ = SLOPE(r_p, r_" + PB + ")"),
    ("Sharpe (đánh giá)", "Sharpe = (EAR − Rf) / σ_năm"),
    ("Treynor", "Treynor = (EAR − Rf) / β trong kỳ"),
    ("Jensen α", "α = EAR − [Rf + β_p × (Rm − Rf)]   (β_p ex-ante trước 01/10/2026 – công thức của giảng viên)"),
    ("Tracking error", "TE = STDEV.S(r_p − r_b) × √252"),
    ("Information ratio", "IR = (EAR_p − EAR_b) / TE"),
    ("", ""),
    ("Lưu ý", "Trang MoPhong_RAND thay đổi mỗi lần Excel tính lại (F9), vì vậy kết quả chính thức lấy từ MoPhong_CoDinh (cùng phương pháp, cố định để kiểm tra được)."),
]
for i, (a, b) in enumerate(lines, start=3):
    ws.cell(i, 1, a).font = BOLD
    ws.cell(i, 2, b).alignment = Alignment(wrap_text=True, vertical="top")
    if a in ("CÁC BƯỚC", "CÔNG THỨC"):
        ws.cell(i, 1).font = Font(bold=True, color="1F3864", size=12)
widths(ws, {"A": 26, "B": 120})
ws.freeze_panes = "A3"

# ================================================================ 2. Inputs
ws = wb.create_sheet("Inputs")
title(ws, "Tham số đầu vào", "Ô màu vàng là tham số; các ô được đặt tên để dùng trong công thức.")
hdr(ws, 4, 1, ["Tham số", "Giá trị", "Tên ô", "Nguồn / ghi chú"])
params = [
    ("Lãi suất phi rủi ro Rf", 0.0455, "Rf", PCT, "TPCP 15 năm – phiên đấu thầu thành công gần nhất 08/2026 (Báo Đấu Thầu 17/09/2026)"),
    ("Phần bù rủi ro thị trường Rm − Rf", 0.039, "MRP", PCT, "Damodaran – Country Risk Premium Việt Nam (01/2026)"),
    ("Vốn đầu tư (VND)", 200000000, "Capital", VND, "Vốn của khách hàng"),
    ("Số ngày giao dịch/năm", 252, "Days252", "0", "Quy ước Week 5"),
    ("Tỷ trọng tối đa mỗi mã", _CFG.get("max_weight") or 1, "MaxW", PCT, "Nhóm chốt 02/12/2026: mỗi mã không quá 40%; danh mục chọn = Sharpe lớn nhất trong các danh mục thỏa giới hạn"),
]
for i, (lab, val, name, fmt, note) in enumerate(params, start=5):
    put(ws, f"A{i}", lab); put(ws, f"B{i}", val, fmt, fill=INPUT_FILL); put(ws, f"C{i}", name); put(ws, f"D{i}", note)
    wb.defined_names[name] = DefinedName(name, attr_text=f"Inputs!$B${i}")
put(ws, "A10", "Lợi nhuận thị trường kỳ vọng Rm"); put(ws, "B10", "=Rf+MRP", PCT); put(ws, "C10", "(công thức)"); put(ws, "D10", "Rm = Rf + (Rm − Rf)")
put(ws, "A11", "Ngày mua"); put(ws, "B11", datetime(2026, 10, 1), DATE); put(ws, "D11", "Mua tại giá đóng cửa")
put(ws, "A12", "Ngày đánh giá"); put(ws, "B12", datetime(2026, 11, 30), DATE); put(ws, "D12", "Đánh giá tại giá đóng cửa")
put(ws, "A14", "Mã"); put(ws, "B14", "Nhóm"); put(ws, "C14", "Chỉ số tham chiếu")
for c in ("A14", "B14", "C14"): ws[c].font, ws[c].fill = HDR_FONT, HDR_FILL
for i, t in enumerate(TK, start=15):
    put(ws, f"A{i}", t); put(ws, f"B{i}", "VN30" if t in VN30_MEMBERS else "Ngoài VN30")
    put(ws, f"C{i}", "VN30-Index" if t in VN30_MEMBERS else "VN-Index")
put(ws, "A20", "Danh mục"); put(ws, "C20", PB)
widths(ws, {"A": 36, "B": 16, "C": 18, "D": 90})
ws.freeze_panes = "A5"

# ================================================================ 3. Gia
ws = wb.create_sheet("Gia")
hdr(ws, 1, 1, ["Ngày"] + [NAMES.get(c, c) for c in COLS])
for i, (d, row) in enumerate(est.iterrows(), start=2):
    ws.cell(i, 1, d.to_pydatetime()).number_format = DATE
    for k, c in enumerate(COLS):
        ws.cell(i, 2 + k, float(row[c])).number_format = PX if c in TK else "#,##0.00"
NG = len(est) + 1                    # last price row in Gia
widths(ws, {"A": 12, **{CL(k): 12 for k in range(2, 9)}})
ws.freeze_panes = "B2"

# ================================================================ 4. LoiNhuan
ws = wb.create_sheet("LoiNhuan")
hdr(ws, 1, 1, ["Ngày"] + [f"r {NAMES.get(c, c)}" for c in COLS])
for i in range(2, NG):               # return row i uses Gia rows i and i+1
    ws.cell(i, 1, f"=Gia!A{i+1}").number_format = DATE
    for k in range(len(COLS)):
        L = CL(2 + k)
        ws.cell(i, 2 + k, f"=Gia!{L}{i+1}/Gia!{L}{i}-1").number_format = PCT4
R1, R2 = 2, NG - 1                   # return rows
widths(ws, {"A": 12, **{CL(k): 13 for k in range(2, 9)}})
ws.freeze_panes = "B2"


def rr(k):  # LoiNhuan range for column index k in COLS
    L = CL(2 + k)
    return f"LoiNhuan!${L}${R1}:${L}${R2}"


# ================================================================ 5. ThongKe
ws = wb.create_sheet("ThongKe")
title(ws, "Thống kê giai đoạn ước lượng 02/10/2023 – 30/09/2026", f"Số quan sát lợi nhuận ngày: {R2 - R1 + 1}. Công thức tham chiếu trang LoiNhuan.")
hdr(ws, 3, 1, ["Chỉ tiêu"] + [NAMES.get(c, c) for c in COLS])
rows = [(4, "Lợi nhuận TB ngày", lambda k: f"=AVERAGE({rr(k)})", PCT4),
        (5, "Lợi nhuận năm μ = (1+TB ngày)^252 − 1", lambda k: f"=(1+{CL(2+k)}4)^Days252-1", PCT),
        (6, "σ ngày (STDEV.S)", lambda k: f"=_xlfn.STDEV.S({rr(k)})", PCT4),
        (7, "σ năm = σ ngày × √252", lambda k: f"={CL(2+k)}6*SQRT(Days252)", PCT),
        (8, "β so với VN-Index (SLOPE)", lambda k: f"=SLOPE({rr(k)},{rr(5)})", NUM4),
        (10, "β so với chỉ số nhóm (SLOPE)", lambda k: f"=SLOPE({rr(k)},{rr(6 if COLS[k] in VN30_MEMBERS else 5)})", NUM4),
        (11, "Số quan sát", lambda k: f"=COUNT({rr(k)})", "0")]
for r, lab, f, fmt in rows:
    put(ws, f"A{r}", lab, bold=True)
    for k in range(len(COLS)):
        put(ws, f"{CL(2+k)}{r}", f(k), fmt, fill=KEY_FILL if r in (5, 7, 8) and k < 5 else None)
put(ws, "A9", "Chỉ số nhóm", bold=True)
for k, c in enumerate(COLS):
    put(ws, f"{CL(2+k)}9", ("VN30-Index" if c in VN30_MEMBERS else "VN-Index") if c in TK else "—")
put(ws, "A13", "Ma trận hiệp phương sai năm = COVARIANCE.S × 252", bold=True)
hdr(ws, 14, 1, ["Σ"] + TK)
for i, a in enumerate(TK):
    put(ws, f"A{15+i}", a, bold=True)
    for j, b in enumerate(TK):
        put(ws, f"{CL(2+j)}{15+i}", f"=_xlfn.COVARIANCE.S({rr(i)},{rr(j)})*Days252", NUM6)
put(ws, "A21", "Ma trận tương quan = CORREL", bold=True)
hdr(ws, 22, 1, ["ρ"] + TK)
for i, a in enumerate(TK):
    put(ws, f"A{23+i}", a, bold=True)
    for j, b in enumerate(TK):
        put(ws, f"{CL(2+j)}{23+i}", f"=CORREL({rr(i)},{rr(j)})", "0.000")
widths(ws, {"A": 40, **{CL(k): 13 for k in range(2, 9)}})
ws.freeze_panes = "B4"
MU = "ThongKe!$B$5:$F$5"


def cov(i, j):
    return f"ThongKe!${CL(2+j)}${15+i}"


def sigma_formula(wcells):
    """explicit sqrt(w' S w) using the symmetric covariance matrix – works in every Excel version."""
    terms = [f"{wcells[i]}^2*{cov(i, i)}" for i in range(5)]
    terms += [f"2*{wcells[i]}*{wcells[j]}*{cov(i, j)}" for i in range(5) for j in range(i + 1, 5)]
    return "=SQRT(" + "+".join(terms) + ")"


D0, D1 = 12, 11 + NSIM               # simulation data rows

# ================================================================ 6. MoPhong_RAND
ws = wb.create_sheet("MoPhong_RAND")
title(ws, "Mô phỏng sống 3.500 danh mục bằng RAND()",
      "Lưu ý: giá trị thay đổi mỗi lần Excel tính lại (F9). Kết quả chính thức dùng trang MoPhong_CoDinh (cố định, seed 520).")
hdr(ws, 4, 1, ["Sharpe lớn nhất (w ≤ MaxW)", "Vị trí (dòng)", "Danh mục #"]); hdr(ws, 4, 5, [f"w {t}" for t in TK] + ["Lợi nhuận", "σ", "Sharpe"])
put(ws, "A5", f"=MAX(P{D0}:P{D1})", NUM4, fill=KEY_FILL)
put(ws, "B5", f"=MATCH(A5,P{D0}:P{D1},0)", "0")
put(ws, "C5", f"=INDEX(A{D0}:A{D1},B5)", "0")
for k in range(5):
    put(ws, f"{CL(5+k)}5", f"=INDEX({CL(7+k)}${D0}:{CL(7+k)}${D1},$B$5)", PCT, fill=KEY_FILL)
for k, col in enumerate("LMN"):
    put(ws, f"{CL(10+k)}5", f"=INDEX({col}${D0}:{col}${D1},$B$5)", PCT if col != "N" else NUM4)
hdr(ws, 11, 1, ["#"] + [f"RAND {t}" for t in TK] + [f"w {t}" for t in TK] + ["Lợi nhuận năm", "σ năm", "Sharpe", "Tổng w", "Sharpe nếu mỗi w ≤ MaxW"])
for r in range(D0, D1 + 1):
    ws.cell(r, 1, r - D0)
    for k in range(5):
        ws.cell(r, 2 + k, "=RAND()").number_format = "0.0000"
        ws.cell(r, 7 + k, f"={CL(2+k)}{r}/SUM($B{r}:$F{r})").number_format = PCT
    w = [f"{CL(7+k)}{r}" for k in range(5)]
    ws.cell(r, 12, f"=SUMPRODUCT(G{r}:K{r},{MU})").number_format = PCT
    ws.cell(r, 13, sigma_formula(w)).number_format = PCT
    ws.cell(r, 14, f"=(L{r}-Rf)/M{r}").number_format = NUM4
    ws.cell(r, 15, f"=SUM(G{r}:K{r})").number_format = "0.00%"
    ws.cell(r, 16, f"=IF(MAX(G{r}:K{r})<=MaxW,N{r},-99)").number_format = NUM4
widths(ws, {"A": 16, "B": 13, "C": 13, **{CL(k): 11 for k in range(4, 12)}, "L": 14, "M": 12, "N": 10, "O": 9})
ws.freeze_panes = f"B{D0}"

# ================================================================ 7. MoPhong_CoDinh
ws = wb.create_sheet("MoPhong_CoDinh")
title(ws, "3.500 danh mục cố định (Python, seed 520, w = RAND/SUM RAND) – Excel tính lại để đối chiếu",
      f"Cột B–K: giá trị từ oct_simulation.csv (làm tròn 6 chữ số). Cột L–O: công thức Excel dùng μ và Σ trang ThongKe. Dòng tô vàng = danh mục Sharpe lớn nhất (Portfolio # {BEST}).")
hdr(ws, 4, 1, ["Sharpe lớn nhất, w ≤ MaxW (Excel)", "Vị trí (dòng)", "Danh mục #"]); hdr(ws, 4, 5, [f"w {t}" for t in TK] + ["Lợi nhuận", "σ", "Sharpe"])
put(ws, "A5", f"=MAX(P{D0}:P{D1})", NUM4, fill=KEY_FILL)
put(ws, "B5", f"=MATCH(A5,P{D0}:P{D1},0)", "0")
put(ws, "C5", f"=INDEX(A{D0}:A{D1},B5)", "0")
for k in range(5):
    put(ws, f"{CL(5+k)}5", f"=INDEX({CL(2+k)}${D0}:{CL(2+k)}${D1},$B$5)", PCT4, fill=KEY_FILL)
for k, col in enumerate("LMN"):
    put(ws, f"{CL(10+k)}5", f"=INDEX({col}${D0}:{col}${D1},$B$5)", PCT if col != "N" else NUM4, fill=KEY_FILL)
put(ws, "A6", "Python (oct_summary.json)", bold=True); put(ws, "C6", BEST, "0")
for k, t in enumerate(TK):
    put(ws, f"{CL(5+k)}6", S["best_sim"]["weights"][t], PCT4)
put(ws, "J6", S["best_sim"]["Return"], PCT); put(ws, "K6", S["best_sim"]["Sigma"], PCT); put(ws, "L6", S["best_sim"]["Sharpe"], NUM4)
put(ws, "A7", "Kiểm tra", bold=True); put(ws, "C7", '=IF(C5=C6,"Khớp","Khác")')
for k in range(5):
    put(ws, f"{CL(5+k)}7", f"={CL(5+k)}5-{CL(5+k)}6", "0.000000")
put(ws, "J7", "=J5-J6", "0.000000"); put(ws, "K7", "=K5-K6", "0.000000"); put(ws, "L7", "=L5-L6", "0.000000")
put(ws, "A8", "Tổng tỷ trọng"); put(ws, "B8", "=SUM(E5:I5)", PCT4)
hdr(ws, 11, 1, ["Portfolio #"] + [f"w {t}" for t in TK] + ["Return (Python)", "Sigma (Python)", "Sharpe (Python)", "On frontier", "Within cap",
                                                          "Lợi nhuận (Excel)", "σ (Excel)", "Sharpe (Excel)", "Chênh Sharpe", "Sharpe nếu mỗi w ≤ MaxW"])
for r, row in enumerate(sim.itertuples(index=False), start=D0):
    vals = list(row)
    ws.cell(r, 1, int(vals[0]))
    for k in range(5):
        ws.cell(r, 2 + k, float(vals[1 + k])).number_format = PCT4
    ws.cell(r, 7, float(vals[6])).number_format = PCT
    ws.cell(r, 8, float(vals[7])).number_format = PCT
    ws.cell(r, 9, float(vals[8])).number_format = NUM4
    ws.cell(r, 10, bool(vals[9])); ws.cell(r, 11, bool(vals[10]))
    w = [f"{CL(2+k)}{r}" for k in range(5)]
    ws.cell(r, 12, f"=SUMPRODUCT(B{r}:F{r},{MU})").number_format = PCT
    ws.cell(r, 13, sigma_formula(w)).number_format = PCT
    ws.cell(r, 14, f"=(L{r}-Rf)/M{r}").number_format = NUM4
    ws.cell(r, 15, f"=N{r}-I{r}").number_format = "0.000000"
    ws.cell(r, 16, f"=IF(MAX(B{r}:F{r})<=MaxW,N{r},-99)").number_format = NUM4
for c in range(1, 17):
    ws.cell(D0 + BEST, c).fill = HILITE
    ws.cell(D0 + BEST, c).font = BOLD
widths(ws, {"A": 22, "B": 12, "C": 12, **{CL(k): 11 for k in range(4, 12)}, "J": 11, "K": 11, "L": 14, "M": 11, "N": 11, "O": 12})
ws.freeze_panes = f"B{D0}"
W_CELLS = [f"MoPhong_CoDinh!${CL(5+k)}$5" for k in range(5)]   # chosen weights (Excel)

# ================================================================ 8. BieuDo
ws = wb.create_sheet("BieuDo")
title(ws, "Biểu đồ: 3.500 danh mục ngẫu nhiên, danh mục Sharpe lớn nhất và từng cổ phiếu",
      "Trục X = độ lệch chuẩn năm σ; trục Y = lợi nhuận năm. Dữ liệu từ MoPhong_CoDinh và ThongKe.")
ch = ScatterChart()
ch.title = "Tập danh mục khả thi – 3.500 danh mục (σ, lợi nhuận năm)"
ch.style = 13; ch.height, ch.width = 14, 26
ch.x_axis.title = "Độ lệch chuẩn năm (σ)"; ch.y_axis.title = "Lợi nhuận kỳ vọng năm"
ch.x_axis.number_format = "0%"; ch.y_axis.number_format = "0%"
ch.x_axis.delete = False; ch.y_axis.delete = False
cs = wb["MoPhong_CoDinh"]; tks = wb["ThongKe"]


def scatter_series(xref, yref, name, color, size, symbol="circle"):
    s = Series(yref, xref, title=name)
    s.marker = Marker(symbol=symbol, size=size)
    s.marker.graphicalProperties.solidFill = color
    s.marker.graphicalProperties.line.solidFill = color
    s.graphicalProperties.line.noFill = True
    return s


ch.series.append(scatter_series(Reference(cs, min_col=13, min_row=D0, max_row=D1), Reference(cs, min_col=12, min_row=D0, max_row=D1),
                                "3.500 danh mục", "9DC3E6", 3))
ch.series.append(scatter_series(Reference(cs, min_col=11, min_row=5), Reference(cs, min_col=10, min_row=5),
                                "Danh mục Sharpe lớn nhất", "FF0000", 12, "star"))
ch.series.append(scatter_series(Reference(tks, min_col=2, max_col=6, min_row=7), Reference(tks, min_col=2, max_col=6, min_row=5),
                                "Từng cổ phiếu (" + ", ".join(TK) + ")", "1F3864", 8, "diamond"))
ch.x_axis.scaling.min = 0.15; ch.x_axis.scaling.max = 0.45; ch.y_axis.scaling.min = 0
fix_overlay(ch)
ws.add_chart(ch, "A4")
hdr(ws, 4, 18, ["Điểm", "σ năm", "Lợi nhuận năm"])
put(ws, "R5", "Danh mục Sharpe lớn nhất"); put(ws, "S5", "=MoPhong_CoDinh!K5", PCT); put(ws, "T5", "=MoPhong_CoDinh!J5", PCT)
for k, t in enumerate(TK):
    put(ws, f"R{6+k}", t); put(ws, f"S{6+k}", f"=ThongKe!{CL(2+k)}7", PCT); put(ws, f"T{6+k}", f"=ThongKe!{CL(2+k)}5", PCT)
widths(ws, {"R": 26, "S": 12, "T": 14})

# ================================================================ 9. DanhMuc_0110
ws = wb.create_sheet("DanhMuc_0110")
title(ws, "Mua danh mục tại giá đóng cửa 01/10/2026",
      "Tỷ trọng = danh mục Sharpe lớn nhất (MoPhong_CoDinh). Số CP = ROUNDDOWN(Capital × w / giá, 0) – HOSE cho phép giao dịch lô lẻ.")
hdr(ws, 4, 1, ["Mã CP", "Nhóm", "Chỉ số tham chiếu", "Tỷ trọng mục tiêu w", "Giá 01/10 (nghìn VND)", "Giá (VND)", "Vốn phân bổ (VND)",
               "Số cổ phiếu", "Thành tiền (VND)", "Tỷ trọng thực tế", f"β ({PB})", "w × β", "μ năm"])
for k, t in enumerate(TK):
    r = 5 + k
    put(ws, f"A{r}", t, bold=True); put(ws, f"B{r}", "VN30" if t in VN30_MEMBERS else "Ngoài VN30")
    put(ws, f"C{r}", "VN30-Index" if t in VN30_MEMBERS else "VN-Index")
    put(ws, f"D{r}", f"={W_CELLS[k]}", PCT4)
    put(ws, f"E{r}", f"=TheoDoi!{CL(2+k)}6", PX)
    put(ws, f"F{r}", f"=E{r}*1000", VND)
    put(ws, f"G{r}", f"=Capital*D{r}", VND)
    put(ws, f"H{r}", f"=ROUNDDOWN(Capital*D{r}/F{r},0)", VND, fill=KEY_FILL)
    put(ws, f"I{r}", f"=H{r}*F{r}", VND)
    put(ws, f"J{r}", f"=I{r}/Capital", PCT)
    put(ws, f"K{r}", f"=ThongKe!{CL(2+k)}{10 if PB30 else 8}", NUM4)
    put(ws, f"L{r}", f"=D{r}*K{r}", NUM4)
    put(ws, f"M{r}", f"=ThongKe!{CL(2+k)}5", PCT)
put(ws, "A10", "Tổng", bold=True)
for c, fmt in (("D", PCT4), ("G", VND), ("I", VND), ("J", PCT), ("L", NUM4)):
    put(ws, f"{c}10", f"=SUM({c}5:{c}9)", fmt, bold=True)
summary = [(12, "Vốn đầu tư (VND)", "=Capital", VND),
           (13, "Tổng tiền mua cổ phiếu (VND)", "=I10", VND),
           (14, "Tiền mặt còn lại (VND)", "=Capital-I10", VND),
           (16, "β danh mục β_p = Σ w_i β_i", "=SUMPRODUCT(D5:D9,K5:K9)", NUM4),
           (17, "Rf", "=Rf", PCT),
           (18, "Rm − Rf", "=MRP", PCT),
           (19, "Lợi nhuận kỳ vọng CAPM = Rf + β_p(Rm − Rf)", "=Rf+B16*MRP", PCT),
           (21, "Lợi nhuận kỳ vọng Markowitz SUMPRODUCT(w, μ)", "=SUMPRODUCT(D5:D9,M5:M9)", PCT),
           (22, "σ danh mục (năm)", "=MoPhong_CoDinh!K5", PCT),
           (23, "Sharpe ex-ante", "=(B21-Rf)/B22", NUM4)]
for r, lab, f, fmt in summary:
    put(ws, f"A{r}", lab, bold=True); put(ws, f"B{r}", f, fmt, fill=KEY_FILL if r in (14, 16, 19) else None)
widths(ws, {"A": 46, "B": 18, "C": 16, "D": 15, "E": 14, "F": 12, "G": 16, "H": 12, "I": 16, "J": 12, "K": 11, "L": 10, "M": 10})
ws.freeze_panes = "B5"
SH = [f"DanhMuc_0110!$H${5+k}" for k in range(5)]
CASH = "DanhMuc_0110!$B$14"

# ================================================================ 10. TheoDoi
ws = wb.create_sheet("TheoDoi")
title(ws, "Theo dõi danh mục 01/10/2026 → 30/11/2026 và đánh giá hiệu quả",
      "Giá trị danh mục = Σ số CP × giá × 1000 + tiền mặt. Lợi nhuận ngày = P_t/P_{t−1} − 1. Bảng đánh giá ở cột AC trở đi.")
H0, H1 = 6, 5 + len(hold)            # holding data rows (row H0 = 01/10/2026)
labels = (["Ngày"] + [f"{t} (nghìn)" for t in TK] + ["VN-Index", "VN30-Index", "Giá trị DM (VND)", "DM (=100)", "VN-Index (=100)", "VN30 (=100)",
          "r DM", "r VN-Index", "r VN30", *[f"r {t}" for t in TK], f"r DM − r {PB_SHORT}", "r VN30 − r VNI", *[f"r {t} − r chỉ số" for t in TK]])
hdr(ws, 5, 1, labels)
ws["B4"] = "Giá đóng cửa"; ws["I4"] = "Giá trị & chỉ số = 100"; ws["M4"] = "Lợi nhuận ngày"; ws["U4"] = "Chênh lệch so với chỉ số tham chiếu (cho tracking error)"
for c in ("B4", "I4", "M4", "U4"): ws[c].font = BOLD
for i, (d, row) in enumerate(hold.iterrows()):
    r = H0 + i
    ws.cell(r, 1, d.to_pydatetime()).number_format = DATE
    for k, c in enumerate(COLS):
        ws.cell(r, 2 + k, float(row[c])).number_format = PX if c in TK else "#,##0.00"
    ws.cell(r, 9, "=" + "+".join(f"{CL(2+k)}{r}*1000*{SH[k]}" for k in range(5)) + f"+{CASH}").number_format = VND
    ws.cell(r, 10, f"=I{r}/I${H0}*100").number_format = "0.00"
    ws.cell(r, 11, f"=G{r}/G${H0}*100").number_format = "0.00"
    ws.cell(r, 12, f"=H{r}/H${H0}*100").number_format = "0.00"
    if r > H0:
        for col, src in zip(range(13, 21), ["I", "G", "H"] + [CL(2 + k) for k in range(5)]):
            ws.cell(r, col, f"={src}{r}/{src}{r-1}-1").number_format = PCT
        ws.cell(r, 21, f"=M{r}-{'O' if PB30 else 'N'}{r}").number_format = PCT
        ws.cell(r, 22, f"=O{r}-N{r}").number_format = PCT
        for k, t in enumerate(TK):
            ws.cell(r, 23 + k, f"={CL(16+k)}{r}-{'O' if t in VN30_MEMBERS else 'N'}{r}").number_format = PCT
a, b = H0 + 1, H1


def rg(col):
    return f"${col}${a}:${col}${b}"


# --- summary: portfolio, VN-Index, VN30-Index (portfolio benchmark = PB)
SC = "AC"
hdr(ws, 5, 29, ["Chỉ tiêu", "Danh mục", "VN-Index", "VN30-Index"])
spec = {  # col letter for (value, return, diff)
    "AD": ("I", "M", "U"), "AE": ("G", "N", None), "AF": ("H", "O", "V")}
rowsS = ["Chỉ số tham chiếu", "Giá trị đầu 01/10/2026", "Giá trị cuối 30/11/2026", "HPR = V_cuối/V_đầu − 1", "Số ngày (lịch)",
         "EAR = (1+HPR)^(365/ngày) − 1", "σ năm = STDEV.S × √252", "β trong kỳ = SLOPE(r, r_chỉ số TC)", "Sharpe = (EAR − Rf)/σ",
         "Treynor = (EAR − Rf)/β", "β_p ex-ante = Σ w β (trước 01/10)", "LN kỳ vọng CAPM = Rf + β_p(Rm − Rf)",
         "Jensen α = EAR − [Rf + β_p(Rm − Rf)]", "Tracking error = STDEV.S(r − r_chỉ số TC) × √252", "Information ratio = (EAR − EAR_chỉ số TC)/TE"]
for i, lab in enumerate(rowsS):
    put(ws, f"AC{6+i}", lab, bold=True)
for col, (v, ret, dif) in spec.items():
    put(ws, f"{col}6", PB if col == "AD" else "VN-Index")
    put(ws, f"{col}7", f"={v}{H0}", VND if v == "I" else "#,##0.00")
    put(ws, f"{col}8", f"={v}{H1}", VND if v == "I" else "#,##0.00")
    put(ws, f"{col}9", f"={col}8/{col}7-1", PCT, fill=KEY_FILL)
    put(ws, f"{col}10", f"=$A${H1}-$A${H0}", "0")
    put(ws, f"{col}11", f"=(1+{col}9)^(365/{col}10)-1", PCT, fill=KEY_FILL)
    put(ws, f"{col}12", f"=_xlfn.STDEV.S({rg(ret)})*SQRT(Days252)", PCT)
    put(ws, f"{col}13", f"=SLOPE({rg(ret)},{rg('O' if (col == 'AD' and PB30) else 'N')})", NUM4)
    put(ws, f"{col}14", f"=({col}11-Rf)/{col}12", NUM4, fill=KEY_FILL)
    put(ws, f"{col}15", f"=({col}11-Rf)/{col}13", PCT, fill=KEY_FILL)
    put(ws, f"{col}19", f"=_xlfn.STDEV.S({rg(dif)})*SQRT(Days252)" if dif else 0, PCT)
    put(ws, f"{col}20", f"=({col}11-${'AF' if (col == 'AD' and PB30) else 'AE'}$11)/{col}19" if dif else "—", NUM4, fill=KEY_FILL if col == "AD" else None)
put(ws, "AD16", "=DanhMuc_0110!B16", NUM4)
put(ws, "AD17", "=DanhMuc_0110!B19", PCT)
put(ws, "AD18", "=AD11-AD17", PCT, fill=KEY_FILL)
for col in ("AE", "AF"):
    for r in (16, 17, 18): put(ws, f"{col}{r}", "—")

# --- per stock vs own benchmark
put(ws, "AC22", "Từng cổ phiếu so với chỉ số tham chiếu (mã VN30 → VN30-Index; mã ngoài VN30 → VN-Index)", bold=True)
hdr(ws, 23, 29, ["Mã CP", "Chỉ số tham chiếu", "Giá mua (VND)", "Giá cuối (VND)", "HPR", "EAR", "HPR chỉ số", "EAR chỉ số",
                 "Vượt trội HPR", "Vượt trội EAR", "σ năm", "β trong kỳ (vs chỉ số TC)", "Sharpe", "Tracking error", "Information ratio",
                 "Số CP", "Đóng góp vào HPR DM"])
for k, t in enumerate(TK):
    r = 24 + k
    pc, rc, dc = CL(2 + k), CL(16 + k), CL(23 + k)
    bcol, bret, bsum = ("H", "O", "AF") if t in VN30_MEMBERS else ("G", "N", "AE")
    put(ws, f"AC{r}", t, bold=True)
    put(ws, f"AD{r}", "VN30-Index" if t in VN30_MEMBERS else "VN-Index")
    put(ws, f"AE{r}", f"={pc}{H0}*1000", VND)
    put(ws, f"AF{r}", f"={pc}{H1}*1000", VND)
    put(ws, f"AG{r}", f"=AF{r}/AE{r}-1", PCT)
    put(ws, f"AH{r}", f"=(1+AG{r})^(365/$AD$10)-1", PCT)
    put(ws, f"AI{r}", f"={bsum}9", PCT)
    put(ws, f"AJ{r}", f"={bsum}11", PCT)
    put(ws, f"AK{r}", f"=AG{r}-AI{r}", PCT, fill=KEY_FILL)
    put(ws, f"AL{r}", f"=AH{r}-AJ{r}", PCT, fill=KEY_FILL)
    put(ws, f"AM{r}", f"=_xlfn.STDEV.S({rg(rc)})*SQRT(Days252)", PCT)
    put(ws, f"AN{r}", f"=SLOPE({rg(rc)},{rg(bret)})", NUM4)
    put(ws, f"AO{r}", f"=(AH{r}-Rf)/AM{r}", NUM4)
    put(ws, f"AP{r}", f"=_xlfn.STDEV.S({rg(dc)})*SQRT(Days252)", PCT)
    put(ws, f"AQ{r}", f"=(AH{r}-AJ{r})/AP{r}", NUM4)
    put(ws, f"AR{r}", f"={SH[k]}", VND)
    put(ws, f"AS{r}", f"=AR{r}*(AF{r}-AE{r})/Capital", PCT)
put(ws, "AC29", "Tổng đóng góp (= HPR danh mục)", bold=True); put(ws, "AS29", "=SUM(AS24:AS28)", PCT, bold=True)

lc = LineChart()
lc.title = "Danh mục vs VN-Index vs VN30-Index (01/10/2026 = 100)"
lc.height, lc.width = 11, 24
lc.y_axis.title = "Chỉ số (01/10/2026 = 100)"; lc.x_axis.title = "Ngày"
lc.x_axis.number_format = "dd/mm"; lc.x_axis.delete = False; lc.y_axis.delete = False
lc.y_axis.scaling.min = 75; lc.y_axis.scaling.max = 110
lc.add_data(Reference(ws, min_col=10, max_col=12, min_row=5, max_row=H1), titles_from_data=True)
lc.set_categories(Reference(ws, min_col=1, min_row=H0, max_row=H1))
for s, color in zip(lc.series, ["C00000", "1F3864", "70AD47"]):
    s.graphicalProperties.line.solidFill = color; s.graphicalProperties.line.width = 22000; s.smooth = False
fix_overlay(lc)
ws.add_chart(lc, "AC31")
widths(ws, {"A": 11, **{CL(k): 11 for k in range(2, 9)}, "I": 15, "J": 10, "K": 10, "L": 10,
            **{CL(k): 10 for k in range(13, 28)}, "AC": 44, **{CL(k): 13 for k in range(30, 46)}})
ws.freeze_panes = f"B{H0}"

for sh in wb.worksheets:
    sh.sheet_view.zoomScale = 90
wb.calculation.fullCalcOnLoad = True
wb.save(OUT)
print("saved", OUT, "| price source:", src_note, "| est rows", len(est), "hold rows", len(hold))
