"""File sườn để nhóm điền thông tin cho module stress test (Base/Best/Worst) và xác nhận các giá trị DEMO.
Đọc giá trị demo từ dashboard/stress.json để file sườn luôn khớp với dashboard.
Run: uv run --no-project --with python-docx python -X utf8 scripts/build_stress_template.py <other_dir>"""
import json
import os
import sys

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

B = sys.argv[1]
CFG = json.load(open(os.path.join(B, "dashboard", "stress.json"), encoding="utf-8"))
OUT = os.path.join(B, "final", "BUS520_Group01_Suon_kich_ban.docx")
NAVY = RGBColor(0x1F, 0x38, 0x64)

d = Document()
sec = d.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, m, Cm(2.0))
st = d.styles["Normal"]
st.font.name = "Arial"; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after = Pt(4); st.paragraph_format.line_spacing = 1.1


def shade(cell, fill):
    tc = cell._tc.get_or_add_tcPr(); s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), fill); tc.append(s)


def h(text, lvl=1):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = True; r.font.color.rgb = NAVY
    r.font.size = Pt({0: 16, 1: 13, 2: 11.5}[lvl]); p.paragraph_format.space_before = Pt(10 if lvl else 0)
    return p


def para(text, italic=False):
    p = d.add_paragraph()
    for i, part in enumerate(text.split("**")):
        r = p.add_run(part); r.bold = i % 2 == 1; r.italic = italic
    return p


def table(rows, widths, fill_col=None):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j]); c.text = ""
            p = c.paragraphs[0]
            for k, part in enumerate(str(val).split("**")):
                r = p.add_run(part); r.bold = (i == 0) or k % 2 == 1; r.font.size = Pt(9.5)
            if i == 0:
                shade(c, "1F3864"); [setattr(r.font.color, "rgb", RGBColor(255, 255, 255)) for r in p.runs]
            elif fill_col is not None and j == fill_col:
                shade(c, "FFF2CC")
    d.add_paragraph()
    return t


h("BUS520 Nhóm 01 – File sườn kịch bản stress test (nhóm điền)", 0)
para("**Mục đích.** Đề bài yêu cầu dashboard có “Scenario stress-testing module: interactive toggles allowing dynamic adjustment "
     "of client parameters and/or market variables to demonstrate real-time shifts in the efficient frontier, optimal portfolio, "
     "and portfolio expected returns”. Theo lời thầy: chọn **1–2 biến đầu vào** (khách hàng hoặc thị trường), có nút "
     "**Base / Best / Worst**, đường biên tự vẽ lại, còn các chỉ số của danh mục đã đầu tư (HPR, Sharpe, Treynor, Jensen, IR) "
     "**giữ nguyên**.")
para("**Hiện trạng.** Claude đã làm sẵn bản DEMO trong dashboard (chế độ “Stress test: Base / Best / Worst”) với 2 biến dưới đây. "
     "Ô **vàng** là chỗ nhóm ghi. Cột “Đang dùng (DEMO)” là giá trị Claude đề xuất: ô nào nhóm đồng ý thì ghi “Giữ”, không "
     "đồng ý thì ghi giá trị mới **kèm nguồn** (tên báo/tổ chức, ngày, link). Giá trị nào ghi (DEMO) là chưa có nguồn thật.")
para("**Cách làm.** (1) Thành viên đóng vai khách hàng trả lời Phần B. (2) Các bạn còn lại tìm nguồn cho Phần A. "
     "(3) Ghi xong báo Claude “đã điền file sườn kịch bản”: Claude đọc file, cập nhật dashboard/stress.json, chạy lại và kiểm tra.")

h("Phần A. Biến đầu vào và giá trị Base / Best / Worst")
for n, v in enumerate(CFG["variables"], 1):
    h(f"A{n}. Biến {v['kind'].lower()}: {v['name']}", 2)
    rows = [["Mục cần ghi", "Hướng dẫn", "Đang dùng (DEMO)", "Nhóm ghi vào đây"],
            ["Tên biến và loại", "Biến khách hàng (mục tiêu, σ tối đa, thời hạn, nhu cầu tiền) làm dịch ĐIỂM chọn trên đường biên; "
             "biến thị trường (E(r), σ, tương quan, bộ mã) làm dịch CHÍNH ĐƯỜNG BIÊN.", f"{v['name']} ({v['kind']})", ""],
            ["Cơ chế tác động vào mô hình", "Biến này đổi tham số nào: E(r) mã nào, σ tối đa, mục tiêu, bộ mã…? Viết 1–2 câu.",
             v["transmission"], ""]]
    for c in CFG["scenarios"]:
        src = v["sources"][c]
        rows.append([f"Giá trị {c} ({v['unit']})",
                     {"Base": "Giá trị lúc lập danh mục 01/10/2026 (thường = bài nộp).",
                      "Best": "Trường hợp thuận lợi có cơ sở, không phải lạc quan tuỳ ý.",
                      "Worst": "Trường hợp bất lợi có cơ sở (tin thật, số liệu thật)."}[c],
                     f"{v['values'][c]:g}", ""])
        rows.append([f"Nguồn cho {c}", "Tên nguồn, ngày, link. Số liệu thị trường bắt buộc có nguồn thật; số liệu khách hàng lấy từ "
                     "buổi phỏng vấn đóng vai.", f"[{src['status']}] {src['text']}", ""])
    table(rows, [4.2, 7.3, 7.5, 6.7], fill_col=3)

h("Phần B. Câu hỏi cho thành viên đóng vai khách hàng")
table([["Câu hỏi", "Hướng dẫn", "Ví dụ trả lời", "Khách hàng trả lời"],
       ["1. Khi vợ mang thai/sinh sớm, anh chị chịu được mức dao động tối đa bao nhiêu mỗi năm?",
        "Đổi sang σ: dao động ±σ quanh E(r) trong khoảng 2/3 số năm. Có thể hỏi bằng tiền: “200 triệu có thể xuống tới bao nhiêu "
        "trong một năm xấu mà anh chị vẫn giữ?”", "σ tối đa 20%/năm (Worst DEMO)", ""],
       ["2. Trường hợp tốt (thu nhập tăng, chưa cần tiền) anh chị có nâng mức chịu rủi ro không?",
        "Nếu không đổi thì ghi “giữ 25%”.", "Giữ σ < 25% (Best DEMO)", ""],
       ["3. Mục tiêu lợi nhuận có đổi sau biến cố không?", "Nếu đổi, ghi mục tiêu mới để thêm làm biến thứ 2 hoặc thay biến σ.",
        "Giữ 15%/năm", ""],
       ["4. Nếu không đạt được 15% trong giới hạn rủi ro mới, anh chị chọn gì?",
        "Ba lựa chọn: (a) hạ mục tiêu, (b) chấp nhận rủi ro cao hơn, (c) thêm tiền gửi/trái phiếu (ngoài cách làm Week 5).",
        "(a) hạ mục tiêu, giữ GMV", ""]], [6.2, 8.0, 5.0, 6.5], fill_col=3)

h("Phần C. Tuỳ chọn: đổi bộ mã theo kịch bản (ví dụ của thầy: lãi suất cao → bộ ABC, lãi suất thấp → bộ ABD)")
table([["Kịch bản", "Hướng dẫn", "Ví dụ", "Nhóm ghi bộ mã (nếu muốn đổi)"],
       ["Base", "Bộ mã bài nộp.", "BMP–NT2–MWG–HPG", ""],
       ["Best", "Chỉ chọn trong 6 mã đã qua lọc định giá (BMP, NT2, DGW, MWG, HPG, PC1). Ghi lý do 1 câu.",
        "Giữ nguyên (đề xuất)", ""],
       ["Worst", "Như trên. Lưu ý: không tổ hợp 4 mã nào trong 6 mã có σ < 20%; muốn σ thấp hơn phải thêm tài sản ít rủi ro.",
        "Giữ nguyên, dùng GMV (đề xuất)", ""]], [3.0, 10.0, 5.5, 7.2], fill_col=3)

h("Phần D. Xác nhận các chỗ Claude đã sửa (ghi Đồng ý / Không + ý kiến)")
table([["Nội dung", "Đã sửa thế nào", "Nhóm xác nhận"],
       ["Số danh mục Monte Carlo", "Thống nhất 2.000 danh mục ở Excel, Report, hình và dashboard (trước đây Report ghi 5.000). "
        "Kết quả chính không đổi (Solver).", ""],
       ["Nhãn ESG", "IPS và Report ghi rõ “ESG / ethical preferences: negative (exclusion) ESG screen”.", ""],
       ["Bảng hiệu quả thị trường (Bước 2)", "Thêm bảng so sánh VN-Index với các thị trường khu vực và bảng hiệu quả ngành ở Việt Nam, "
        "dữ liệu đến 30/09/2026 (xem Report mục 2).", ""],
       ["Module stress test", "Thêm chế độ “Stress test: Base / Best / Worst” vào dashboard (bản DEMO ở Phần A).", ""]],
      [5.5, 13.5, 6.7], fill_col=2)
para("Slide PowerPoint chưa làm: làm sau cùng khi có lệnh.", italic=True)
d.core_properties.author = "Group 01"; d.core_properties.last_modified_by = "Group 01"
d.save(OUT)
print("saved", OUT)
