"""Tab-4 content for the lecturer's timeline (invest 01/10/2026, evaluate 30/11/2026) -> research/pick_data.json"""
import json, os, pandas as pd
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = os.path.join(B, "analysis"); R = os.path.join(B, "research")
S = json.load(open(os.path.join(A, "oct_summary.json")))
scr = pd.read_csv(os.path.join(A, "top200_screen_o2026.csv"), index_col=0)
pk = pd.read_csv(os.path.join(A, "pe_kg_o2026.csv"), index_col=0)
sec = pd.read_csv(os.path.join(A, "top200_sectors_o2026.csv"), index_col=0)
PROJ = json.load(open(os.path.join(R, "projects_oct2026.json"), encoding="utf-8"))
def load(fn):
    p = os.path.join(R, fn); return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
MJS = load("macro_jun_sep2026.json")
REC = {}
for fn in ["recent_banks.json", "recent_retail_sec.json", "recent_industry.json", "recent_macro.json"]:
    for k, v in load(fn).items():
        if isinstance(v, list): REC.setdefault(k, []).extend(v)
def dkey(d):
    try: dd, mm, yy = d.split("/"); return (int(yy), int(mm), int(dd))
    except Exception: return (0, 0, 0)
pre = lambda items: sorted([x for x in (items if isinstance(items, list) else []) if isinstance(x, dict) and x.get("fact") and dkey(x.get("date", "")) <= (2026, 9, 30)], key=lambda x: dkey(x["date"]), reverse=True)
post = lambda items: sorted([x for x in (items if isinstance(items, list) else []) if isinstance(x, dict) and x.get("fact") and dkey(x.get("date", "")) > (2026, 9, 30)], key=lambda x: dkey(x["date"]), reverse=True)
vn = lambda v, f=".1f": format(v, f).replace(".", ",").replace("-", "−")
W = S["best_sim"]["weights"]; P = S["perf"]["Portfolio"]; BM = S["benchmarks"]; ST = S["stocks"]


def T2(name):
    r = sec.loc[name]
    return [["12 tháng", round(r["12m cap-wt (%)"], 1), "%"], ["EPS trung vị", round(r["Median EPS growth (%)"], 1), "%"],
            ["P/E", round(r["Median P/E"], 1), ""], ["P/E so với TB 5 năm", round(r["P/E vs own 5Y"], 2), "×"], ["Điểm ngành", round(r["Quant score"], 2), ""]]


def M(t):
    s, k = scr.loc[t], pk.loc[t]; f = lambda v, d=1: None if pd.isna(v) else round(float(v), d)
    return {"pe": f(s["P/E"]), "pe5": f(s["P/E 5Y avg"]), "pb": f(s["P/B"], 2), "roe": f(s["ROE (%)"]), "eps": f(s["EPS growth YoY (%)"]),
            "npl": f(s["NPL (%)"], 2), "de": f(s["D/E"], 2), "liq": f(s["Value traded 20D (bn)"], 0), "beta": f(k["Beta (3y vs VN-Index)"], 2),
            "k": f(k["k (%)"]), "gp": f(k["g priced in (%)"]), "gs": f(k["g sustainable (%)"]), "w": f(W.get(t, 0) * 100) if t in W else None}


def pj(t, keys=("growth", "results", "red_flags")):
    out = []
    for k in keys: out += PROJ.get(t, {}).get(k, [])
    return pre(out)


def kg_text(t):
    k = pk.loc[t]
    return (f"k = 4,55% + β {vn(k['Beta (3y vs VN-Index)'], '.2f')} × 3,9% = {vn(k['k (%)'])}%. Với P/E {vn(k['P/E'])} và tỷ lệ chi trả {vn(k['Payout']*100, '.0f')}%, "
            f"thị trường đang định giá mức tăng trưởng g ≈ {vn(k['g priced in (%)'])}%/năm, thấp hơn mức công ty có thể tự tài trợ (g = tỷ lệ giữ lại × ROE ≈ {vn(k['g sustainable (%)'])}%). "
            f"P/E chỉ bằng {vn(k['P/E vs own 5Y'], '.2f')} lần trung bình 5 năm.")


INTRO = ("Tab này đi theo đúng 4 bước thầy hướng dẫn: <b>đầu tư từ 01/10/2026 đến 30/11/2026</b> (mục tiêu của khách là 2 tháng), "
         "chỉ phân tích thị trường Việt Nam, chọn ngành từ yếu tố vĩ mô, chọn cổ phiếu <b>bị định giá thấp</b> bằng chỉ số và P/E theo công thức k − g, "
         "tỷ trọng lấy từ danh mục có Sharpe cao nhất trong 3.500 danh mục ngẫu nhiên. Tại ngày 01/10 chỉ dùng tin đăng đến 30/9/2026; "
         "tin tháng 10–11 chỉ dùng cho bước rà soát và đánh giá. Mỗi thẻ có ô <b>Nhóm góp ý</b>.")
STEPS = [["Bước 1 · Khách hàng", "nhóm tự phỏng vấn, tóm tắt 1–2 đoạn: mục tiêu lợi nhuận, rủi ro, ràng buộc"],
         ["Bước 2 · Ngành", "3–5 yếu tố vĩ mô và thị trường tài chính đến 30/9/2026 → ngành hưởng lợi trực tiếp; quét top 200 mã HOSE theo ngành ICB"],
         ["Bước 3a · Cổ phiếu", "trong mỗi ngành: chỉ số kế toán + P/E; P/E = chi trả × (1+g)/(k−g); g phải có dự án thật; loại mã có cờ đỏ; tối đa 5 mã"],
         ["Bước 3b · Danh mục", "giá 3 năm đến 30/9/2026, 3.500 danh mục RAND như file Excel Week 5, chọn danh mục Sharpe cao nhất trên đường biên"],
         ["Bước 4 · Đánh giá", "rà soát giữa kỳ; HPR, EAR, Sharpe, Treynor, Jensen (Rf 4,55%, Rm−Rf 3,9% Damodaran), IR; mỗi mã so với chỉ số của nhóm (VN30 hoặc VN-Index)"]]

MAC1 = [{"x": "<b>Thông số đầu vào:</b> Rf = 4,55% (TPCP 15 năm, phiên đấu thầu thành công gần nhất, tháng 8/2026); Rm − Rf = 3,9% (Damodaran, Country Risk Premium Việt Nam, cập nhật 01/2026, theo hướng dẫn của thầy). Rổ VN30 hiệu lực từ 03/8/2026.",
         "src": [["Báo Đấu thầu 17/09/2026", "https://baodauthau.vn/huy-dong-hon-27756-ty-dong-trai-phieu-chinh-phu-qua-dau-thau-trong-thang-8-post207553.html"], ["Damodaran ctryprem", "https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html"]]}]
MR = {"_growth": "Tăng trưởng", "_inflation_rates": "Lạm phát & lãi suất", "_fx": "Tỷ giá", "_credit_re": "Tín dụng & BĐS", "_public_investment": "Đầu tư công",
      "_trade_us": "Xuất khẩu & thuế Mỹ", "_oil": "Giá dầu", "_consumption": "Tiêu dùng", "_power": "Điện", "_steel": "Thép", "_market": "Thị trường chứng khoán", "_strategy": "Khuyến nghị ngành của CTCK"}
SECS = [
 {"id": "oil", "n": "Dầu khí (lọc dầu)", "dec": "Tăng tỷ trọng", "ev": T2("Oil & Gas"), "mk": "_oil",
  "f": {"pol": "<b>Yếu tố: giá dầu tăng mạnh</b> do xung đột Iran từ cuối tháng 2/2026 và rủi ro eo Hormuz.", "news": "Biên lọc dầu (crack spread) cao kỷ lục; BSR lãi 6 tháng đầu năm gấp 12,6 lần.",
        "trend": "Ngành tăng 73% trong 12 tháng.", "earn": "EPS trung vị +46%.", "val": "P/E 14,1 nhưng chỉ bằng 0,5 lần trung bình 5 năm.",
        "risk": "Lợi nhuận ở đỉnh chu kỳ; nếu căng thẳng hạ nhiệt, giá dầu và biên lọc dầu giảm nhanh. <b>Ý kiến trái chiều (tháng 9/2026):</b> nhiều công ty chứng khoán khuyên thận trọng với các mã lọc dầu như BSR vì giá dầu biến động mạnh. Nhóm vẫn chọn vì BSR qua được kiểm tra định giá (P/E chỉ bằng 0,5 lần lịch sử), nhưng cần nêu rủi ro này khi thuyết trình."}},
 {"id": "steel", "n": "Thép", "dec": "Tăng tỷ trọng", "ev": T2("Industrial Metals"), "mk": "_steel",
  "f": {"pol": "<b>Yếu tố: đầu tư công</b>: kế hoạch trung hạn 2026–2030 là 8,22 triệu tỷ (Quốc hội thông qua 24/4/2026); thuế chống bán phá giá 27,83% với thép cán nóng Trung Quốc từ 17/4/2026.",
        "news": "Hòa Phát Dung Quất 2 nâng sản lượng thép thô 6 tháng đầu năm lên khoảng 7 triệu tấn (+36%).", "trend": "Giá cổ phiếu ngành giảm 21% trong 12 tháng, chưa phản ánh lợi nhuận.",
        "val": "P/E so với trung bình 5 năm chỉ 0,3 lần.", "risk": "HSG, NKG có ROE dưới 10% nên trượt vòng lọc; chỉ còn HPG."}},
 {"id": "retail", "n": "Bán lẻ", "dec": "Tăng tỷ trọng", "ev": T2("General Retailers"), "mk": "_consumption",
  "f": {"pol": "<b>Yếu tố: tiêu dùng nội địa tăng</b>; bỏ thuế khoán hộ kinh doanh từ 2026 có lợi cho chuỗi bán lẻ chính thức; mùa mua sắm cuối năm.",
        "news": "MWG lãi 6 tháng +91%, Bách Hóa Xanh mở 632 cửa hàng trong 6 tháng; Điện Máy Xanh niêm yết HOSE 06/8/2026.", "earn": "EPS trung vị +66%, ROE trung vị 20%.",
        "val": "P/E so với trung bình 5 năm 0,5 lần.", "risk": "PNJ có cờ đỏ (vụ kim cương P-Lab, 02/7/2026); FRT có D/E 2,2."}},
 {"id": "power", "n": "Điện", "dec": "Trung lập", "ev": T2("Electricity"), "mk": "_power",
  "f": {"pol": "<b>Yếu tố: nhu cầu điện tăng theo GDP</b>; EVN có lãi trở lại.", "news": "NT2 lãi 6 tháng +60%, đã vượt kế hoạch cả năm.",
        "val": "NT2: P/E 5,1, trung bình 5 năm 19,7.", "risk": "Không có công suất mới; lợi nhuận tăng do hết khấu hao (một lần). Chọn NT2 làm mã phòng thủ (β 0,76). POW loại vì nhiệt điện than (ESG)."}},
 {"id": "bank", "n": "Ngân hàng", "dec": "Trung lập", "ev": T2("Banks"), "mk": "_credit_re",
  "f": {"pol": "<b>Yếu tố: tín dụng và lãi suất</b>: tín dụng tăng nhưng tín dụng BĐS bị giới hạn; lãi suất huy động tăng.",
        "news": "CTG lãi trước thuế 6 tháng +36,7%.", "val": "P/E trung vị 7,8; ngành rẻ nhưng nợ xấu tăng.",
        "risk": "Chỉ chọn ngân hàng có ROE cao, nợ xấu thấp, ít dính BĐS: CTG. Loại SHB (34% dư nợ BĐS), STB (nợ xấu 7%)."}},
 {"id": "avoid", "n": "Ngành tránh", "dec": "Tránh", "ev": [], "mk": "_trade_us",
  "f": {"pol": "<b>Xuất khẩu</b> (dệt may, thủy sản, gỗ): Mỹ áp thuế Section 301 (MFN + 12,5%) từ 24/7/2026. <b>BĐS</b>: tín dụng bị giới hạn, IPS loại BĐS dân cư.",
        "news": "<b>Xây dựng</b>: lãnh đạo PC1 bị khởi tố (16/5/2026), cựu chủ tịch VCG bị bắt (3/2026). <b>Chứng khoán</b>: lợi nhuận tự doanh giảm mạnh, khối ngoại bán ròng.",
        "risk": "<b>CNTT</b>: FPT giảm mạnh vì AI làm thay đổi ngành gia công phần mềm. <b>Phân bón</b>: giá urê đã giảm 45–60% từ đỉnh tháng 5 trong khi giá khí đầu vào giảm chậm."}}]
# triggering events earlier in 2026 (still known before 01/10/2026), shown together with the Jun-Sep news
TRIG = {
 "oil": [{"date": "03/06/2026", "fact": "Sau xung đột Iran bùng phát cuối tháng 2/2026, Brent vượt 100 USD rồi còn khoảng 97 USD đầu tháng 6; cổ phiếu dầu khí phân hóa, BSR hưởng lợi từ biên lọc dầu.", "source": "Investify", "url": "https://investify.vn/blog/2026-06-03-brent-97-usd-dau-khi-phan-hoa"},
         {"date": "03/06/2026", "fact": "Ngay cả khi giá dầu hạ nhiệt, thượng nguồn (PVS, PVD) vẫn tích cực và ở hạ nguồn BSR vẫn hưởng lợi.", "source": "Elibook", "url": "https://elibook.vn/2026/06/03/neu-gia-dau-ha-nhiet-trien-vong-nhom-thuong-nguon-nhu-pvs-va-pvd-van-tich-cuc-o-ha-nguon-bsr-van-huong-loi/"}],
 "steel": [{"date": "24/04/2026", "fact": "Quốc hội thông qua kế hoạch đầu tư công trung hạn 2026–2030 với tổng vốn 8,22 triệu tỷ đồng (Nghị quyết 27/2026/QH16).", "source": "Tuổi Trẻ", "url": "https://tuoitre.vn/quoc-hoi-dong-y-phan-bo-8-22-trieu-ti-dong-von-dau-tu-cong-trung-han-20260424114621296.htm"}],
 "bank": [{"date": "12/01/2026", "fact": "NHNN không cấm cho vay bất động sản năm 2026 nhưng yêu cầu tín dụng BĐS của mỗi ngân hàng không tăng nhanh hơn tín dụng chung; mục tiêu tín dụng toàn hệ thống khoảng 15%.", "source": "CafeF", "url": "https://cafef.vn/ngan-hang-nha-nuoc-khong-siet-cho-vay-bat-dong-san-nam-2026-18826011216044825.chn"}],
 "power": [{"date": "09/05/2026", "fact": "NT2 đặt kế hoạch lãi 2026 khoảng 430 tỷ (−62%) do giá khí đầu vào tăng; ban lãnh đạo cho biết 2025 có khoản bù chênh lệch tỷ giá.", "source": "Stockbiz", "url": "https://stockbiz.vn/tin-tuc/nt2-gia-khi-tang-dat-ke-hoach-nam-2026-di-lui/39857341"},
           {"date": "21/04/2026", "fact": "NT2 lãi quý 1/2026 gấp gần 5 lần cùng kỳ, doanh thu +53%.", "source": "Stockbiz", "url": "https://stockbiz.vn/tin-tuc/nt2-mot-cong-ty-phat-dien-but-toc-loi-nhuan-gap-gan-5-lan-trong-quy-1/39599364"}],
 "retail": [{"date": "06/08/2026", "fact": "Cổ phiếu DMX (Điện Máy Xanh, công ty con của MWG) chính thức niêm yết HOSE, vốn hóa hơn 101.000 tỷ đồng.", "source": "TTTC-TT", "url": "https://thitruongtaichinhtiente.vn/co-phieu-dmx-chinh-thuc-niem-yet-hose-von-hoa-dat-hon-101-000-ty-dong-84734.html"}],
 "avoid": [{"date": "26/07/2026", "fact": "Mỹ áp mức thuế mới 12,5% với hàng Việt Nam (Section 301); nhiều doanh nghiệp nói tác động chưa lớn nhưng dệt may, thủy sản, gỗ chịu áp lực.", "source": "Tuổi Trẻ", "url": "https://tuoitre.vn/my-ap-muc-thue-moi-125-nhieu-doanh-nghiep-noi-tac-dong-khong-lon-100260726182437649.htm"},
           {"date": "16/05/2026", "fact": "Khởi tố, bắt tạm giam chủ tịch, tổng giám đốc Tập đoàn PC1 cùng nhiều cá nhân.", "source": "Tuổi Trẻ", "url": "https://tuoitre.vn/khoi-to-bat-tam-giam-chu-tich-tong-giam-doc-tap-doan-pc1-cung-nhieu-ca-nhan-khac-20260516220522039.htm"},
           {"date": "17/03/2026", "fact": "Khởi tố chủ tịch Tập đoàn Hóa chất Đức Giang (DGC) Đào Hữu Huyền và 13 người khác.", "source": "Tuổi Trẻ", "url": "https://tuoitre.vn/khoi-to-chu-tich-tap-doan-hoa-chat-duc-giang-dao-huu-huyen-va-13-nguoi-khac-20260317142243201.htm"},
           {"date": "07/03/2026", "fact": "Vinaconex (VCG) thông báo cựu chủ tịch HĐQT và phó tổng giám đốc bị bắt.", "source": "Tuổi Trẻ", "url": "https://tuoitre.vn/vinaconex-thong-bao-cuu-chu-tich-hdqt-va-pho-tong-giam-doc-bi-bat-2026030718450656.htm"}]}
for s in SECS:
    s["src"] = []; s["recent"] = pre(MJS.get(s.pop("mk"), []) + TRIG.get(s["id"], []))

PICKS = [
 ("BSR", "Dầu khí", "val", "BSR có biên lọc dầu ở đỉnh, nhưng P/E 7,9 chỉ bằng nửa trung bình 5 năm (15,8).",
  "qual", "ROE 30%, gần như không vay (D/E 0,17).", "growth", "Dự án nâng cấp, mở rộng nhà máy Dung Quất (EPC ký 09/7/2026, khoảng 36.400 tỷ, nâng công suất từ 148.000 lên 171.000 thùng/ngày) chạy từ 2028.",
  "risk", "<b>Thận trọng:</b> lợi nhuận 2026 là đỉnh chu kỳ nên g bền vững thực tế thấp hơn mức tính từ ROE 30%."),
 ("HPG", "Thép", "val", "P/E 7,3 so với trung bình 5 năm 26,3.", "qual", "ROE 17%; dẫn đầu thị phần thép.",
  "growth", "Dung Quất 2 đã chạy; nhà máy thép ray 700.000 tấn/năm xây hơn 50%, cấp hàng từ quý 2/2027. VDSC dự báo lợi nhuận 2026 +68%.",
  "risk", "Nợ vay kỷ lục khoảng 98.500 tỷ (73% ngắn hạn); thuế chống bán phá giá của Mexico."),
 ("MWG", "Bán lẻ", "val", "P/E 10,8 so với trung bình 5 năm 46,2.", "qual", "ROE 29%.",
  "growth", "Bách Hóa Xanh 3.400 cửa hàng (05/8), mục tiêu mở thêm hơn 1.000 cửa hàng trong 2026; Điện Máy Xanh niêm yết với vốn hóa khoảng 101.000 tỷ.",
  "risk", "ACBS hạ giá mục tiêu do chi phí vốn tăng; β 1,2, cao nhất trong 5 mã."),
 ("NT2", "Điện", "val", "P/E 5,1 so với trung bình 5 năm 19,7; cổ tức đều.", "qual", "ROE 26%; hợp đồng bán điện với EVN và mua khí đến 2036.",
  "growth", "Lợi nhuận tăng do khấu hao 6 tháng giảm từ 343,5 tỷ xuống 76,5 tỷ: tăng một lần, không có công suất mới.",
  "risk", "<b>Thận trọng:</b> g thấp; mã được chọn chủ yếu vì định giá rất thấp và β thấp (phòng thủ)."),
 ("CTG", "Ngân hàng", "val", "P/E 5,8 so với trung bình 5 năm 8,7.", "qual", "ROE 22%, nợ xấu 1,2%.",
  "growth", "Tín dụng tăng khoảng 11–12%/năm trong hạn mức NHNN; lợi nhuận giữ lại bổ sung vốn. ACBS giá mục tiêu 50.000.",
  "risk", "Nợ xấu tăng 14,4% lên 25.079 tỷ; nhóm 3–4 tăng mạnh."),
]
stocks2 = []
for t, sct, *kv in PICKS:
    r = dict(zip(kv[0::2], kv[1::2])); r["val"] = r["val"] + " " + kg_text(t)
    stocks2.append({"t": t, "sec": sct + (" · VN30" if t in S["config"]["vn30"] else " · không thuộc VN30"), "dec": "Chọn", "m": M(t), "r": r, "src": [], "recent": pj(t)})
OUT2 = [
 {"t": "PVP, PVT, PLX (dầu khí)", "why": "Đạt chỉ số nhưng chênh lệch tăng trưởng thấp hơn BSR (PVP 8,9; PVT 4,0; PLX 3,0 điểm %); PVP, PVT phụ thuộc cước tàu quanh Hormuz."},
 {"t": "DGW (bán lẻ)", "why": "Đạt chỉ số nhưng tăng trưởng đến từ chu kỳ giá linh kiện, không có năng lực mới; mới đầu tư 200 tỷ vào cổ phiếu KBC."},
 {"t": "MBB, VCB (ngân hàng)", "why": "MBB: nợ nhóm 5 tăng khoảng 60%. VCB: P/E 11,6, đắt nhất ngành (điểm định giá 1,15)."},
 {"t": "PNJ", "why": "Cờ đỏ: vụ buôn lậu kim cương tại P-Lab (02/7/2026)."},
 {"t": "VCG, PC1", "why": "Cờ đỏ pháp lý: lãnh đạo bị bắt hoặc khởi tố."},
 {"t": "POW", "why": "Nhiệt điện than chiếm khoảng 30% sản lượng (ESG); phần lớn lợi nhuận 2026 là khoản một lần."},
 {"t": "DCM, DPM", "why": "Lợi nhuận quý 2 tăng nhờ giá urê đỉnh tháng 5; đến tháng 8 giá urê đã giảm 45–60%."}]
D2 = {"id": "o2", "short": "Bước 3 · 01/10/2026", "t": "Bước 3 · Chọn cổ phiếu và danh mục ngày 01/10/2026",
      "info": "Giá 3 năm 10/2023–9/2026 · BCTC quý 2/2026 · tin đến 30/9/2026",
      "stockTitle": "5 mã được chọn (mỗi ngành 1 mã có chênh lệch tăng trưởng lớn nhất)",
      "stockNote": (f"3.500 danh mục ngẫu nhiên (RAND như file Excel Week 5). Danh mục Sharpe cao nhất (dòng {S['best_sim']['row']}): lợi nhuận kỳ vọng {vn(S['best_sim']['Return']*100)}%, "
                    f"σ {vn(S['best_sim']['Sigma']*100)}%, Sharpe {vn(S['best_sim']['Sharpe'], '.2f')}. <b>Tỷ trọng:</b> " + ", ".join(f"{t} {vn(W[t]*100)}%" for t in W) +
                    f". β danh mục (trước 01/10) = {vn(S['beta_p'], '.2f')}; lợi nhuận kỳ vọng theo CAPM = 4,55% + {vn(S['beta_p'], '.2f')} × 3,9% = {vn(S['exp_capm']*100, '.2f')}%. "
                    "BSR chiếm tỷ trọng lớn vì lợi nhuận lịch sử 3 năm cao nhất (47,8%/năm); nhóm không đặt giới hạn tỷ trọng, theo đúng file Excel."),
      "stocks": stocks2, "out": OUT2, "newsTitle": "Tin 2026 trước ngày đầu tư (dự án, kết quả, cờ đỏ)"}
D1 = {"id": "o1", "short": "Bước 2 · 30/09/2026", "t": "Bước 2 · Yếu tố vĩ mô → ngành (thông tin đến 30/9/2026)",
      "info": "Top 200 mã HOSE theo vốn hóa ngày 30/9/2026 · 22 ngành ICB", "macro": MAC1, "sectors": SECS,
      "macroRecent": [{"t": "Tin 06–09/2026 · " + v, "items": pre(MJS.get(k, []))} for k, v in MR.items() if pre(MJS.get(k, []))],
      "newsTitle": "Tin 2026 trước ngày đầu tư (sự kiện khởi phát + tin 06–09)"}
# step 4
after = lambda t: post(PROJ.get(t, {}).get("after", []) + REC.get(t, []))
st3 = []
for t in W:
    s = ST[t]
    st3.append({"t": t, "sec": f"so với {s['Benchmark']}", "dec": "Giữ", "m": {"w": round(W[t] * 100, 1)},
                "r": {"val": f"Mua {s['Shares']:,} cổ phiếu giá {s['Buy price']:,.0f} đ; giá 30/11: {s['End price']:,.0f} đ.".replace(",", "."),
                      "growth": f"Lợi nhuận 2 tháng {vn(s['HPR (%)'])}% so với {s['Benchmark']} {vn(s['Benchmark HPR (%)'])}%; đóng góp {vn(s['Contribution (pp)'], '.2f')} điểm % vào danh mục."},
                "src": [], "recent": after(t)})
D3 = {"id": "o3", "short": "Bước 4 · 30/11/2026", "t": "Bước 4 · Rà soát giữa kỳ và đánh giá ngày 30/11/2026",
      "info": f"{S['trading_days']} phiên, {S['days']} ngày · benchmark danh mục: VN-Index · từng mã so với chỉ số nhóm",
      "macroTitle": "Kết quả và rà soát",
      "macro": [
       {"x": f"<b>Kết quả:</b> 200 triệu ngày 01/10 còn {vn(S['end_value']/1e6)} triệu ngày 30/11 (HPR {vn(P['HPR (%)'])}%; quy năm EAR {vn(P['EAR (%)'])}%). VN-Index {vn(BM['VN-Index']['HPR (%)'])}%, VN30-Index {vn(BM['VN30-Index']['HPR (%)'])}%."},
       {"x": f"<b>Chỉ số rủi ro–lợi nhuận:</b> Sharpe {vn(P['Sharpe'], '.2f')} (VN-Index {vn(BM['VN-Index']['Sharpe'], '.2f')}); Treynor {vn(P['Treynor (%)'])}%; Jensen's alpha = EAR − [4,55% + {vn(S['beta_p'], '.2f')} × 3,9%] = {vn(P['Jensen alpha, lecturer (%)'])}%; Information ratio {vn(P['Information ratio'], '.2f')}."},
       {"x": "<b>Nguyên nhân chính:</b> BSR (59% danh mục) giảm 24% khi giá dầu hạ từ mức bình quân 124 USD tháng 10 về khoảng 95 USD cuối tháng 11; NT2 tăng 11,7% (mã phòng thủ) nhưng tỷ trọng chỉ 3%. Thầy nhấn mạnh lỗ trong 2 tháng là bình thường; điểm chấm là lập luận."},
       {"x": "<b>Rà soát giữa kỳ (đầu tháng 11, sau BCTC quý 3):</b> khách chưa đổi mục tiêu; lợi nhuận quý 3 của HPG, MWG, BSR, NT2 vượt kỳ vọng; không có cờ đỏ mới. Nhóm đề xuất <b>giữ nguyên danh mục</b>, theo hướng dẫn của thầy rằng nếu không có thay đổi đáng kể thì có thể giữ đến cuối kỳ. Nhóm có thể góp ý nếu muốn điều chỉnh, ví dụ giảm BSR khi giá dầu bắt đầu hạ."}],
      "macroRecent": [{"t": "Tin 10–11/2026 · " + v, "items": post(REC.get(k, []))} for k, v in {"_oil_geopolitics": "Giá dầu", "_trade_us": "Thuế Mỹ", "_market": "Thị trường", "_inflation_rates": "Lãi suất"}.items() if post(REC.get(k, []))],
      "stockTitle": "Kết quả từng mã (so với chỉ số của nhóm mã)", "stocks": st3, "newsTitle": "Tin 10–11/2026"}
PICK = {"intro": INTRO, "steps": STEPS, "dates": [D1, D2, D3]}
json.dump(PICK, open(os.path.join(R, "pick_data_oct.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", len(SECS), "sectors", len(stocks2), "picks; macro items Jun-Sep:", sum(len(pre(v)) for v in MJS.values()))
