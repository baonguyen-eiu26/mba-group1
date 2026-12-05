"""Hướng dẫn tóm tắt cho nhóm (tiếng Việt), định dạng Word của nhóm. Số liệu lấy từ dashboard/model.py.
Run from other/: uv run --no-project --with python-docx --with pandas --with numpy --with scipy python -I -X utf8 scripts/build_guide.py"""
import json, os, sys
from docx.oxml.ns import qn

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(B, "dashboard"))
from docx_kit import Kit
import model

S = json.load(open(os.path.join(B, "analysis", "v4_summary.json"), encoding="utf-8"))
px = model.load_prices()
BASE = model.run({}, px, with_frontier=False)
F, V, A = BASE["formation"], BASE["review"], BASE["attribution"]
PF, NR, VI, V3 = (BASE["perf"][k] for k in ("Danh mục", "Không review", "VN-Index", "VN30"))
TK = BASE["tickers"]; I0 = F["inputs"]
pct = lambda x, d=1: f"{x * 100:.{d}f}%".replace(".", ",")
sp = lambda x, d=2: f"{x * 100:+.{d}f}%".replace(".", ",")
n2 = lambda x: f"{x:.2f}".replace(".", ",")
tr = lambda x: f"{x / 1e6:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".") + " triệu"
wf = lambda w: ", ".join(f"{t} {pct(w[t])}" for t in TK)

k = Kit(os.path.join(B, "templates", "TPL_BUS520_Group01_IPS.docx"), keep=2, body_sz=21, cell_sz=18,
        cell_line=252, cell_after=20, first_col_fill="f2f2f2")
# title of the kept cover lines
body = k.doc.element.body
ts = [t for t in list(body.iterchildren())[0].iter(qn("w:t"))]
ts[0].text = "HƯỚNG DẪN TÓM TẮT BÀI NHÓM – ĐỌC TRONG 15 PHÚT"
for t in ts[1:]: t.text = ""
W = 9638

k.para("", after=0)
k.para("Tài liệu nội bộ để cả nhóm cùng hiểu bài: **khách hàng cần gì → nhóm làm gì ở từng bước → ra con số nào → "
       "con số đó nghĩa là gì**. Mỗi bước ghi rõ nằm ở mục nào của Report, sheet nào của Excel và tab nào của dashboard. "
       "Bộ file: BUS520_Group01_IPS_Final.docx, BUS520_Group01_Report_Final.docx, BUS520_Group01_Portfolio_Model_Final.xlsx "
       "và thư mục dashboard (Streamlit).", jc="left")

# ---------------- 1. Big picture ----------------
k.h("1. Bức tranh tổng thể")
k.table([["Bước", "Trả lời câu hỏi", "Kết quả chính", "Ở đâu"],
         ["0. Input", "Khách hàng là ai, cần gì, chịu được rủi ro đến đâu?",
          "Vợ chồng 32 tuổi, 200 triệu, 2 năm, mục tiêu 15%/năm", "IPS mục 1–3; Report mục 1"],
         ["1. IPS", "Luật chơi: mục tiêu, giới hạn rủi ro, ràng buộc?",
          "σ < 25%; P(lỗ > 15%/năm) ≤ 15%; 100% cổ phiếu HOSE; ≤ 40%/mã; Rf 4,55%; MRP 3,72%",
          "IPS; Excel Inputs, Dashboard"],
         ["2. Thị trường & ngành", "Đầu tư ở đâu, ngành nào hưởng lợi?",
          "Việt Nam; 4 yếu tố vĩ mô → thép & VLXD, bán lẻ, điện, cảng", "Report mục 2; Excel SectorScreen"],
         ["3. Cổ phiếu & danh mục", "Mã nào tốt và rẻ? Phân bổ bao nhiêu?",
          "52 mã → 12 đạt chất lượng → 6 định giá thấp → 9 tổ hợp → chọn BMP–NT2–MWG–HPG: " + wf(F["w"]),
          "Report mục 3; Excel StockScreen, Combos, Stats, MonteCarlo, Optimal; Dashboard tab Đường biên"],
         ["4a. Review 02/11", "Có gì thay đổi? Có cần điều chỉnh?",
          "Vợ mang thai sớm → giảm rủi ro → GMV: " + wf(V["w"]), "Report mục 4; IPS phần sửa đổi"],
         ["4b. Đánh giá", "Danh mục làm tốt hay kém so với thị trường?",
          f"HPR {sp(PF['HPR'])} vs VN-Index {sp(VI['HPR'])}; Sharpe {n2(PF['Sharpe'])}; Jensen {sp(PF['Jensen'], 1)}",
          "Report mục 5; Excel Holding, Performance; Dashboard tab Hiệu quả"],
         ["Kết luận", "Khuyến nghị gì cho 22 tháng còn lại?",
          "Giữ 4 mã ở tỷ trọng GMV; theo dõi biên lợi nhuận BMP và nguồn khí NT2; review lại IPS khi em bé chào đời",
          "Report mục 6–7"]],
        [1500, 2300, 3838, 2000])
k.caption("Bảng 1. Đi từ input đến kết luận.")

# ---------------- 2. Input ----------------
k.h("2. Input: thông tin và yêu cầu của khách hàng")
k.table([["Thông tin", "Nội dung", "Ý nghĩa cho bài"],
         ["Khách hàng", "Vợ chồng mới cưới, cùng 32 tuổi, nhân viên văn phòng, thu nhập ổn định ~600 triệu/năm, không nợ",
          "Thu nhập ổn định + không nợ → khả năng chịu rủi ro cao"],
         ["Vốn", "200 triệu VND tiền nhàn rỗi (~4 tháng thu nhập)", "Mất một phần không ảnh hưởng sinh hoạt"],
         ["Kỳ hạn", "2 năm (10/2026 – 9/2028); bài đánh giá 01/10 – 30/11/2026, review 02/11",
          "Kỳ hạn ngắn-trung → cần giới hạn lỗ"],
         ["Mục tiêu", "15%/năm (≈ 64,5 triệu sau 2 năm) để lo cho con đầu lòng; là mong muốn, không bắt buộc",
          "Mục tiêu cao → phải chọn cổ phiếu có E(r) cao"],
         ["Rủi ro", "Chấp nhận biến động nhưng không chấp nhận lỗ > 15% trong 1 năm",
          "Thành 2 giới hạn: σ < 25% và P(lỗ > 15%) ≤ 15%"],
         ["Ràng buộc", "Chỉ cổ phiếu HOSE, không vay ký quỹ, không bán khống; phí 0,15%/chiều; thuế 0,1% khi bán; "
          "sàng lọc ESG loại trừ: thuốc lá, cờ bạc, than, BĐS nhà ở", "Giới hạn tập cổ phiếu được chọn"],
         ["Sự kiện 02/11", "Người vợ mang thai sớm hơn dự kiến, chi phí sinh đến trong ~9 tháng",
          "Khả năng chịu rủi ro giảm → review về GMV"]], [1500, 5038, 3100])
k.caption("Bảng 2. Input của khách hàng.")
k.para("**Để đạt mục tiêu cần làm gì?** Muốn 15%/năm mà vẫn giữ σ < 25% thì không thể chỉ mua một mã "
       "(mỗi mã có σ 27–34%). Nhóm phải (1) chọn thị trường và ngành có lực đẩy vĩ mô, (2) chọn cổ phiếu tốt và đang rẻ "
       "để có biên an toàn, (3) kết hợp các mã có tương quan thấp để σ danh mục giảm, chọn đúng điểm trên đường biên hiệu "
       "quả có E(r) = 15% và σ nhỏ nhất, (4) theo dõi, review khi có thay đổi và đo hiệu quả sau phí, thuế.")

# ---------------- 3. Steps ----------------
k.h("3. Cách làm từng bước")
k.h("Bước 1 – Viết IPS (luật chơi)", 2)
k.bullet("**Mục tiêu lợi nhuận:** 15%/năm, tổng lợi nhuận (lãi vốn + cổ tức). Quy tắc dự phòng: nếu không danh mục "
         "nào đạt 15% trong giới hạn rủi ro thì lấy E(r) cao nhất có thể.")
k.bullet("**Mục tiêu rủi ro:** σ < 25%/năm và xác suất lỗ hơn 15% trong 1 năm ≤ 15%, tính bằng phân phối chuẩn "
         "P = Φ((−15% − E(r)) / σ) (dạng safety-first).")
k.bullet("**Phân bổ:** 100% cổ phiếu (đúng phương pháp Week 5), 4 mã thuộc 3–4 ngành, tối đa 2 mã/ngành, 0–40%/mã.")
k.bullet("**Thông số thị trường:** Rf = 4,55% (lợi suất trúng thầu TPCP 15 năm, tháng 8/2026); "
         "Rm − Rf = 3,72% (Damodaran, cập nhật 7/2026). Benchmark: VN-Index (chính), VN30 (phụ).")
k.h("Bước 2 – Chọn thị trường và ngành", 2)
k.bullet("**Vì sao Việt Nam:** mục tiêu chi tiêu bằng VND nên không có rủi ro tỷ giá; FTSE Russell nâng hạng lên "
         "Secondary Emerging hiệu lực 21/9/2026; GDP 9 tháng +9,01%.")
k.bullet("**4 yếu tố vĩ mô → 4 ngành:** đầu tư công (giải ngân 52,9% kế hoạch) → thép & VLXD; tiêu dùng nội địa "
         "(bán lẻ +13,3%) → bán lẻ; sản xuất công nghiệp (+11,9%), điện (+9,3%) → điện; xuất khẩu & FDI → cảng, logistics.")
k.bullet("**Ngành tránh:** ngân hàng, chứng khoán, BĐS (lãi vay tăng, nợ xấu tăng); dầu khí (Brent 105 USD do yếu tố "
         "địa chính trị, không bền).")
k.bullet("**Kiểm chứng định lượng:** bảng điểm 13 ngành (P/E so với lịch sử, ROE, tăng trưởng EPS, lực đẩy vĩ mô) cho thép, "
         "bán lẻ, điện đứng đầu trong các ngành đầu tư được.")
k.h("Bước 3 – Chọn cổ phiếu và xây danh mục", 2)
k.bullet("**Lọc chất lượng:** 52 mã top-200 HOSE trong 4 ngành; EPS > 0, ROE ≥ 10%, nợ/vốn ≤ 1,5, giá trị giao dịch "
         "≥ 9 tỷ/ngày → còn 12 mã.")
k.bullet("**Lọc định giá (Week 6):** P = E/k + PVGO với k = Rf + β(Rm − Rf). Mã rẻ khi P/E < P/E trung bình 5 năm, "
         "P/E theo EPS trung bình 3 năm cũng thấp hơn, PVGO/P ≤ 50% và EPS tăng → 6 ứng viên: BMP, HPG, PC1, MWG, DGW, NT2. "
         "Cả 5 mã cảng bị loại ở bước này.")
k.bullet("**Ước lượng:** 3 năm lợi suất ngày đến 30/09/2026 (" + str(I0["n"]) + " quan sát); "
         "E(r) = (1 + trung bình ngày)^252 − 1; σ = độ lệch chuẩn ngày × √252; β so với VN-Index.")
k.table([["Mã", "E(r) lịch sử", "σ năm", "β", "CAPM k", "Tỷ trọng 01/10", "Tỷ trọng 02/11"]] +
        [[t, pct(I0["hist"][t]), pct(I0["sd"][t]), n2(I0["beta"][t]), pct(I0["capm"][t]), pct(F["w"][t]), pct(V["w"][t])]
         for t in TK] +
        [["Danh mục", pct(F["E"]), pct(F["sigma"]), n2(F["beta_p"]), pct(F["capm_p"]), "100%", "100%"]],
        [1638, 1400, 1300, 1100, 1300, 1450, 1450], right=range(1, 7), bold_rows=(5,), fill_rows={5: "deeaf6"})
k.caption("Bảng 3. Đầu vào và tỷ trọng (Excel Stats, Optimal).")
k.bullet("**Tổ hợp:** 15 tổ hợp 4 mã từ 6 ứng viên, 9 tổ hợp đúng luật ngành; với mỗi tổ hợp tìm tỷ trọng có E(r) = 15% "
         "và σ nhỏ nhất; 5 tổ hợp đạt mọi giới hạn IPS; chọn tổ hợp σ thấp nhất: BMP–NT2–MWG–HPG (σ 21,29%).")
k.bullet("**Đường biên hiệu quả:** 2.000 danh mục ngẫu nhiên (RAND/SUM) vẽ vùng khả thi; Solver tìm điểm chính xác. "
         f"Kết quả σ {pct(F['sigma'])}, P(lỗ > 15%) {pct(F['P'])} → đạt IPS.")
k.bullet("**Vì sao NT2 có E(r) thấp nhất (3%) mà tỷ trọng lớn nhất?** Vì NT2 tương quan thấp nhất với 3 mã còn lại nên "
         "giúp giảm σ danh mục nhiều nhất. Tối ưu danh mục quan tâm đến đóng góp vào rủi ro chung, không chỉ E(r) từng mã.")
k.h("Bước 4 – Review 02/11 và đánh giá hiệu quả", 2)
k.bullet("**Review (dữ liệu đến 30/10):** thị trường: VN-Index −1,5% trong tháng 10; khách hàng: vợ mang thai sớm → "
         "chuyển mục tiêu sang σ thấp nhất (GMV) với cùng 4 mã; KQKD quý 3: HPG +106%, MWG kỷ lục, NT2 +95%, BMP −8,9% "
         "(giá PVC tăng, cần theo dõi). Không mã nào gãy luận điểm → giữ cả 4, chỉ đổi tỷ trọng.")
k.bullet(f"**Giao dịch 02/11:** bán {tr(A['trade']['sold'])}, mua {tr(A['trade']['bought'])}, phí + thuế "
         f"{A['trade']['costs']:,.0f} VND. σ chỉ giảm {pct(V['old_sigma'], 2)} → {pct(V['sigma'], 2)} vì tỷ trọng cũ đã gần GMV; "
         "muốn giảm rủi ro mạnh hơn phải có tiền mặt/trái phiếu (ngoài phương pháp 100% cổ phiếu).")
k.bullet("**Mô phỏng nắm giữ:** mua số cổ phiếu nguyên ở giá đóng cửa 01/10, phí 0,15% mỗi chiều, thuế 0,1% khi bán, "
         "tiền thừa không sinh lãi; đánh giá đến 30/11/2026 (60 ngày lịch, 42 phiên).")

# ---------------- 4. Results ----------------
k.h("4. Kết quả và kết luận")
k.table([["Chỉ số", "Danh mục", "Không review", "VN-Index", "VN30"],
         ["Tổng lợi nhuận kỳ (HPR)"] + [sp(d["HPR"]) for d in (PF, NR, VI, V3)],
         ["Năm hoá (EAR)"] + [pct(d["EAR"]) for d in (PF, NR, VI, V3)],
         ["σ năm hoá"] + [pct(d["Vol"]) for d in (PF, NR, VI, V3)],
         ["β thực tế"] + [n2(d["Beta"]) for d in (PF, NR, VI, V3)],
         ["Sharpe"] + [n2(d["Sharpe"]) for d in (PF, NR, VI, V3)],
         ["Treynor"] + [pct(d["Treynor"]) for d in (PF, NR, VI, V3)],
         ["Jensen α"] + [sp(d["Jensen"], 1) for d in (PF, NR)] + ["–", "–"],
         ["Information ratio"] + [n2(d["IR"]) for d in (PF, NR)] + ["–", n2(V3["IR"])],
         ["Sụt giảm tối đa"] + [pct(d["MDD"]) for d in (PF, NR, VI, V3)]],
        [3238, 1600, 1600, 1600, 1600], right=range(1, 5))
k.caption("Bảng 4. Hiệu quả 01/10 – 30/11/2026 sau mọi phí, thuế (Excel Performance; dashboard kịch bản 0).")
k.bullet(f"**Kết quả:** 200 triệu → {tr(BASE['end_value'])} (lãi {tr(BASE['money']['profit'])}), trong khi VN-Index "
         f"giảm {pct(-VI['HPR'], 2)}: vượt thị trường {pct(PF['HPR'] - VI['HPR'], 2)} điểm %.")
ct = A["contrib"]
k.bullet(f"**Vì sao thắng?** (1) β thấp ({n2(PF['Beta'])}): phần do thị trường chỉ là {sp(A['market_part'])}; "
         f"(2) chọn cổ phiếu: phần riêng {sp(A['specific_part'])}, gần như toàn bộ từ NT2 ("
         + ", ".join(f"{t} {tr(ct[t]['Đóng góp (VND)'])}" for t in ["NT2", "HPG", "MWG", "BMP"]) + ").")
k.bullet(f"**Review gần như không đổi kết quả:** nếu không review, HPR {sp(NR['HPR'])} (chênh {sp(A['review_effect'])}).")
k.bullet("**Khuyến nghị:** giữ 4 mã ở tỷ trọng GMV (BMP ~21%, NT2 ~36%, MWG ~10%, HPG ~33%) cho 22 tháng còn lại; "
         "theo dõi biên lợi nhuận BMP (giá PVC) và nguồn khí NT2 mỗi quý; tái cân bằng sau mỗi báo cáo quý hoặc khi một mã "
         "vượt 40%; review lại IPS khi em bé chào đời.")

# ---------------- 5. Glossary ----------------
k.h("5. Các chỉ số: công thức, ý nghĩa, số của nhóm")
k.table([["Chỉ số", "Công thức", "Ý nghĩa – đọc thế nào", "Số của nhóm"],
         ["E(r) lịch sử", "(1 + r̄ ngày)^252 − 1", "Lợi nhuận kỳ vọng nếu quá khứ lặp lại", f"Danh mục {pct(F['E'])}"],
         ["σ", "sd ngày × √252", "Mức dao động; càng cao càng rủi ro", f"{pct(F['sigma'])} (< 25%)"],
         ["Tương quan ρ", "corr(rᵢ, rⱼ)", "Thấp → đa dạng hoá tốt, σ danh mục giảm", "0,24 – 0,55"],
         ["β", "Cov(rᵢ, r_VNI) / Var(r_VNI)", "Nhạy với thị trường; β < 1: dao động ít hơn VN-Index", f"Σwβ {n2(F['beta_p'])}"],
         ["CAPM k", "Rf + β(Rm − Rf)", "Lợi nhuận tối thiểu đòi hỏi cho mức β; dùng định giá và kiểm tra mục tiêu 15%",
          f"{pct(F['capm_p'])}"],
         ["PVGO/P", "1 − 1/(k × P/E)", "Phần giá trả cho tăng trưởng; âm = giá chưa tính tăng trưởng (rẻ)", "NT2 −168%, BMP −60%"],
         ["P(lỗ > 15%)", "Φ((−15% − E) / σ)", "Xác suất lỗ quá 15% trong 1 năm (safety-first)", f"{pct(F['P'])} (≤ 15%)"],
         ["Đường biên hiệu quả", "min σ tại mỗi E(r)", "Tập danh mục tốt nhất; danh mục chọn nằm trên đường này", "Điểm E 15%"],
         ["GMV", "min σ, không ràng buộc E(r)", "Danh mục rủi ro thấp nhất có thể với các mã đã chọn", f"σ {pct(V['sigma'])} (02/11)"],
         ["HPR", "V cuối / V đầu − 1", "Lãi thực tế cả kỳ, sau phí thuế", sp(PF["HPR"])],
         ["EAR", "(1 + HPR)^(365/60) − 1", "Năm hoá để so với Rf; phóng đại vì kỳ chỉ 60 ngày", pct(PF["EAR"])],
         ["Sharpe", "(EAR − Rf) / σ", "Lợi nhuận vượt Rf trên mỗi đơn vị rủi ro tổng", n2(PF["Sharpe"])],
         ["Treynor", "(EAR − Rf) / β thực tế", "Lợi nhuận vượt Rf trên mỗi đơn vị rủi ro thị trường", pct(PF["Treynor"])],
         ["Jensen α", "EAR − [Rf + β_ex(Rm − Rf)]", "Vượt mức CAPM đòi hỏi; > 0 là tạo giá trị (β_ex = Σwβ theo thầy)",
          sp(PF["Jensen"], 1)],
         ["Tracking error", "sd(r_DM − r_VNI) × √252", "Độ lệch so với benchmark", "–"],
         ["Information ratio", "(EAR_DM − EAR_VNI) / TE", "Vượt benchmark trên mỗi đơn vị lệch; > 0,5 là tốt", n2(PF["IR"])],
         ["Max drawdown", "min(V / đỉnh trước đó − 1)", "Mức sụt sâu nhất từ đỉnh", pct(PF["MDD"])]],
        [1700, 2300, 3838, 1800])
k.caption("Bảng 5. Từ điển chỉ số.")
k.para("**CAPM và lịch sử – dùng cả hai, vai trò khác nhau.** E(r) lịch sử là đầu vào chính để tính tỷ trọng (đúng "
       "Week 5). CAPM dùng để (1) tính k khi định giá P = E/k + PVGO, (2) kiểm tra tính thực tế của mục tiêu: CAPM chỉ đòi "
       f"{pct(F['capm_p'])} so với 15% nên mục tiêu dựa vào giả định đà tăng của quá khứ tiếp diễn (chủ yếu BMP 39%/năm), "
       "(3) tính Jensen α. Dashboard kịch bản 6: nếu dùng CAPM làm E(r) thì 15% không khả thi và IPS phải dùng quy tắc dự phòng.")

# ---------------- 6. Q&A ----------------
k.h("6. Câu hỏi giảng viên có thể hỏi")
qa = [
    ("Vì sao không dùng CAPM để tính tỷ trọng?", "Theo Week 5 dùng lịch sử; CAPM cho E(r) chỉ 7–9%/mã nên không mã nào "
     "đạt 15%. CAPM được dùng làm kiểm tra thực tế và cho Jensen (xem mục 5)."),
    ("Vì sao NT2 E(r) thấp nhất mà tỷ trọng cao nhất?", "Tương quan thấp → giảm σ danh mục; tối ưu theo rủi ro chung."),
    ("Ngưỡng thanh khoản 9 tỷ/ngày có tuỳ tiện không?", "Là lựa chọn của nhóm, nêu rõ trong IPS: ở 10 tỷ không tổ hợp nào "
     "đạt 15% trong giới hạn σ; ở 9 tỷ vị thế lớn nhất (~80 triệu) vẫn < 1% giá trị giao dịch một ngày."),
    ("Review về GMV mà σ chỉ giảm chút ít, có ý nghĩa không?", "Tỷ trọng cũ đã gần GMV; với 100% cổ phiếu không giảm σ "
     "được nhiều hơn. Muốn giảm mạnh phải thêm tiền mặt/trái phiếu – nêu ở phần bài học."),
    ("EAR 21% có đáng tin?", "Năm hoá từ 60 ngày nên phóng đại; đọc kèm HPR +3,23%."),
    ("Jensen dùng β nào, Treynor dùng β nào?", f"Jensen dùng β ex-ante Σwβ = {n2(F['beta_p'])} theo hướng dẫn của thầy; "
     f"Treynor dùng β thực tế trong kỳ {n2(PF['Beta'])}."),
    ("Danh mục thắng nhờ may mắn hay kỹ năng?", "Một phần nhờ β thấp trong thị trường giảm, phần lớn nhờ NT2 (luận điểm "
     "khấu hao giảm, lợi nhuận quý 3 +95% đã được xác nhận). 2 tháng dữ liệu chỉ mang tính tham khảo."),
    ("Nếu vợ sinh sớm và cần tiền trước hạn, nhóm xử lý thế nào?", "Không bán hết: chỉ bán đủ số tiền cần, ưu tiên bán mã "
     "đang vượt tỷ trọng GMV (vừa có tiền vừa tái cân bằng). Dashboard chế độ \"Biến cố\" chứng minh bằng giá thật: phương án "
     "này có tài sản còn lại cao nhất ở trường hợp xấu nhất; bán hết là phương án tệ nhất. Đồng thời cập nhật IPS: thêm nhu cầu "
     "thanh khoản."),
]
k.table([["Câu hỏi", "Trả lời gợi ý"]] + [[q, a] for q, a in qa], [3300, 6338])
k.caption("Bảng 6. Hỏi – đáp.")

# ---------------- 7. Dashboard ----------------
k.h("7. Dashboard Streamlit: stress test, biến cố và kịch bản")
k.para("Thư mục **dashboard** chạy cùng mô hình với Report và Excel (bài nộp khớp từng đồng: 206.453.887 VND). Thanh bên có "
       "5 chế độ, chọn chế độ nào thì mọi chỉ số, biểu đồ và kiểm tra IPS cập nhật ngay:")
k.bullet("**Bài nộp (gốc):** đúng số liệu Report.")
k.bullet("**Stress test Base / Best / Worst (theo yêu cầu đề bài và lời thầy):** 2 biến đầu vào (giá nhựa PVC → E(r) BMP; "
         "σ tối đa khách chấp nhận), 3 nút Base/Best/Worst và thanh trượt; đường biên, danh mục tối ưu và E(r) kỳ vọng vẽ lại, "
         "kết quả thực tế của danh mục đã đầu tư giữ nguyên (mục 9).")
k.bullet("**Biến cố – vợ sinh sớm, cần tiền trước hạn:** 2 thanh trượt cố định cho biến cố: **số tiền cần rút** và "
         "**ngày cần tiền**; dashboard so sánh 4 cách xử lý và tự chọn phương án tối ưu (mục 8).")
k.bullet("**Tùy chỉnh:** tự kéo/nhập mọi thông số (mục tiêu E(r), σ tối đa, tỷ trọng tối đa, Rf, MRP, cách tính E(r), "
         "nhân σ, tương quan, cú sốc giá, vốn, nộp/rút, quỹ dự phòng, ngày kết thúc) để thấy chỉ số biến thiên liên tục.")
k.bullet("**Kịch bản khác:** các tình huống soạn sẵn trong scenarios.json (bảng 9).")
k.para("**Cách chạy:** tải thư mục BUS520_Group01_Dashboard về máy rồi bấm đúp **Chay_dashboard.bat** (Windows) hoặc "
       "**Chay_dashboard.command** (Mac). Lần đầu file tự cài môi trường Python và thư viện (1–3 phút), sau đó tự tìm cổng "
       "trống, chạy dashboard ở localhost và mở trình duyệt; giữ cửa sổ đen mở trong lúc dùng. Chi tiết trong README.md. Thêm kịch bản: sửa scenarios.json theo README.md, chỉ ghi thông số khác bài "
       "nộp; thông số giả định ghi \"GIẢ ĐỊNH\", thông số thật ghi nguồn.", jc="left")

k.h("8. Xử lý biến cố: vợ sinh sớm, cần tiền trước hạn")
AMT = 20_000_000
cmp = model.event_compare({}, AMT, px); rk = model.event_rank(cmp)
k.para("**Tình huống.** Ngày 02/11 nhóm biết người vợ mang thai sớm (IPS). Giả định em bé sinh sớm và gia đình cần "
       "**20 triệu** trước kỳ hạn (chi phí sinh tham khảo 7–12 triệu ở BV An Bình – Medpro 4/2026, 15–20 triệu ở bệnh viện quốc "
       f"tế – Pharmacity). Vì chưa biết ngày cần tiền, mỗi cách xử lý được chạy cho **mọi phiên từ 03/11 đến 30/11** "
       f"({cmp['Ngày cần tiền'].nunique()} phiên, giá thật, có phí và thuế). Khả năng chịu rủi ro của khách đã giảm nên tiêu chí "
       "chọn là **tài sản còn lại cao nhất trong trường hợp xấu nhất** (maximin).")
k.table([["Cách xử lý (xếp hạng)", "Xấu nhất", "Trung bình", "Tốt nhất", "Phí + thuế TB"]] +
        [[r["Phương án"], tr(r["Xấu nhất"]), tr(r["Trung bình"]), tr(r["Tốt nhất"]), f"{r['Phí TB']:,.0f}".replace(",", ".")]
         for _, r in rk.iterrows()], [4238, 1350, 1350, 1350, 1350], right=(1, 2, 3, 4), bold_rows=(1,), fill_rows={1: "deeaf6"})
k.caption("Bảng 8. Tài sản còn lại ngày 30/11 sau khi đã chi 20 triệu, theo mọi ngày có thể cần tiền "
          f"(không có biến cố: {tr(BASE['end_value'])}).")
k.bullet(f"**Tối ưu: {rk.iloc[0]['Phương án']}.** Chỉ bán đủ số tiền cần, bán trước mã đã tăng vượt tỷ trọng GMV: vừa có "
         "tiền đúng hạn vừa đưa danh mục về mục tiêu rủi ro thấp nhất, phần còn lại tiếp tục hưởng lợi nhuận.")
k.bullet("**Bán toàn bộ là tệ nhất:** kết quả phụ thuộc may rủi vào ngày bán (chênh lệch tốt–xấu gần 8 triệu), tốn phí + "
         "thuế gấp đôi, phần tiền thừa nằm im không sinh lời.")
k.bullet("**Quỹ dự phòng từ 02/11:** không phụ thuộc ngày cần tiền (rủi ro thời điểm bằng 0) nhưng trong dữ liệu thật thua nhẹ "
         "vì 02/11 là lúc danh mục đang thấp; phương án này sẽ thắng nếu thị trường giảm mạnh sau ngày biết tin. Nếu ngày cần "
         "tiền đã rõ và rất gần, nên chuyển phần đó sang tiền mặt/tiền gửi.")
k.bullet("**Cập nhật IPS:** thêm nhu cầu thanh khoản (số tiền, thời điểm dự kiến); giữ mục tiêu σ thấp nhất (GMV); quy tắc rút "
         "tiền: chỉ bán đủ số cần, ưu tiên mã vượt tỷ trọng.")

rows = [["Kịch bản khác", "Tỷ trọng 01/10", "σ", "Đạt IPS", "HPR", "Lãi ròng"]]
for sc in json.load(open(os.path.join(B, "dashboard", "scenarios.json"), encoding="utf-8")):
    r = model.run({a: b for a, b in sc.items() if a in model.BASE}, px, with_frontier=False)
    f, pf = r["formation"], r["perf"]["Danh mục"]
    rows.append([sc["name"], ", ".join(f"{t} {w * 100:.0f}" for t, w in f["w"].items()), pct(f["sigma"]),
                 "Có" if all(c[2] for c in r["checks"]) else "Không", sp(pf["HPR"]), tr(r["money"]["profit"])])
k.table(rows, [3338, 2300, 800, 800, 1000, 1400], right=(2, 4, 5), sz=16)
k.caption("Bảng 9. Kết quả các kịch bản soạn sẵn (HPR là lợi suất theo thời gian, loại ảnh hưởng của tiền nộp/rút).")
k.note("Kịch bản ghi \"GIẢ ĐỊNH\" là tình huống giả lập để thảo luận, không phải dữ liệu thật. Vốn 300 triệu: lợi suất % gần "
       "như không đổi (cổ phiếu không có lợi thế quy mô), chỉ số tiền lãi tăng.")

# ---------------- 9. Stress test ----------------
SCF = json.load(open(os.path.join(B, "dashboard", "stress.json"), encoding="utf-8"))
k.h("9. Stress test Base / Best / Worst")
k.para("**Yêu cầu.** Đề bài: nút tương tác thay đổi thông số khách hàng và/hoặc biến thị trường để thấy đường biên, danh mục tối ưu "
       "và E(r) kỳ vọng thay đổi tức thì. Thầy: chọn 1–2 biến, có nút Base/Best/Worst, đường biên tự cập nhật, các chỉ số đã thực hiện "
       "(HPR, Sharpe, Treynor, Jensen, IR) giữ nguyên vì giá thật trong kỳ không đổi.", jc="left")
k.table([["Biến", "Base", "Best", "Worst", "Cơ chế tác động"]] +
        [[v["name"] + f" ({v['unit']})"] + [f"{v['values'][c]:g}" + ("" if v["sources"][c]["status"] == "nguồn thật" else " (DEMO)")
                                            for c in ("Base", "Best", "Worst")] + [v["transmission"]] for v in SCF["variables"]],
        [2600, 900, 900, 900, 4338], sz=16)
k.caption("Bảng 10. Hai biến của stress test (DEMO = Claude đề xuất, nhóm xác nhận trong file sườn BUS520_Group01_Suon_kich_ban.docx).")
rows = [["Kịch bản", "BMP", "NT2", "MWG", "HPG", "E(r)", "σ", "P(lỗ>15%)", "Đạt IPS"]]
for c in ("Base", "Best", "Worst"):
    r = model.run(model.stress_scn(SCF, c), px, with_frontier=False); f = r["formation"]
    rows.append([c] + [pct(f["w"][t]) for t in ("BMP", "NT2", "MWG", "HPG")] + [pct(f["E"]), pct(f["sigma"]), pct(f["P"]),
                "Có" if all(x[2] for x in r["checks"]) else "Không"])
k.table(rows, [1300, 900, 900, 900, 900, 1000, 1000, 1300, 1338], right=(1, 2, 3, 4, 5, 6, 7), sz=16)
k.caption("Bảng 11. Danh mục tối ưu ngày 01/10 theo từng kịch bản.")
for c in ("Best", "Worst"):
    k.bullet(f"**{c}:** {SCF['scenarios'][c]['story']} {SCF['scenarios'][c]['action']}")
k.bullet("**Vì sao không tính lại HPR, Sharpe… theo kịch bản:** kịch bản chỉ đổi giả định kỳ vọng tại ngày lập danh mục; giá thật "
         "01/10–30/11 đã xảy ra nên kết quả của khách là cố định. Dashboard có ô tham khảo \"nếu đã chọn danh mục kịch bản\" để nhìn "
         "lại, ghi rõ là giả định.")

for sec in k.doc.sections:
    for t in sec.footer._element.iter(qn("w:t")):
        if "IPS" in (t.text or ""): t.text = t.text.replace("IPS", "Hướng dẫn")
out = os.path.join(B, "final", "BUS520_Group01_Huong_dan_tom_tat.docx")
k.save(out); print("saved", out)
