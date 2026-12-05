"""Final Excel model (05/12/2026) built on the group's template BUS520_Group01_Portfolio_Model.xlsx.
Same tabs and layout; final version only: BMP-NT2-MWG-HPG (DGW, PC1 = alternates), Week 5 method (100% stocks,
frontier point at E(r) = 15% with minimum sigma, max 40%/stock), review 02/11 = GMVP with data to 30/10.
Every cell that was changed or added compared with the group's file is filled yellow (FFFF00).
usage: uv run --with openpyxl --with pandas python build_final_model.py"""
import os, json, datetime as dt
import openpyxl, pandas as pd
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from copy import copy

HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE)
TPL = os.path.join(B, "templates", "TPL_BUS520_Group01_Portfolio_Model.xlsx")
OUT = os.path.join(B, "final", "BUS520_Group01_Portfolio_Model_Final.xlsx")
S = json.load(open(os.path.join(B, "analysis", "v4_summary.json"), encoding="utf-8"))
SCR = pd.read_csv(os.path.join(B, "analysis", "v4_screen.csv"))
COMB = pd.read_csv(os.path.join(B, "analysis", "v4_combos.csv")); MAXR = pd.read_csv(os.path.join(B, "analysis", "v4_maxret.csv"))
SLOTS = ["BMP", "NT2", "MWG", "HPG", "DGW", "PC1"]; HELD = SLOTS[:4]
px = pd.read_csv(os.path.join(B, "data", "prices_oct2026.csv"), index_col=0, parse_dates=True)[["VNINDEX", "VN30"] + SLOTS].ffill()
px = px.loc["2023-10-02":"2026-11-30"]

Y = PatternFill("solid", fgColor="FFFFFF00")
NAVY = Font(bold=True, color="FF1F3864"); GREY = Font(color="FF595959"); GREEN = Font(color="FF008000"); BLUE = Font(color="FF0000FF")
wb = openpyxl.load_workbook(TPL)
for n in [s for s in wb.sheetnames if s.startswith("V4_")]:
    del wb[n]

def put(ws, addr, val, fmt=None, font=None, mark=True, wrap=False):
    c = ws[addr]; c.value = val
    if fmt: c.number_format = fmt
    if font: c.font = copy(font)
    if mark: c.fill = Y
    if wrap: c.alignment = Alignment(wrap_text=True, vertical="top")
    return c

def hdr_style(ws, addr, src):
    """copy the template header style (navy fill, white bold) from src, then mark yellow text-free? keep navy, add yellow border-free marker via font"""
    c = ws[addr]; s = ws[src]
    c.font = copy(s.font); c.fill = copy(s.fill); c.alignment = copy(s.alignment); c.border = copy(s.border)

# ======================================================================= README
ws = wb["README"]
for r in range(1, 80):
    ws.cell(r, 2).value = None; ws.cell(r, 2).fill = PatternFill(); ws.cell(r, 2).font = Font()
lines = [
    ("BUS 520 – MÔ HÌNH DANH MỤC NHÓM 01 (bản cuối 05/12/2026: Bước 3, Bước 4, Dashboard)", "title"),
    ("Danh mục cuối: BMP – NT2 – MWG – HPG, 100% cổ phiếu, hình thành 01/10/2026, review 02/11/2026, đánh giá đến 30/11/2026. DGW, PC1 là mã dự phòng (mặc định 'Không' trên Dashboard).", "red"),
    ("", None),
    ("QUY ƯỚC MÀU", "h"),
    ("Ô nền vàng, chữ xanh dương = ô nhóm cần nhập / thay đổi. Chữ đen = công thức, không sửa. Chữ xanh lá = liên kết từ sheet khác.", None),
    ("Ô nền vàng, chữ đen = phần đã SỬA hoặc BỔ SUNG so với file cũ của nhóm (công thức, nhãn, khối mới, sheet Combos). Tab nền vàng = sheet mới.", "new"),
    ("", None),
    ("CÁC SHEET", "h"),
    ("Inputs – mã cổ phiếu, ngành, vốn, các mốc ngày, phí, thuế, lợi nhuận mục tiêu và các ràng buộc rủi ro của IPS.", None),
    ("Prices – giá đóng cửa điều chỉnh theo ngày (VNDirect): cột A ngày, B VN-Index, C VN30, D–I sáu mã.", None),
    ("Returns – lợi suất ngày, tự tính từ Prices.", None),
    ("Stats – E(r) = (1 + TB lợi suất ngày)^252 − 1 (như Excel Week 5), σ, beta, ma trận hiệp phương sai, tương quan trong khoảng ước lượng (Inputs C5:C6).", "new"),
    ("MonteCarlo – 2.000 danh mục tỷ trọng ngẫu nhiên RAND()/SUM (Week 5). Cột R, W mới: đánh dấu danh mục có E(r) ≥ mục tiêu và σ ≤ σ tối đa.", "new"),
    ("Optimal – GMVP, tangency, ĐIỂM FRONTIER TẠI E(r) MỤC TIÊU (σ nhỏ nhất – phương pháp của thầy), danh mục của khách từ Solver, review 02/11.", "new"),
    ("Holding – Bước 4: mô phỏng nắm giữ 01/10–30/11/2026, số cổ phiếu làm tròn xuống, tái cân bằng tại review, phí môi giới và thuế bán.", "new"),
    ("Performance – HPR, EAR, Sharpe, Treynor, Jensen's α, Information Ratio, max drawdown cho danh mục, VN-Index, VN30; đối chứng không review.", "new"),
    ("Dashboard – bảng điều khiển stress test + biểu đồ: dùng sheet này để demo khi thuyết trình.", None),
    ("SectorScreen – Bước 2: chấm điểm 13 ngành + bằng chứng vĩ mô của bản cuối. StockScreen – Bước 3: sàng lọc chất lượng và định giá (P/E, k, PVGO).", "new"),
    ("Combos – Bước 3 (mới): 9 tổ hợp 4 mã từ 6 ứng viên, σ nhỏ nhất tại E(r) = 15% và E(r) tối đa với σ < 25%.", "new"),
    ("", None),
    ("CÁCH DÙNG", "h"),
    ("1. Dashboard: đổi E(r) mục tiêu, tỷ trọng tối đa mỗi mã, σ tối đa, R_f, ERP, sốc E(r), bật/tắt mã → frontier và điểm mục tiêu (Monte Carlo) cập nhật ngay; F9 = mẫu mới.", None),
    ("2. Số chính xác cho báo cáo: Optimal dòng 65, Data > Solver: Min σ (L65), K65 = E(r) mục tiêu, tổng = 1, 0 ≤ w ≤ 40%. Kết quả đã điền sẵn (khớp Python SLSQP).", "new"),
    ("3. Holding dòng 4 lấy tỷ trọng từ Optimal dòng 18; dòng 5 = tỷ trọng GMVP tại review (Optimal khối REVIEW). Performance và Dashboard tự tính.", "new"),
    ("4. Review 02/11: đổi Inputs C6 thành 30/10/2026 rồi chạy Solver Min σ (bỏ ràng buộc E(r)) để ra GMVP; đổi lại 30/09/2026 sau khi chép kết quả.", "new"),
    ("", None),
    ("LƯU Ý", "h"),
    ("• Kỳ 01/10–30/11/2026 có 42 phiên. Mua tại giá đóng cửa 01/10; tổng lợi nhuận tính trên vốn 200 triệu nên đã gồm phí mua; không trừ phí bán cuối kỳ vì danh mục tiếp tục nắm giữ 22 tháng.", "new"),
    ("• Beta dùng cho Jensen = Σ wᵢ·βᵢ trước ngày đầu tư (theo thầy). Treynor dùng beta thực tế trong kỳ. EAR = (1 + HPR)^(365/60) − 1; số năm hoá từ 2 tháng chỉ mang tính tham khảo.", "new"),
    ("• Không gửi tiết kiệm: tiền lẻ còn lại do làm tròn số cổ phiếu để ở tài khoản, lãi 0%.", "new"),
    ("", None),
    ("NGUỒN CÁC GIÁ TRỊ MẶC ĐỊNH", "h"),
    ("R_f 4,55%: lãi suất trúng thầu TPCP 15 năm, phiên 15 năm gần nhất trước 01/10/2026 (tháng 8/2026) – Báo Đấu thầu 17/09/2026: baodauthau.vn/huy-dong-hon-27756-ty-dong-trai-phieu-chinh-phu-qua-dau-thau-trong-thang-8-post207553.html", "new"),
    ("R_m − R_f 3,72%: Damodaran, country risk premium Việt Nam (Ba2), bản cập nhật tháng 7/2026 (ctrypremJuly26.xlsx) – bản mới nhất công bố trước ngày đầu tư.", "new"),
    ("Phí môi giới 0,15%/chiều: mức trung bình ngành (Saigon Times/Tuổi Trẻ 19/07/2026). Thuế bán 0,1% giá chuyển nhượng (thuế TNCN).", "new"),
    ("", None),
    ("DỮ LIỆU", "h"),
    ("Nguồn: VNDirect (dchart API) – giá đóng cửa ĐIỀU CHỈNH; cổ phiếu VND/cp, chỉ số tính bằng điểm; lấy ngày 05/12/2026. Phiên thiếu điền bằng giá phiên trước.", "new"),
    ("Chỉ số tài chính (P/E, ROE, thanh khoản…): VNDirect finfo API, số liệu tại 30/09/2026 (báo cáo tài chính đến 30/06/2026).", "new"),
]
for i, (t, k) in enumerate(lines, start=1):
    c = ws.cell(i, 2, t or None)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    if k == "title": c.font = Font(bold=True, size=14, color="FF1F3864")
    elif k == "h": c.font = copy(NAVY)
    elif k == "red": c.font = Font(bold=True, color="FFC00000")
    if k == "new": c.fill = Y

# ======================================================================= Inputs
ws = wb["Inputs"]
put(ws, "C5", dt.datetime(2023, 10, 1), mark=False)
put(ws, "D5", "3 năm trước ngày đầu tư: 01/10/2023–30/09/2026 (745 lợi suất ngày)", font=GREY)
put(ws, "D11", "0,15% mỗi chiều – mức trung bình ngành (Saigon Times/Tuổi Trẻ, 19/07/2026)", font=GREY)
put(ws, "D12", "0,1% giá chuyển nhượng mỗi lần bán (thuế TNCN)", font=GREY, mark=False)
put(ws, "B13", "Ngành theo dõi tỷ trọng 1")
put(ws, "C13", "Thép & xây dựng", mark=False)
put(ws, "D13", "IPS bản cuối: không giới hạn tỷ trọng ngành (Dashboard B7 = 100%), chỉ tối đa 2 mã/ngành", font=GREY)
put(ws, "B15", "Ngành theo dõi tỷ trọng 2")
put(ws, "C15", "Bán lẻ", mark=False)
put(ws, "D15", "BMP (ống nhựa, vật liệu xây dựng) và HPG (thép) cùng thuộc chủ đề đầu tư công", font=GREY)
rows = [("BMP", "Thép & xây dựng", "Vật liệu xây dựng (ống nhựa PVC), hưởng lợi đầu tư công: P/E 9,1x < TB 5 năm 11,3x; ROE 42,6%; EPS +12,8%; PVGO/P −60%; thanh khoản 9,9 tỷ/ngày"),
        ("NT2", "Điện", "Điện khí (không than): P/E 5,1x < TB 5 năm 19,7x; ROE 25,9%; EPS +160%; PVGO/P −168%"),
        ("MWG", "Bán lẻ", "Bán lẻ: P/E 10,8x < TB 5 năm 46,2x; ROE 28,7%; EPS +105%; PVGO/P −2%"),
        ("HPG", "Thép & xây dựng", "Thép: P/E 7,3x < TB 5 năm 26,3x; ROE 17,2%; EPS +57%; PVGO/P −67%"),
        ("DGW", "Bán lẻ", "Dự phòng (đạt sàng lọc): P/E 12,0x < TB 5 năm 18,2x; ROE 23,5%; σ 39,1% – tổ hợp có DGW có σ cao hơn"),
        ("PC1", "Thép & xây dựng", "Dự phòng (đạt sàng lọc): xây lắp – năng lượng, P/E 7,4x < TB 5 năm 21,1x; ROE 13,0%; σ 38,8% cao")]
for i, (t, s, why) in enumerate(rows):
    r = 18 + i
    ws.cell(r, 2).value = t; ws.cell(r, 3).value = s; ws.cell(r, 4).value = why
put(ws, "B25", "RÀNG BUỘC RỦI RO CỦA IPS (bổ sung)", font=NAVY)
extra = [("σ tối đa của danh mục (năm)", "=Dashboard!B8", "0.0%", "IPS: σ < 25%; chỉnh trên Dashboard B8", GREEN),
         ("Ngưỡng lỗ trong 1 năm", 0.15, "0.0%", "IPS: lỗ quá 15% trong 1 năm …", BLUE),
         ("Xác suất tối đa của mức lỗ đó", 0.15, "0.0%", "… với xác suất ≤ 15% (xấp xỉ phân phối chuẩn)", BLUE),
         ("Thanh khoản tối thiểu (tỷ VND/ngày, TB 20 phiên)", 9, "0", "Nhóm quyết định 05/12/2026 (không phải chuẩn công bố); vị thế lớn nhất 80 triệu < 1% giá trị giao dịch/ngày", BLUE),
         ("Số mã tối đa mỗi ngành", 2, "0", "4 mã trong 3–4 ngành", BLUE),
         ("Loại trừ", "Thuốc lá, cờ bạc, khai thác than và nhiệt điện than, chủ đầu tư BĐS nhà ở; PVT (dầu khí – tàu chở dầu)", None, "POW loại vì nhiệt điện than ~30% sản lượng", BLUE)]
for i, (lab, v, f, note, fnt) in enumerate(extra):
    r = 26 + i
    put(ws, f"B{r}", lab); put(ws, f"C{r}", v, fmt=f, font=fnt); put(ws, f"D{r}", note, font=GREY)

# ======================================================================= Prices
ws = wb["Prices"]
st = {col: copy(ws[f"{col}2"]._style) for col in "ABCDEFGHI"}
for r in range(2, 1002):
    for col in "ABCDEFGHIK":
        ws[f"{col}{r}"].value = None
for i, (d, row) in enumerate(px.iterrows(), start=2):
    ws[f"A{i}"].value = d.to_pydatetime(); ws[f"A{i}"]._style = copy(st["A"])
    for j, k in enumerate(["VNINDEX", "VN30"] + SLOTS):
        col = "BCDEFGHI"[j]; v = float(row[k]) * (1000 if k in SLOTS else 1)
        ws[f"{col}{i}"].value = round(v, 2); ws[f"{col}{i}"]._style = copy(st[col])
put(ws, "K1", "Giá đóng cửa điều chỉnh từ VNDirect (VND/cp; chỉ số tính bằng điểm). Lấy ngày 05/12/2026.", font=Font(bold=True))
put(ws, "K2", "Phiên thiếu dữ liệu điền bằng giá phiên trước. 01/10–30/11/2026 có 42 phiên.", font=GREY)

# ======================================================================= Stats
ws = wb["Stats"]
put(ws, "E10", "E(r) lịch sử (năm) = (1+TB)^252 − 1", mark=True)
for r in range(11, 19):
    put(ws, f"E{r}", f"=(1+D{r})^$C$8-1", fmt="0.0%")
put(ws, "A19", "E(r) lịch sử = (1 + TB lợi suất ngày)^252 − 1 như Excel Week 5. E(r) dùng = E(r) cơ sở (lịch sử hoặc CAPM, chọn ở Dashboard) + sốc. σ dùng = σ × hệ số nhân độ biến động.", font=GREY)

# ======================================================================= Dashboard
ws = wb["Dashboard"]
put(ws, "A2", "Đổi ô vàng → frontier và điểm danh mục tại E(r) mục tiêu (Monte Carlo) cập nhật ngay. F9 = lấy mẫu Monte Carlo mới.")
put(ws, "A5", "E(r) mục tiêu của khách (IPS 15%)"); put(ws, "B5", 0.15, fmt="0.0%", mark=False)
ws["B5"].fill = copy(ws["B6"].fill); ws["B5"].font = copy(ws["B6"].font)
put(ws, "B7", 1.0, fmt="0%", mark=False); ws["B7"].fill = copy(ws["B6"].fill)
put(ws, "C7", "IPS bản cuối: không giới hạn ngành (100%), tối đa 2 mã/ngành", font=GREY)
put(ws, "A8", "σ tối đa của danh mục (IPS)"); put(ws, "B8", 0.25, fmt="0.0%", mark=False)
ws["B8"].fill = copy(ws["B6"].fill); ws["B8"].font = copy(ws["B6"].font)
put(ws, "B10", 0.0455, fmt="0.00%", mark=False); put(ws, "C10", "TPCP 15 năm, tháng 8/2026", font=GREY)
put(ws, "B11", 0.0372, fmt="0.00%", mark=False); put(ws, "C11", "Damodaran CRP Việt Nam, 7/2026", font=GREY)
for r, v in zip(range(16, 22), ["Có", "Có", "Có", "Có", "Không", "Không"]):
    ws[f"B{r}"].value = v
put(ws, "A22", "Ví dụ stress test: sốc −5% cho BMP (giá PVC tăng) hoặc bật DGW/PC1 để thay một mã; tăng hệ số nhân độ biến động lên 1,3.", font=GREY)
# validations: B5 decimal 0-1, B8 decimal 0-1, list only for B16:B21
dvs = ws.data_validations.dataValidation
for d in list(dvs):
    if str(d.sqref) in ("B5", "B8 B16:B21"):
        dvs.remove(d)
for sq, kind in (("B5", "dec"), ("B8", "dec"), ("B16:B21", "list")):
    d = DataValidation(type="decimal", operator="between", formula1="0", formula2="1") if kind == "dec" else DataValidation(type="list", formula1='"Có,Không"')
    d.add(sq); ws.add_data_validation(d)
put(ws, "A29", "Điểm mục tiêu live (Monte Carlo) – σ"); put(ws, "B29", "=Optimal!K10", fmt="0.0%")
put(ws, "A30", "Danh mục khách (Solver) – E(r)"); put(ws, "A31", "Danh mục khách (Solver) – σ")
put(ws, "A34", "Danh mục khách – P(lỗ > 15% trong 1 năm)"); put(ws, "B34", "=Optimal!C14", fmt="0.0%")
put(ws, "A42", "Tiền gửi (không dùng)")
put(ws, "A55", "=Performance!B22"); put(ws, "B55", "=Performance!C22", fmt="0.0%"); put(ws, "C55", "=Performance!D22", fmt="0.0%"); put(ws, "D55", "=Performance!E22", fmt="0.0%")
put(ws, "A56", "Tổng lợi nhuận DM tính trên vốn 200 triệu: đã trừ phí mua và phí, thuế tái cân bằng; không trừ phí bán vì danh mục tiếp tục nắm giữ.", font=GREY)
from openpyxl.chart.series import SeriesLabel
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.chart.marker import Marker
for ch in ws._charts:
    if type(ch).__name__ == "ScatterChart":
        for s in ch.series:
            if s.tx is not None and getattr(s.tx, "v", None) == "CAL":
                s.tx = SeriesLabel(v="E(r) mục tiêu (15%)")
                s.marker = Marker(symbol="none")
                s.graphicalProperties = GraphicalProperties(ln=LineProperties(solidFill="C00000", w=28575, prstDash="dash"))
    else:   # bar / line charts: the round trip leaves empty axis titles that Excel shows as "None"
        ch.x_axis.title = None; ch.y_axis.title = None
        ch.x_axis.tickLblPos = "low"

# ======================================================================= MonteCarlo
ws = wb["MonteCarlo"]
put(ws, "A2", "Nhấn F9 để lấy mẫu lại. 'Hợp lệ' (U) = thoả tỷ trọng tối đa mỗi mã (và mỗi ngành). Cột R, W: danh mục hợp lệ có E(r) ≥ mục tiêu và σ ≤ σ tối đa → điểm mục tiêu = σ nhỏ nhất trong nhóm này.")
put(ws, "Q3", 1, mark=False); put(ws, "R3", "1 = RAND()/SUM như Excel Week 5 của thầy; 2–5 = trải rộng hơn")
put(ws, "R7", "E ≥ mục tiêu & σ ≤ σ max"); put(ws, "W7", "σ điểm mục tiêu")
for r in range(8, 2008):
    ws[f"R{r}"].value = f"=IF(AND(O{r}>=Dashboard!$B$5,P{r}<=Dashboard!$B$8),1,0)"
    ws[f"W{r}"].value = f"=IF(AND(U{r}=1,R{r}=1),P{r},99)"
    ws[f"W{r}"].number_format = "0.0%"

# ======================================================================= Optimal
ws = wb["Optimal"]
W = S["formation"]["weights"]; WR = S["review"]["weights"]
put(ws, "B10", "Điểm frontier tại E(r) mục tiêu, σ nhỏ nhất (Week 5) – live")
put(ws, "C10", '=IF(COUNTIF(MonteCarlo!$W$8:$W$2007,"<99")=0,1,MATCH(MIN(MonteCarlo!$W$8:$W$2007),MonteCarlo!$W$8:$W$2007,0))')
put(ws, "B12", "DANH MỤC CỦA KHÁCH = điểm trên frontier có E(r) = mục tiêu và σ nhỏ nhất; 100% cổ phiếu, không gửi tiết kiệm (tỷ trọng chính xác từ Solver, dòng 65)", font=NAVY)
put(ws, "B13", "σ ≤ σ tối đa của IPS?"); put(ws, "C13", '=IF(L18<=Dashboard!$B$8,"Đạt","Không đạt")')
put(ws, "B14", "P(lỗ > 15% trong 1 năm) = NORM.DIST(−15%; E; σ)"); put(ws, "C14", "=_xlfn.NORM.DIST(-Inputs!$C$27,K18,L18,TRUE)", fmt="0.0%")
put(ws, "B15", "Kiểm tra CAPM: R_f + β_p × (R_m − R_f)"); put(ws, "C15", "=Dashboard!$B$10+N18*Dashboard!$B$11", fmt="0.0%")
put(ws, "J17", "Tiền gửi (không dùng)")
put(ws, "B18", "DANH MỤC CỦA KHÁCH (từ Solver dòng 65; Holding dòng 4 lấy dòng này)")
for j, col in enumerate("DEFGHI"):
    put(ws, f"{col}18", f"={col}65", fmt="0.0%")
put(ws, "J18", 0, fmt="0.0%"); put(ws, "K18", "=K65", fmt="0.0%"); put(ws, "L18", "=L65", fmt="0.0%")
put(ws, "M18", "=IF(L18>0,(K18-Dashboard!$B$10)/L18,0)", fmt="0.00"); put(ws, "N18", "=SUMPRODUCT(D18:I18,$D$6:$I$6)", fmt="0.00")
put(ws, "B57", "ĐƯỜNG E(r) MỤC TIÊU (đánh dấu trên biểu đồ frontier)", font=NAVY)
put(ws, "B59", "Từ GMVP"); put(ws, "C59", "=K8", fmt="0.0%"); put(ws, "D59", "=Dashboard!$B$5", fmt="0.0%")
put(ws, "B60", "Đến σ lớn nhất (hợp lệ)"); put(ws, "C60", "=C22", fmt="0.0%"); put(ws, "D60", "=Dashboard!$B$5", fmt="0.0%")
put(ws, "B62", "SOLVER – ĐIỂM FRONTIER CHÍNH XÁC TẠI E(r) MỤC TIÊU, σ NHỎ NHẤT (kết quả chính của báo cáo)", font=NAVY)
for j, col in enumerate("DEFGHI"):
    t = SLOTS[j]; put(ws, f"{col}65", round(W.get(t, 0.0), 6), fmt="0.00%", font=BLUE)
notes = ["Cách chạy: Data > Solver (bật trong File > Options > Add-ins > Solver Add-in nếu chưa có).",
         "Set Objective: $L$65 – Min.   By Changing: $D$65:$I$65.   Solving Method: GRG Nonlinear.",
         "Ràng buộc: $J$65 = 1;  $K$65 = Dashboard!$B$5 (15%);  $D$65:$I$65 >= 0;  $D$65:$I$65 <= Dashboard!$B$6 (40%);  mã 'Không' trên Dashboard đặt = 0.",
         f"Kết quả đã điền (khớp Python SLSQP): BMP {W['BMP']:.2%} / NT2 {W['NT2']:.2%} / MWG {W['MWG']:.2%} / HPG {W['HPG']:.2%}; E(r) 15,00%; σ {S['formation']['sigma']:.2%}.",
         "Review 02/11: đổi Inputs C6 = 30/10/2026, bỏ ràng buộc $K$65, chạy Min σ → GMVP; chép kết quả vào khối REVIEW và Holding dòng 5, rồi trả Inputs C6 về 30/09/2026."]
for i, t in enumerate(notes):
    put(ws, f"B{67 + i}", t.replace(".", ",", 0))
# review block
put(ws, "B73", "REVIEW 02/11/2026 – GMVP CỦA 4 MÃ ĐANG GIỮ, DỮ LIỆU 31/10/2023–30/10/2026 (kết quả Solver/Python, giá trị)", font=NAVY)
put(ws, "B74", "Mã")
for j, col in enumerate("DEFGHI"):
    put(ws, f"{col}74", f"=Inputs!B{18 + j}", font=GREEN)
    put(ws, f"{col}75", round(WR.get(SLOTS[j], 0.0), 6), fmt="0.00%", font=BLUE)
    put(ws, f"{col}76", (S["review"]["mu"].get(SLOTS[j]) if SLOTS[j] in HELD else None), fmt="0.0%")
put(ws, "B75", "Tỷ trọng GMVP tại review (Holding dòng 5 lấy dòng này)")
put(ws, "B76", "E(r) từng mã ước lượng lại đến 30/10/2026")
rv = S["review"]
for i, (lab, v) in enumerate([("E(r) của GMVP mới", rv["E(r)"]), ("σ của GMVP mới", rv["sigma"]), ("P(lỗ > 15% trong 1 năm)", rv["P(loss>15%)"]),
                              ("Tỷ trọng cũ, ước lượng lại – E(r)", rv["old weights re-estimated"]["E(r)"]), ("Tỷ trọng cũ, ước lượng lại – σ", rv["old weights re-estimated"]["sigma"])]):
    put(ws, f"B{77 + i}", lab); put(ws, f"C{77 + i}", round(v, 6), fmt="0.00%")
put(ws, "B82", "Lý do: khách có thai → giảm khẩu vị rủi ro → chuyển về điểm σ nhỏ nhất của cùng 4 mã. σ chỉ giảm 20,64% → 20,62% vì tỷ trọng cũ đã gần GMVP; muốn giảm nhiều hơn phải có tiền gửi, phương pháp Week 5 không dùng.", font=GREY, wrap=False)

# ======================================================================= Holding
ws = wb["Holding"]
put(ws, "I3", "Tiền mặt dư")
for j, col in enumerate("CDEFGH"):
    put(ws, f"{col}4", f"=Optimal!{'DEFGHI'[j]}18", fmt="0.00%")
    put(ws, f"{col}5", f"=Optimal!{'DEFGHI'[j]}75", fmt="0.00%")
put(ws, "I4", 0, fmt="0.00%"); put(ws, "I5", 0, fmt="0.00%")
put(ws, "B6", "Dòng 4 = danh mục khách (Optimal dòng 18); dòng 5 = GMVP tại review (Optimal dòng 75). 100% cổ phiếu, không gửi tiết kiệm.", font=GREY)
put(ws, "B12", "Lãi tiền mặt dư theo ngày (0% – không gửi tiết kiệm)"); put(ws, "C12", 0, fmt="0.0000%")
put(ws, "B17", "Số cổ phiếu giai đoạn 1 (làm tròn xuống, sau phí mua); cột I = tiền mặt dư")
for col in "CDEFGH":
    put(ws, f"{col}17", f"=ROUNDDOWN($C$13*{col}4/(1+Inputs!$C$11)/{col}16,0)", fmt="#,##0")
put(ws, "I17", "=$C$13-SUMPRODUCT(C17:H17,C16:H16)*(1+Inputs!$C$11)", fmt="#,##0")
put(ws, "B20", "Giá trị mục tiêu giai đoạn 2 (VND) = số CP mới × giá; cột I = tiền mặt sau giao dịch")
for col in "CDEFGH":
    put(ws, f"{col}20", f"={col}24*{col}18", fmt="#,##0")
put(ws, "I20", "=$J$19-SUM(C20:H20)-$J$22", fmt="#,##0")
put(ws, "B24", "Số cổ phiếu giai đoạn 2 (làm tròn xuống, sau phí); cột I = tiền mặt dư")
for col in "CDEFGH":
    put(ws, f"{col}24", f"=ROUNDDOWN($J$19*{col}5/{col}18/(1+Inputs!$C$11),0)", fmt="#,##0")
put(ws, "I24", "=I20", fmt="#,##0")
put(ws, "C29", "=SUMPRODUCT(C17:H17,C16:H16)*Inputs!C11", fmt="#,##0")
put(ws, "B31", "Phí + thuế nếu bán hết cuối kỳ (tham khảo – không trừ vì tiếp tục nắm giữ 22 tháng)")
put(ws, "B32", "Giá trị cuối kỳ (sau phí mua, phí và thuế tái cân bằng)"); put(ws, "C32", "=INDEX(K36:K77,$C$10)", fmt="#,##0")
put(ws, "D10", '=IF(C10<>42,"Lưu ý: số phiên khác 42 – thêm/bớt dòng ở bảng dưới","")')
for col, t in zip("UVWXYZ", ["Đỉnh giá trị DM", "Drawdown DM", "Đỉnh VN-Index", "Drawdown VN-Index", "Đỉnh VN30", "Drawdown VN30"]):
    hdr_style(ws, f"{col}35", "T35"); ws[f"{col}35"].value = t; ws[f"{col}35"].fill = Y; ws[f"{col}35"].font = Font(bold=True)
for r in range(36, 78):
    for a, b_, src in (("U", "V", "K"), ("W", "X", "C"), ("Y", "Z", "D")):
        ws[f"{a}{r}"].value = f'=IF($B{r}="","",{src}{r})' if r == 36 else f'=IF($B{r}="","",MAX({a}{r - 1},{src}{r}))'
        ws[f"{b_}{r}"].value = f'=IF($B{r}="","",{src}{r}/{a}{r}-1)'
        ws[f"{a}{r}"].number_format = "#,##0.00"; ws[f"{b_}{r}"].number_format = "0.00%"
put(ws, "B79", "Mua tại giá đóng cửa ngày đầu (k = 1); lợi suất ngày tính từ k = 2. Tích luỹ DM tính trên vốn 200 triệu nên đã gồm phí mua. Cột U–Z: drawdown.", font=GREY)

# ======================================================================= Performance
ws = wb["Performance"]
put(ws, "B10", "Số ngày lịch của kỳ (01/10 → 30/11)"); put(ws, "C10", "=Inputs!C9-Inputs!C7", fmt="0")
put(ws, "B13", "Lợi suất năm hoá EAR = (1 + tổng lợi nhuận)^(365/số ngày) − 1")
for col in "CDE":
    put(ws, f"{col}13", f"=(1+{col}12)^(365/$C$10)-1", fmt="0.0%")
put(ws, "B15", "Beta: DM = Σ w·β trước ngày đầu tư (thầy, dùng cho Jensen); VN30 = hồi quy theo VN-Index"); put(ws, "C15", "=C8", fmt="0.00")
put(ws, "B16", "Sharpe = (EAR − R_f) / độ lệch chuẩn năm hoá")
for col in "CDE":
    put(ws, f"{col}16", f"=({col}13-$C$5)/{col}14", fmt="0.00")
put(ws, "B17", "Treynor = (EAR − R_f) / β thực tế trong kỳ")
put(ws, "C17", "=(C13-$C$5)/C24", fmt="0.0%"); put(ws, "D17", "=(D13-$C$5)/D15", fmt="0.0%"); put(ws, "E17", "=(E13-$C$5)/E15", fmt="0.0%")
put(ws, "B18", "Jensen's α = EAR − [R_f + β·(R_m − R_f)], β = Σ w·β trước ngày đầu tư")
put(ws, "D18", "–"); put(ws, "E18", "–")
put(ws, "B19", "Information Ratio so với VN-Index = (EAR − EAR_VNI) / tracking error")
put(ws, "C19", "=(C13-$D$13)/(STDEV(Holding!R37:R77)*SQRT($C$4))", fmt="0.00"); put(ws, "E19", "=(E13-$D$13)/(STDEV(Holding!T37:T77)*SQRT($C$4))", fmt="0.00")
put(ws, "B20", "Information Ratio so với VN30 = (EAR − EAR_VN30) / tracking error")
put(ws, "C20", "=(C13-$E$13)/(STDEV(Holding!S37:S77)*SQRT($C$4))", fmt="0.00")
put(ws, "B22", "Sụt giảm tối đa (max drawdown)")
put(ws, "C22", "=MIN(Holding!V36:V77)", fmt="0.0%"); put(ws, "D22", "=MIN(Holding!X36:X77)", fmt="0.0%"); put(ws, "E22", "=MIN(Holding!Z36:Z77)", fmt="0.0%")
put(ws, "B25", "Jensen's α dùng R_m thực tế (EAR của VN-Index) và β thực tế"); put(ws, "C25", "=C13-($C$5+C24*(D13-$C$5))", fmt="0.0%")
put(ws, "B27", "Jensen dùng β = Σ w·β trước ngày đầu tư theo hướng dẫn của thầy; βᵢ ước lượng 01/10/2023–30/09/2026. Treynor dùng β thực tế trong kỳ.", font=GREY)
put(ws, "B28", "Năm hoá từ 60 ngày (42 phiên) chỉ mang tính tham khảo; khi trình bày nêu kèm tổng lợi nhuận của kỳ.", font=GREY)
put(ws, "B29", "Tracking error = độ lệch chuẩn của (R_DM − R_benchmark) theo ngày × √252.", font=GREY)
pr, pn = S["performance"]["Portfolio (with review)"], S["performance"]["No review (counterfactual)"]
put(ws, "B31", "ĐỐI CHỨNG – GIỮ TỶ TRỌNG BAN ĐẦU, KHÔNG REVIEW (Python, cùng cách tính)", font=NAVY)
put(ws, "B32", "Chỉ số"); put(ws, "C32", "Có review"); put(ws, "D32", "Không review"); put(ws, "E32", "Chênh lệch")
for i, (lab, k, f, sc) in enumerate([("Giá trị cuối kỳ (VND)", None, "#,##0", 1), ("Tổng lợi nhuận (HPR)", "HPR (%)", "0.00%", 100), ("EAR", "EAR (%)", "0.0%", 100),
                                     ("Sharpe", "Sharpe", "0.00", 1), ("Jensen's α", "Jensen alpha, lecturer (%)", "0.0%", 100)]):
    r = 33 + i; put(ws, f"B{r}", lab)
    a = S["end value"]["with review"] if k is None else pr[k] / sc; b = S["end value"]["no review"] if k is None else pn[k] / sc
    put(ws, f"C{r}", round(a, 6), fmt=f); put(ws, f"D{r}", round(b, 6), fmt=f); put(ws, f"E{r}", f"=C{r}-D{r}", fmt=f)
put(ws, "B38", "Tỷ trọng review gần với tỷ trọng cũ nên review gần như không đổi kết quả (−0,06 điểm %).", font=GREY)

# ======================================================================= SectorScreen (add final-version evidence)
ws = wb["SectorScreen"]
put(ws, "A26", "BỔ SUNG BẢN CUỐI (05/12/2026) – BẰNG CHỨNG VĨ MÔ 01/06–30/09/2026 VÀ NGÀNH ĐƯỢC CHỌN", font=NAVY)
for j, t in enumerate(["Yếu tố", "Bằng chứng (ngày, nguồn)", "Ngành chọn"]):
    c = ws.cell(27, 1 + j * 2, t); hdr_style(ws, c.coordinate, "A6"); c.fill = Y; c.font = Font(bold=True)
ev = [("Đầu tư công", "Giải ngân 540.597 tỷ đến 17/09/2026, 52,9% kế hoạch (Thời báo Tài chính 29/09); 395 km cao tốc mới 6T (VOV 12/07); tiêu thụ thép xây dựng 6T +19% (VSA)", "Thép & xây dựng (gồm vật liệu xây dựng: BMP)"),
      ("Tiêu dùng & du lịch", "Bán lẻ + dịch vụ 8T +13,3% (VOV 03/09); khách quốc tế 15,9 triệu, +14,4% (VTC News 03/09); giảm 30% thuế hộ kinh doanh từ 24/08", "Bán lẻ"),
      ("Sản xuất & nhu cầu điện", "IIP 8T +11,9% (Cục Thống kê qua VnBusiness 03/09); sản lượng điện 8T +9,3% (Đại biểu Nhân dân 16/09)", "Điện"),
      ("Xuất khẩu & FDI", "Xuất khẩu 8T 374,8 tỷ USD, +22,4%; FDI giải ngân 17,25 tỷ USD, +12% (03/09)", "Cảng & logistics: đã sàng lọc, không mã nào đạt (StockScreen)")]
for i, (a, b, c) in enumerate(ev):
    r = 28 + i; put(ws, f"A{r}", a); put(ws, f"C{r}", b); put(ws, f"E{r}", c)
put(ws, "A33", "Tránh: ngân hàng, chứng khoán, BĐS (lãi suất cho vay tăng 0,2 điểm % lên 8,4–10,7% tháng 8; nợ xấu 27 ngân hàng tăng). Dầu khí: Brent 105 USD (29/09) là cú sốc địa chính trị Hormuz → loại PVT (tàu chở dầu).", font=GREY)
put(ws, "A34", "BMP thuộc vật liệu xây dựng (sản xuất ống nhựa, lợi nhuận đều đặn), khác nhóm 'Xây dựng' nhà thầu (lợi nhuận một lần) đã bị loại ở dòng 7.", font=GREY)

# ======================================================================= StockScreen (final screen)
ws = wb["StockScreen"]
hstyle = copy(ws["A5"]._style); dstyle = {col: copy(ws[f"{col}6"]._style) for col in "ABCDEFGHIJKLMNOPQR"}
for r in range(1, 40):
    for col in "ABCDEFGHIJKLMNOPQR":
        ws[f"{col}{r}"].value = None
put(ws, "A1", "BƯỚC 3 – CHỌN CỔ PHIẾU ĐỊNH GIÁ THẤP: P/E, k, PVGO (dữ liệu đến 30/09/2026)", font=Font(bold=True, size=14, color="FF1F3864"))
put(ws, "A2", "P = E/k + PVGO  →  tỷ trọng giá do tăng trưởng PVGO/P = 1 − 1/(k·P/E), k = R_f + β·(R_m − R_f). Thay công thức g ngầm định (sai khi tỷ lệ chi trả ≈ 0).", font=Font(bold=True))
put(ws, "A3", "Sàng lọc 52 mã top-200 HOSE trong 4 ngành. Chất lượng: EPS > 0, ROE ≥ 10%, thanh khoản ≥ 9 tỷ/ngày, D/E ≤ 1,5, không bị loại trừ (12 mã đạt). Định giá thấp: P/E < TB 5 năm; P/E trên EPS TB 3 năm < TB 5 năm; PVGO/P ≤ 50%; EPS tăng > 0.", font=GREY)
heads = ["Mã", "Ngành", "Vốn hoá (nghìn tỷ)", "P/E 30/9", "P/E TB 5 năm", "P/E / 5 năm", "P/E (EPS TB 3 năm) / 5 năm", "ROE", "EPS tăng trưởng", "D/E", "Beta (3 năm)",
         "k = R_f + β·ERP", "P/E không tăng trưởng = 1/k", "PVGO/P = 1 − 1/(k·P/E)", "Thanh khoản 20 phiên (tỷ)", "E(r) lịch sử", "σ (năm)", "Kết luận"]
changed = {"G", "I", "J", "M", "N", "O", "P", "Q"}
for j, t in enumerate(heads):
    col = "ABCDEFGHIJKLMNOPQR"[j]; c = ws[f"{col}5"]; c.value = t; c._style = copy(hstyle)
    if col in changed: c.fill = Y; c.font = Font(bold=True)
VN = {"Construction & Materials": "Vật liệu/xây dựng", "Industrial Metals": "Thép", "General Retailers": "Bán lẻ", "Electricity": "Điện", "Industrial Transportation": "Cảng & logistics"}
picks = [("BMP", "CHỌN – rẻ hơn lịch sử, ROE 42,6%, β thấp nhất; thanh khoản 9,9 tỷ (đạt ngưỡng 9 tỷ)"), ("HPG", "CHỌN – P/E bằng 28% TB 5 năm; lợi nhuận phục hồi"),
         ("PC1", "Dự phòng – đạt, nhưng σ 38,8% làm tổ hợp rủi ro hơn"), ("MWG", "CHỌN – P/E bằng 23% TB 5 năm, ROE 28,7%"),
         ("DGW", "Dự phòng – đạt, σ 39,1%"), ("NT2", "CHỌN – rẻ nhất (P/E 5,1x), điện khí, β 0,76"),
         ("VOS", "Không – EPS không tăng"), ("HAH", "Không – EPS giảm 17,6%"), ("PVP", "Không – P/E trên EPS TB 3 năm > TB 5 năm (lợi nhuận đỉnh chu kỳ)"),
         ("GMD", "Không – P/E trên EPS TB 3 năm ≈ TB 5 năm"), ("VTP", "Không – P/E 30,5x > TB 5 năm, EPS giảm"), ("PNJ", "Không – EPS giảm 21,8%"),
         ("POW", "Loại trừ – nhiệt điện than ~30% sản lượng"), ("PVT", "Loại trừ – tàu chở dầu (ngành dầu khí đã tránh)")]
for i, (t, concl) in enumerate(picks):
    r = 6 + i; q = SCR[SCR.code == t].iloc[0]
    vals = {"A": t, "B": VN.get(q["Sector"], q["Sector"]), "C": q["Mkt cap (bn)"] / 1000, "D": q["P/E"], "E": q["P/E 5Y avg"], "F": f"=D{r}/E{r}",
            "G": q["Normalised P/E vs own 5Y"], "H": q["ROE (%)"] / 100, "I": (q["EPS growth YoY (%)"] / 100 if pd.notna(q["EPS growth YoY (%)"]) else "–"),
            "J": q["D/E"], "K": q["Beta (3y vs VN-Index)"], "L": f"=Dashboard!$B$10+K{r}*Dashboard!$B$11", "M": f"=1/L{r}", "N": f"=1-1/(L{r}*D{r})",
            "O": q["Value traded 20D (bn)"], "P": (q["Hist. return (%/yr)"] / 100 if pd.notna(q["Hist. return (%/yr)"]) else None),
            "Q": (q["Hist. sigma (%/yr)"] / 100 if pd.notna(q["Hist. sigma (%/yr)"]) else None), "R": concl}
    for col, v in vals.items():
        c = ws[f"{col}{r}"]; c._style = copy(dstyle[col]); c.value = (round(v, 4) if isinstance(v, float) else v)
    fm = {"C": "0.0", "D": "0.0x", "E": "0.0x", "F": "0.00", "G": "0.00", "H": "0.0%", "I": "0.0%", "J": "0.00", "K": "0.00", "L": "0.0%", "M": "0.0x", "N": "0%", "O": "0.0", "P": "0.0%", "Q": "0.0%"}
    for col, f in fm.items(): ws[f"{col}{r}"].number_format = f.replace("0.0x", '0.0"x"')
    if t in HELD:
        for col in "AR": ws[f"{col}{r}"].fill = PatternFill("solid", fgColor="FFE2EFDA")
foot = ["P/E, ROE, EPS tăng trưởng, D/E, thanh khoản: VNDirect finfo tại 30/09/2026 (BCTC đến 30/06/2026). Beta, E(r), σ: lợi suất ngày 01/10/2023–30/09/2026.",
        "PVGO/P âm nghĩa là giá thấp hơn E/k: thị trường không định giá chút tăng trưởng nào. Các mã chọn (nền xanh) đều đạt 4 tiêu chí định giá thấp.",
        "Tổ hợp 4 mã: xem sheet Combos. Không có BMP thì E(r) tối đa với σ < 25% chỉ 12,5% < 15%, nên nhóm hạ ngưỡng thanh khoản 10 → 9 tỷ để BMP vào."]
for i, t in enumerate(foot):
    put(ws, f"A{22 + i}", t, font=GREY)

# ======================================================================= Combos (new sheet)
wc = wb.create_sheet("Combos", index=wb.sheetnames.index("StockScreen") + 1); wc.sheet_properties.tabColor = "FFFF00"
wc["A1"].value = "BƯỚC 3 – TỔ HỢP 4 MÃ TỪ 6 ỨNG VIÊN (sheet mới)"; wc["A1"].font = Font(bold=True, size=14, color="FF1F3864"); wc["A1"].fill = Y
wc["A2"].value = "Mỗi tổ hợp: Solver/Python tìm tỷ trọng σ nhỏ nhất với E(r) = 15%, tổng = 1, 0 ≤ w ≤ 40%; cột E(r) tối đa: σ < 25%. Chỉ xét tổ hợp 3–4 ngành, ≤ 2 mã/ngành (9/15 tổ hợp)."; wc["A2"].font = copy(GREY)
H = ["Tổ hợp", "Số ngành", "Đạt 15%?", "σ tại 15%", "P(lỗ > 15%)", "E(r) tối đa với σ < 25%"] + [f"w {t}" for t in ["BMP", "NT2", "DGW", "MWG", "HPG", "PC1"]] + ["Đạt mọi giới hạn"]
for j, t in enumerate(H):
    c = wc.cell(4, 1 + j, t); c._style = copy(wb["Inputs"]["B17"]._style)
mx = dict(zip(MAXR["Stocks"], MAXR["Max E(r) with sigma<25% (%)"]))
for i, row in COMB.iterrows():
    r = 5 + i; ok = bool(row["OK"])
    vals = [row["Stocks"], int(row["Sectors"]), "Có" if ok else "Không", (row["sigma at 15% (%)"] / 100 if ok else None), (row["P(loss>15%) (%)"] / 100 if ok else None),
            mx.get(row["Stocks"], None) / 100 if row["Stocks"] in mx else None] + [(row[f"w_{t}"] if pd.notna(row[f"w_{t}"]) else None) for t in ["BMP", "NT2", "DGW", "MWG", "HPG", "PC1"]] + ["Có" if ok else "Không"]
    for j, v in enumerate(vals):
        c = wc.cell(r, 1 + j, v)
        if j in (3, 4, 5) or 6 <= j <= 11: c.number_format = "0.0%"
    if row["Stocks"] == "BMP NT2 MWG HPG":
        for j in range(len(H)): wc.cell(r, 1 + j).fill = PatternFill("solid", fgColor="FFE2EFDA"); wc.cell(r, 1 + j).font = Font(bold=True)
n = 5 + len(COMB) + 1
for i, t in enumerate(["Chọn BMP–NT2–MWG–HPG: σ thấp nhất (21,29%) tại E(r) = 15%, 3 ngành (4 ngành ICB). E(r) tối đa 25,2% > 15% nên giữ mục tiêu 15%.",
                       "Không có BMP: 4 tổ hợp còn lại đều không đạt 15% (E(r) tối đa với σ < 25% chỉ 11,3–12,5%).",
                       "Nguồn: scripts/v4_select.py (analysis/v4_combos.csv, v4_maxret.csv)."]):
    c = wc.cell(n + i, 1, t); c.font = copy(GREY)
wc.column_dimensions["A"].width = 22
for col in "BCDEFGHIJKLM": wc.column_dimensions[col].width = 11

# Excel needs the _xlfn. prefix for newer functions (the Google export drops it → #NAME? in Excel)
import re
from openpyxl.worksheet.formula import ArrayFormula
FIX = re.compile(r"(?<![\w.])(MAXIFS|MINIFS)\(")
for wsx in wb.worksheets:
    for row in wsx.iter_rows():
        for c in row:
            v = c.value
            if isinstance(v, str) and v.startswith("=") and FIX.search(v):
                c.value = FIX.sub(r"_xlfn.\1(", v)
            elif isinstance(v, ArrayFormula) and v.text and FIX.search(v.text):
                v.text = FIX.sub(r"_xlfn.\1(", v.text)

# cell notes: replace the template's outdated notes (old tangency / A / 4.52% version) with the final ones
from openpyxl.comments import Comment as _C
wb["Prices"]["C555"].comment = None
_notes = {("Dashboard", "B5"): "IPS: lợi nhuận mục tiêu 15%/năm. Đổi số này để xem điểm trên đường biên (E(r) = mục tiêu, σ thấp nhất) thay đổi.",
          ("Dashboard", "B7"): "IPS bản cuối không giới hạn tỷ trọng ngành (chỉ ≤ 2 mã/ngành, mỗi mã ≤ 40%), nên để 100%.",
          ("Dashboard", "B10"): "Lợi suất trúng thầu TPCP 15 năm 4,55% – phiên đấu thầu 15 năm gần nhất trước 01/10/2026 (tháng 8/2026; Báo Đấu thầu 17/09/2026).",
          ("Dashboard", "B11"): "Damodaran, bản 07/2026 (ctrypremJuly26.xlsx): Vietnam Ba2, CRP 3,72%. Bản 01/2026 là 3,90%.",
          ("Holding", "C4"): "Lập danh mục 01/10/2026: tỷ trọng = Optimal hàng 18 (Solver: E(r) = 15%, σ thấp nhất, mỗi mã 0–40%, dữ liệu đến 30/09/2026).",
          ("Holding", "C5"): "Review 02/11/2026: dữ liệu đến 30/10; khách mang thai → danh mục phương sai nhỏ nhất (GMV) của cùng 4 mã = Optimal hàng 75; không bán mã nào."}
for (_sh, _a), _t in _notes.items():
    wb[_sh][_a].comment = _C(_t, "Group 01")
wb.properties.creator = "Group 01"; wb.properties.lastModifiedBy = "Group 01"

os.makedirs(os.path.dirname(OUT), exist_ok=True)
wb.save(OUT); print("saved", OUT)
