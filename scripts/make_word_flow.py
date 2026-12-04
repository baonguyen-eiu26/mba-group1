"""Word file for group discussion: workflow, report outline with guidance, stock table, news table.
usage: make_word_flow.py <out.docx>"""
import sys, os, json, pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = os.path.join(B, "analysis"); R = os.path.join(B, "research")
OUT = sys.argv[1]
PK = json.load(open(os.path.join(R, "pick_data_oct.json"), encoding="utf-8"))
S = json.load(open(os.path.join(A, "oct_summary.json")))
V1 = json.load(open(os.path.join(A, "oct_summary_v1_BSR.json")))
V2 = json.load(open(os.path.join(A, "oct_summary_v2_NT2.json")))
KG = pd.read_csv(os.path.join(A, "pe_kg_o2026.csv"), index_col=0)
SC = pd.read_csv(os.path.join(A, "top200_screen_o2026.csv"), index_col=0)
PM = pd.read_csv(os.path.join(A, "postmortem_stocks.csv"), index_col=0)
vn = lambda v, f=".1f": "–" if v is None or (isinstance(v, float) and pd.isna(v)) else format(v, f).replace(".", ",").replace("-", "−")
D1, D2, D3, D4 = PK["dates"]
W = S["best_sim"]["weights"]; P = S["perf"]["Portfolio"]; BM = S["benchmarks"]; ST = S["stocks"]

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after = Pt(4); st.paragraph_format.line_spacing = 1.15
for lvl, size in ((1, 15), (2, 12.5), (3, 11)):
    h = doc.styles[f"Heading {lvl}"]; h.font.name = "Arial"; h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    rf = h.element.rPr.rFonts
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia"): rf.set(qn(a), "Arial")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    h.paragraph_format.space_before = Pt(10 if lvl == 1 else 6); h.paragraph_format.space_after = Pt(4); h.paragraph_format.keep_with_next = True
sec = doc.sections[0]; sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
for m in ("top_margin", "bottom_margin", "left_margin", "right_margin"): setattr(sec, m, Cm(2.0))


def para(text="", bold=None, size=None, italic=False, align=None, after=None):
    p = doc.add_paragraph()
    if bold: r = p.add_run(bold); r.bold = True
    r = p.add_run(text); r.italic = italic
    if size:
        for x in p.runs: x.font.size = Pt(size)
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p


def bullet(text, lead=None, level=0):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    if lead: r = p.add_run(lead); r.bold = True
    p.add_run(text); p.paragraph_format.space_after = Pt(2)
    return p


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), fill); tcPr.append(s)


def link(par, text, url):
    rid = par.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid)
    r = OxmlElement("w:r"); rp = OxmlElement("w:rPr")
    c = OxmlElement("w:color"); c.set(qn("w:val"), "0563C1"); u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rp.append(c); rp.append(u)
    t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(rp); r.append(t); h.append(r); par._p.append(h)


def table(rows, widths_cm, size=8.5, header_fill="DCE6F0", links=None):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        tr = t.rows[i]._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); tr.append(cs)
        if i == 0:
            th = OxmlElement("w:tblHeader"); tr.append(th)
        for j, v in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths_cm[j]); c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0; p.paragraph_format.keep_with_next = (i == 0)
            if links and i > 0 and (i, j) in links:
                link(p, str(v), links[(i, j)])
            else:
                parts = str(v).split("**")
                for k, part in enumerate(parts):
                    r = p.add_run(part); r.font.size = Pt(size); r.bold = (i == 0) or (k % 2 == 1)
            if links and i > 0 and (i, j) in links:
                for rp in p._p.iter(qn("w:rPr")):
                    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rp.append(sz)
            if i == 0: shade(c, header_fill)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def strip(html):
    import re
    return re.sub(r"<[^>]+>", "", html or "")


def landscape():
    s = doc.add_section(WD_SECTION.NEW_PAGE); s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width, s.page_height = Cm(29.7), Cm(21.0)
    for m in ("top_margin", "bottom_margin", "left_margin", "right_margin"): setattr(s, m, Cm(1.6))


def portrait():
    s = doc.add_section(WD_SECTION.NEW_PAGE); s.orientation = WD_ORIENT.PORTRAIT
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    for m in ("top_margin", "bottom_margin", "left_margin", "right_margin"): setattr(s, m, Cm(2.0))


# ======================== title
p = para("", align=WD_ALIGN_PARAGRAPH.CENTER); r = p.add_run("BUS520 · Group Project · Nhóm 01"); r.bold = True; r.font.size = Pt(18)
p = para("", align=WD_ALIGN_PARAGRAPH.CENTER); r = p.add_run("Flow làm bài, sườn báo cáo và căn cứ chọn ngành, chọn mã"); r.font.size = Pt(13)
para("Tài liệu nội bộ để nhóm trao đổi · cập nhật 02/12/2026 · theo hướng dẫn của thầy (bản ghi buổi hướng dẫn) và đề bài", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=9)
p = para("Toàn bộ dữ liệu, file Excel và script: ", size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER); link(p, "github.com/baonguyen-eiu26/mba-group1", "https://github.com/baonguyen-eiu26/mba-group1")

doc.add_heading("1. Thông tin đã chốt", 1)
table([["Hạng mục", "Nội dung"],
       ["Khách hàng", "Kế hoạch đầu tư **2 năm**, vốn 200 triệu VND. Nhóm tự phỏng vấn (một bạn đóng vai khách hàng), tóm tắt 1–2 đoạn."],
       ["Thời gian", "Lập danh mục ngày **01/10/2026** (giá đóng cửa); **kết quả 2 tháng đến 30/11/2026 dùng để đánh giá hiệu quả**, sau đó khuyến nghị cho 22 tháng còn lại."],
       ["Thị trường", "Chỉ Việt Nam; top 200 mã HOSE theo vốn hóa ngày 30/9/2026, 22 ngành ICB."],
       ["Thông tin dùng để chọn", "Tin năm 2026 đến 30/9/2026 (ưu tiên tháng 6–9); tin 2025 chỉ dùng khi thiếu. BCTC quý 2/2026. Giá 3 năm 10/2023–9/2026."],
       ["Số mã, tỷ trọng", "Tối đa 5 mã; **mỗi mã tối đa 40%**; chọn danh mục Sharpe cao nhất trong 3.500 danh mục ngẫu nhiên (cách file Excel Week 5)."],
       ["Thông số", "Rf = 4,55% (TPCP 15 năm, phiên đấu thầu thành công gần nhất tháng 8/2026); Rm − Rf = 3,9% (Damodaran, Country Risk Premium Việt Nam, 01/2026)."],
       ["Benchmark", "Một benchmark duy nhất: VN30-Index (khách hàng yêu cầu mọi mã thuộc VN30). Danh mục và từng mã đều so với VN30-Index; VN-Index chỉ để tham khảo."],
       ["Sản phẩm", "Báo cáo Word ≤ 10 trang (tiếng Anh, Arial 12, giãn dòng 1,15, A4) → dashboard Streamlit (có trang Cách tính giống Excel) → slide PowerPoint."]],
      [3.6, 13.4], size=9)

doc.add_heading("2. Flow làm bài", 1)
table([["Bước", "Làm gì", "Dữ liệu / công cụ", "Kết quả", "Trạng thái"],
       ["1 · Khách hàng", "Phỏng vấn khách (thành viên đóng vai); xác định mục tiêu lợi nhuận, mức rủi ro, thời hạn 2 năm, ràng buộc (VN30, có ngân hàng, ESG, thanh khoản).", "Bộ câu hỏi ở tab 3 trang nhập liệu", "Tóm tắt 1–2 đoạn cho báo cáo", "**Nhóm đang làm**"],
       ["2 · Thị trường → ngành", "Chọn 3–5 yếu tố vĩ mô / thị trường tài chính; mỗi yếu tố dẫn tới ngành hưởng lợi trực tiếp; loại ngành rủi ro.", "Tin 2026 đến 30/9; quét top 200 mã theo ngành (đà giá, EPS, P/E so lịch sử, ROE)", "6 ngành chọn, các ngành tránh (bảng tin ở phần 5)", "Xong, chờ góp ý"],
       ["3a · Chọn mã", "Trong mỗi ngành: lọc chất lượng (EPS > 0, ROE ≥ 10%, thanh khoản ≥ 10 tỷ, nợ xấu ≤ 3%, D/E ≤ 1,5); P/E theo k − g; P/E trên lợi nhuận bình quân 3 năm; dự án thật; cờ đỏ.", "BCTC quý 2/2026 (VNDirect); tin từng mã; giá mục tiêu CTCK", "5 mã (bảng ở phần 4)", "Xong, chờ góp ý"],
       ["3b · Danh mục", "3.500 danh mục tỷ trọng ngẫu nhiên; chọn Sharpe cao nhất với mỗi mã ≤ 40%; tính β danh mục, lợi nhuận kỳ vọng CAPM; số cổ phiếu mua.", "File Excel BUS520_Group01_DanhMuc_01-10-2026.xlsx", "Tỷ trọng, đường biên", "Xong"],
       ["4 · Đánh giá", "Rà soát giữa kỳ; HPR, EAR, Sharpe, Treynor, Jensen's alpha (Rf + β × 3,9%), Information ratio; từng mã so với chỉ số nhóm; khuyến nghị 22 tháng còn lại.", "Giá 01/10–30/11/2026", "Bảng chỉ số, biểu đồ so với VN30-Index", "Xong"],
       ["4b · Hậu kiểm", "Tách lãi/lỗ từng mã: phần do thị trường và phần riêng; tìm thông tin đã bỏ sót; rút bài học.", "Giá đến 02/12/2026; tin 10–11/2026", "Bài học, phiên bản 2", "Xong"],
       ["5 · Báo cáo Word", "Viết theo sườn ở phần 3 của tài liệu này.", "Các bảng, biểu đồ đã có", "File nộp", "Chưa làm"],
       ["6 · Dashboard", "Streamlit: tỷ trọng, 4 chỉ số, đường biên, so với VN30-Index, phân tích đóng góp, kịch bản 1–2 biến, trang Cách tính.", "Python, dữ liệu trong repo", "Demo khi thuyết trình", "Chưa làm"],
       ["7 · Slide", "PowerPoint theo mạch 4 bước; đến phần dashboard thì mở dashboard.", "", "File trình bày", "Chưa làm"]],
      [2.6, 5.6, 3.6, 2.8, 2.4], size=8.5)

# ======================== report outline
doc.add_heading("3. Sườn báo cáo (≤ 10 trang, tiếng Anh)", 1)
para("Mỗi mục ghi: viết gì, dùng số liệu nào, lấy ở đâu, và số trang gợi ý. Thầy chấm lập luận chứ không chấm lãi/lỗ 2 tháng, nên mỗi lựa chọn cần trả lời được câu “vì sao chọn cái này mà không chọn cái khác”.", size=10)
OUTLINE = [
 ("Trang bìa", "—", ["Số nhóm, họ tên và MSSV của 6 thành viên, tên môn, ngày nộp."], "Thông tin nhóm ở tab 1 trang nhập liệu"),
 ("1. Client profile & IPS", "~1 trang", [
   "Tóm tắt phỏng vấn 1–2 đoạn: tuổi, nghề nghiệp, mục tiêu (2 năm), lợi nhuận mong muốn, mức rủi ro (ability và willingness), ràng buộc. Không đưa nguyên bộ câu hỏi.",
   "Bảng IPS: mục tiêu lợi nhuận, rủi ro, thời hạn 2 năm, thanh khoản, thuế, pháp lý, ESG, giới hạn 5 mã và 40% mỗi mã.",
   "Nói rõ: dùng kết quả 2 tháng (01/10–30/11/2026) để đánh giá, kế hoạch vẫn là 2 năm."], "Kết quả phỏng vấn của nhóm; Week 5 tr.4–8"),
 ("2. Market analysis → industries", "~2 trang", [
   "Vì sao chỉ đầu tư Việt Nam (giới hạn dữ liệu; có thể nhắc ngắn bảng chấm điểm quốc gia).",
   "3–5 yếu tố vĩ mô/thị trường tài chính đến 30/9/2026, mỗi yếu tố → ngành hưởng lợi: đầu tư công → thép; tiêu dùng → bán lẻ; nhu cầu điện → điện; tín dụng và lãi suất → ngân hàng chọn lọc; lạm phát, lãi suất, tỷ giá tăng → tiêu dùng thiết yếu (phòng thủ).",
   "Ngành tránh và lý do: dầu khí và phân bón (đỉnh chu kỳ hàng hóa), xuất khẩu (thuế Section 301), BĐS, xây dựng (pháp lý), chứng khoán, CNTT.",
   "Bảng/biểu đồ: điểm ngành từ quét top 200 mã (đà giá 12 tháng, EPS trung vị, P/E so với lịch sử, ROE)."], "Phần 5 tài liệu này; analysis/top200_sectors_o2026.csv; research/macro_jun_sep2026.json"),
 ("3. Stock selection (undervalued)", "~2,5 trang", [
   "Quy trình lọc: chất lượng (Week 6: thanh khoản, hiệu quả, sinh lời, rủi ro) → P/E theo công thức P/E = chi trả × (1+g)/(k − g), so g thị trường đang định giá với g = tỷ lệ giữ lại × ROE → P/E trên lợi nhuận bình quân 3 năm (tránh bẫy đỉnh chu kỳ) → dự án thật cho g (vì thời hạn 2 năm) → cờ đỏ.",
   "Bảng 5 mã với chỉ số (phần 4 tài liệu này) và đoạn ngắn cho từng mã: vì sao chọn mã này thay vì đối thủ cùng ngành.",
   "Bảng mã bị loại tiêu biểu (BSR, PNJ, VCG, PC1, POW, DGC...) và lý do."], "analysis/pe_kg_o2026.csv; research/projects_oct2026.json; Week 6 tr.20–27"),
 ("4. Portfolio construction", "~1,5 trang", [
   "Giá 3 năm, lợi nhuận và σ năm hóa (252 phiên), ma trận hiệp phương sai.",
   "3.500 danh mục ngẫu nhiên (RAND như file Excel Week 5), đường biên hiệu quả, chọn Sharpe cao nhất với mỗi mã ≤ 40%.",
   "Bảng tỷ trọng, số cổ phiếu mua ngày 01/10, β danh mục, lợi nhuận kỳ vọng CAPM; biểu đồ đường biên."], "File Excel (sheet ThongKe, MoPhong_CoDinh, BieuDo, DanhMuc_0110); analysis/oct_summary.json"),
 ("5. Monitoring & performance evaluation", "~2 trang", [
   "Rà soát giữa kỳ (đầu tháng 11, sau BCTC quý 3): khách không đổi mục tiêu, không có cờ đỏ mới → giữ nguyên.",
   "Bảng HPR, EAR, Sharpe, Treynor, Jensen's alpha, Information ratio của danh mục và VN30-Index (VN-Index để tham khảo); biểu đồ giá trị theo ngày so với VN30-Index.",
   "Từng mã so với VN30-Index; phân tích đóng góp; tách phần do thị trường và phần riêng của mã.",
   "Khuyến nghị cho 22 tháng còn lại và các mốc cần theo dõi."], "File Excel sheet TheoDoi; analysis/postmortem_stocks.csv; analysis/oct_value_curves.csv"),
 ("6. Conclusion & lessons", "~0,5 trang", [
   "Lập luận chính; bài học từ hậu kiểm (BSR ở phiên bản 1: lợi nhuận đỉnh chu kỳ, giá mục tiêu CTCK thấp hơn giá mua, cổ phiếu tăng nóng, thoái vốn Nhà nước); giới hạn của phân tích (2 tháng quá ngắn, lợi nhuận lịch sử dẫn dắt tỷ trọng)."], "research/postmortem_news.json"),
 ("Phụ lục (không tính 10 trang)", "—", [
   "Bảng tin tức làm căn cứ (phần 5), hậu kiểm phiên bản 1 so với 2, mô tả file Excel, nguồn dữ liệu."], "Repo GitHub"),
]
for title_, pages, items, src in OUTLINE:
    doc.add_heading(f"{title_}  ({pages})" if pages != "—" else title_, 2)
    for it in items: bullet(it)
    p = para("", size=9); r = p.add_run("Nguồn / file: "); r.bold = True; r.font.size = Pt(9); r2 = p.add_run(src); r2.font.size = Pt(9); r2.italic = True

# ======================== stock tables (landscape)
landscape()
doc.add_heading("4. Bảng các mã được chọn và căn cứ", 1)
para(f"Danh mục chính (phiên bản 2): 3.500 danh mục ngẫu nhiên, Sharpe cao nhất với mỗi mã ≤ 40% (danh mục #{S['best_sim']['row']}): lợi nhuận kỳ vọng {vn(S['best_sim']['Return']*100)}%, σ {vn(S['best_sim']['Sigma']*100)}%, Sharpe {vn(S['best_sim']['Sharpe'], '.2f')}; β danh mục {vn(S['beta_p'], '.2f')}; lợi nhuận kỳ vọng CAPM {vn(S['exp_capm']*100, '.2f')}%.", size=9.5)
doc.add_heading("4.1 Chỉ số định lượng (tại 30/9/2026, BCTC quý 2/2026)", 2)
sect = {s["t"]: s["sec"] for s in D2["stocks"]}
order = sorted(W, key=W.get, reverse=True)
rows = [["Mã", "Ngành · nhóm", "Benchmark", "Tỷ trọng", "Số CP mua", "Giá 01/10 (đ)", "P/E", "P/E TB 5 năm", "P/E trên LN bq 3 năm", "P/B", "ROE %", "EPS YoY %", "D/E", "GTGD tỷ/phiên", "β", "k %", "g thị trường định giá %", "g bền vững %"]]
for t in order:
    k, s_ = KG.loc[t], SC.loc[t]
    rows.append([f"**{t}**", sect[t], ST[t]["Benchmark"], vn(W[t]*100) + "%", f"{S['shares'][t]:,}".replace(",", "."), f"{ST[t]['Buy price']:,.0f}".replace(",", "."),
                 vn(k["P/E"]), vn(k["P/E 5Y avg"]), vn(k["P/E on 3y avg EPS"]), vn(s_["P/B"], ".2f"), vn(k["ROE (%)"]), vn(k["EPS growth YoY (%)"]),
                 vn(s_["D/E"], ".2f"), vn(s_["Value traded 20D (bn)"], ".0f"), vn(k["Beta (3y vs VN-Index)"], ".2f"), vn(k["k (%)"]), vn(k["g priced in (%)"]), vn(k["g sustainable (%)"])])
table(rows, [1.2, 2.8, 1.8, 1.4, 1.4, 1.6, 1.0, 1.2, 1.4, 1.0, 1.1, 1.2, 1.0, 1.3, 1.0, 1.0, 1.5, 1.4], size=7.5)
para("Cách đọc: k = Rf + β × 3,9%. “g thị trường định giá” suy ngược từ P/E hiện tại; “g bền vững” = tỷ lệ giữ lại × ROE. Mã được coi là bị định giá thấp khi g thị trường định giá < g bền vững, P/E < P/E trung bình 5 năm, và P/E tính trên lợi nhuận bình quân 3 năm vẫn < P/E trung bình 5 năm.", size=8.5, italic=True)
doc.add_heading("4.2 Căn cứ định tính: vì sao chọn, dự án cho tăng trưởng, rủi ro, kết quả 2 tháng", 2)
rows = [["Mã", "Yếu tố vĩ mô → ngành", "Định giá và chất lượng", "Tăng trưởng (dự án thật)", "Rủi ro / thận trọng", "Kết quả 01/10–30/11 (so với chỉ số nhóm)"]]
FACT = {"VNM": "Lạm phát, lãi suất, tỷ giá tăng → tiêu dùng thiết yếu (phòng thủ)", "HPG": "Đầu tư công, thuế chống bán phá giá thép cán nóng → thép",
        "MWG": "Tiêu dùng nội địa tăng, bỏ thuế khoán → bán lẻ", "MSN": "Tiêu dùng nội địa tăng → hàng tiêu dùng và bán lẻ (Masan Consumer, WinCommerce); thêm mảng vonfram (MSR)", "CTG": "Tín dụng tăng, BĐS bị giới hạn → ngân hàng chọn lọc"}
cards = {s["t"]: s for s in D2["stocks"]}
for t in order:
    r_ = cards[t]["r"]; val = strip(r_.get("val", "")).split(" k = ")[0]
    rows.append([f"**{t}**", FACT.get(t, ""), val + " " + strip(r_.get("qual", "")), strip(r_.get("growth", "")), strip(r_.get("risk", "")),
                 f"{vn(ST[t]['HPR (%)'])}% (chỉ số nhóm {vn(ST[t]['Benchmark HPR (%)'])}%); phần riêng của mã {vn(PM.loc[t, 'Stock-specific part (%)'])}%"])
table(rows, [1.2, 4.0, 5.2, 6.0, 4.8, 4.8], size=8)
doc.add_heading("4.3 Mã bị loại tiêu biểu", 2)
rows = [["Mã / nhóm", "Lý do loại"]] + [[f"**{o['t']}**", strip(o["why"])] for o in D2["out"]]
table(rows, [4.5, 21.5], size=8.5)

# ======================== news table
doc.add_heading("5. Bảng tin tức làm căn cứ chọn ngành (đăng trước ngày 01/10/2026)", 1)
para("Mỗi ngành: yếu tố vĩ mô, quyết định, rồi các tin có ngày đăng và link. Tin năm 2026 đến 30/9/2026 (gồm sự kiện khởi phát đầu năm và tin tháng 6–9).", size=9.5)
for s in D1["sectors"]:
    doc.add_heading(f"{s['n']} — {s['dec']}", 2)
    f = s["f"]
    para(strip(f.get("pol", "")), size=9)
    extra = " ".join(strip(f.get(k, "")) for k in ("news", "trend", "earn", "val") if f.get(k))
    if extra: para(extra, size=9)
    if f.get("risk"): para(strip(f["risk"]), size=9, italic=True)
    items = s.get("recent", [])
    if items:
        rows = [["Ngày", "Tin", "Nguồn"]]; links = {}
        for i, x in enumerate(items, start=1):
            rows.append([x.get("date", ""), x.get("fact", ""), x.get("source", "nguồn")]); links[(i, 2)] = x.get("url", "")
        table(rows, [2.2, 19.8, 4.0], size=8, links={k: v for k, v in links.items() if v.startswith("https://")})
doc.add_heading("Tin vĩ mô chung tháng 6–9/2026", 2)
for g in D1.get("macroRecent", []):
    rows = [["Ngày", "Tin (" + g["t"].split("·")[-1].strip() + ")", "Nguồn"]]; links = {}
    for i, x in enumerate(g["items"], start=1):
        rows.append([x.get("date", ""), x.get("fact", ""), x.get("source", "nguồn")]); links[(i, 2)] = x.get("url", "")
    table(rows, [2.2, 19.8, 4.0], size=8, links={k: v for k, v in links.items() if v.startswith("https://")})

# ======================== results + discussion
portrait()
doc.add_heading("6. Kết quả, hậu kiểm và điểm cần nhóm chốt", 1)
v1p = V1["perf"]["Portfolio"]
table([["Phương án", "01/10 → 30/11/2026", "Sharpe", "Information ratio"],
       ["**Phiên bản 3** (chỉ mã VN30, MSN thay NT2, mỗi mã ≤ 40%; IR so với VN30-Index)", f"200 → {vn(S['end_value']/1e6)} triệu ({vn(P['HPR (%)'])}%)", vn(P["Sharpe"], ".2f"), vn(P["Information ratio"], ".2f")],
       ["Phiên bản 2 (có NT2, mỗi mã ≤ 40%; IR so với VN-Index)", f"200 → {vn(V2['end_value']/1e6)} triệu ({vn(V2['perf']['Portfolio']['HPR (%)'])}%)", vn(V2['perf']['Portfolio']["Sharpe"], ".2f"), vn(V2['perf']['Portfolio']["Information ratio"], ".2f")],
       ["Phiên bản 1 (có BSR 59,5%, không giới hạn; IR so với VN-Index)", f"200 → {vn(V1['end_value']/1e6)} triệu ({vn(v1p['HPR (%)'])}%)", vn(v1p["Sharpe"], ".2f"), vn(v1p["Information ratio"], ".2f")],
       ["**VN30-Index** (benchmark)", f"{vn(BM['VN30-Index']['HPR (%)'])}%", vn(BM["VN30-Index"]["Sharpe"], ".2f"), "–"],
       ["VN-Index (tham khảo)", f"{vn(BM['VN-Index']['HPR (%)'])}%", vn(BM["VN-Index"]["Sharpe"], ".2f"), "–"]], [7.5, 4.5, 2.2, 2.8], size=9)
para(f"Jensen's alpha phiên bản 3 = EAR − [4,55% + {vn(S['beta_p'], '.2f')} × 3,9%] = {vn(P['Jensen alpha, lecturer (%)'])}% (β_p tính so với VN30-Index trước 01/10); Treynor {vn(P['Treynor (%)'])}%. Tỷ trọng đã tính lại sau khi thay MSN (3.500 danh mục, seed 520); thử 50 seed khác: MSN trung bình 3% (0–10,5%), CTG ~38%, MWG ~37%, HPG ~17%, VNM ~5%.", size=9.5)
para("Vì sao MSN mà không phải SAB: nhóm loại SAB do thuế tiêu thụ đặc biệt với bia tăng từ 2027 và việc siết xử phạt nồng độ cồn; BID, VIB, SHB có vấn đề chất lượng tài sản hoặc pha loãng; GVR có lợi nhuận một lần và Nhà nước thoái vốn; FPT thuộc ngành CNTT đã tránh. MSN: mảng tiêu dùng–bán lẻ tăng trưởng thật (WinCommerce +27%, Masan Consumer +11%); giá vonfram ngoài Trung Quốc đi ngang ở mức cao, có cơ sở chính sách đến 2027 (chỉ đỉnh chu kỳ một phần).", size=9.5)
doc.add_heading("Bài học từ hậu kiểm (thông tin cần kiểm tra thêm)", 2)
for x in ["Lợi nhuận có đang ở đỉnh chu kỳ không: so lợi nhuận hiện tại với bình quân 3 năm; tính P/E trên lợi nhuận bình quân.",
          "Giá mục tiêu và dự báo lợi nhuận năm sau của các công ty chứng khoán so với giá mua.",
          "Giá hàng hóa đang ở đỉnh và dự báo; lịch sử giá khi có tin ngừng bắn.",
          "Cổ phiếu đã tăng nóng (hơn 40–80% trong vài tháng) dễ bị chốt lời.",
          "Nguồn cung cổ phiếu sắp ra: thoái vốn Nhà nước, phát hành thêm.",
          "Chất lượng lợi nhuận: dòng tiền kinh doanh, tồn kho.",
          "Rủi ro chung của thị trường: khối ngoại bán ròng, dư nợ ký quỹ kỷ lục, lịch điều tra thuế của Mỹ.",
          "So danh mục Sharpe cao nhất với danh mục chia đều trước khi chốt tỷ trọng."]:
    bullet(x)
doc.add_heading("Điểm cần nhóm thảo luận và chốt", 2)
for x in ["Kết quả phỏng vấn khách hàng: lợi nhuận mục tiêu, mức rủi ro, ràng buộc khác (đã có: mọi mã thuộc VN30, một benchmark VN30-Index). Nếu khác giả định hiện tại, chạy lại danh mục.",
          "Đồng ý với 6 ngành chọn và các ngành tránh ở phần 5? Có ngành nào muốn thêm hoặc bỏ?",
          "Đồng ý với 5 mã VN30 và giới hạn 40% mỗi mã? MSN và VNM đang có tỷ trọng nhỏ (3–7%); tối ưu chính xác cho MSN 0% vì lợi nhuận lịch sử của MSN thấp.",
          "Trình bày phiên bản 1 (BSR) và 2 (NT2) như bài học trong báo cáo, hay chỉ để ở phụ lục?",
          "Biến cho module kịch bản trên dashboard: lãi suất cao/thấp, giá dầu đỉnh/hạ, mức rủi ro khách chấp nhận.",
          "Phân công: ai viết mục nào của báo cáo, ai làm dashboard, ai trình bày phần nào."]:
    bullet(x)
doc.save(OUT); print("saved", OUT)
