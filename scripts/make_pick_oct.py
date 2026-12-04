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
W = S["best_sim"]["weights"]; TOPW = max(W, key=W.get); P = S["perf"]["Portfolio"]; BM = S["benchmarks"]; ST = S["stocks"]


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


INTRO = ("Tab này đi theo đúng 4 bước thầy hướng dẫn: <b>khách có kế hoạch đầu tư 2 năm</b>; danh mục được lập ngày <b>01/10/2026</b> và <b>kết quả 2 tháng (01/10–30/11/2026) được dùng để đánh giá hiệu quả</b>, rồi quyết định giữ hay điều chỉnh cho 22 tháng còn lại. Vì thời hạn 2 năm, tăng trưởng g phải dựa trên dự án và năng lực chạy trong 2027–2028, không dựa vào lợi nhuận đỉnh chu kỳ. "
         "chỉ phân tích thị trường Việt Nam, chọn ngành từ yếu tố vĩ mô, chọn cổ phiếu <b>bị định giá thấp</b> bằng chỉ số và P/E theo công thức k − g, "
         "tỷ trọng lấy từ danh mục có Sharpe cao nhất trong 3.500 danh mục ngẫu nhiên, mỗi mã tối đa 40%. <b>Phiên bản 2</b>: sau hậu kiểm, nhóm bổ sung tiêu chí đỉnh chu kỳ (chỉ dùng thông tin trước 01/10), loại ngành dầu khí và thay BSR bằng VNM; phiên bản 1 vẫn được giữ ở phần hậu kiểm để so sánh. Tại ngày 01/10 chỉ dùng tin đăng đến 30/9/2026; "
         "<b>Phiên bản 3</b>: khách yêu cầu chỉ chọn mã thuộc VN30 để dùng một benchmark là VN30-Index; NT2 (không thuộc VN30) được thay bằng MSN sau khi đối chiếu 7 mã VN30 đạt bộ lọc. "
         "tin tháng 10–11 chỉ dùng cho bước rà soát và đánh giá. Mỗi thẻ có ô <b>Nhóm góp ý</b>.")
STEPS = [["Bước 1 · Khách hàng", "nhóm tự phỏng vấn, tóm tắt 1–2 đoạn: mục tiêu lợi nhuận, rủi ro, ràng buộc"],
         ["Bước 2 · Ngành", "3–5 yếu tố vĩ mô và thị trường tài chính đến 30/9/2026 → ngành hưởng lợi trực tiếp; quét top 200 mã HOSE theo ngành ICB"],
         ["Bước 3a · Cổ phiếu", "trong mỗi ngành: chỉ số kế toán + P/E; P/E = chi trả × (1+g)/(k−g); g phải có dự án thật; loại mã có cờ đỏ; tối đa 5 mã"],
         ["Bước 3b · Danh mục", "giá 3 năm đến 30/9/2026, 3.500 danh mục RAND như file Excel Week 5, chọn danh mục Sharpe cao nhất trên đường biên"],
         ["Bước 4 · Đánh giá", "rà soát giữa kỳ; HPR, EAR, Sharpe, Treynor, Jensen (Rf 4,55%, Rm−Rf 3,9% Damodaran), IR; khách yêu cầu chỉ mã VN30, nên danh mục và từng mã đều so với VN30-Index"]]

MAC1 = [{"x": "<b>Thông số đầu vào:</b> Rf = 4,55% (TPCP 15 năm, phiên đấu thầu thành công gần nhất, tháng 8/2026); Rm − Rf = 3,9% (Damodaran, Country Risk Premium Việt Nam, cập nhật 01/2026, theo hướng dẫn của thầy). Rổ VN30 hiệu lực từ 03/8/2026.",
         "src": [["Báo Đấu thầu 17/09/2026", "https://baodauthau.vn/huy-dong-hon-27756-ty-dong-trai-phieu-chinh-phu-qua-dau-thau-trong-thang-8-post207553.html"], ["Damodaran ctryprem", "https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html"]]}]
MR = {"_growth": "Tăng trưởng", "_inflation_rates": "Lạm phát & lãi suất", "_fx": "Tỷ giá", "_credit_re": "Tín dụng & BĐS", "_public_investment": "Đầu tư công",
      "_trade_us": "Xuất khẩu & thuế Mỹ", "_oil": "Giá dầu", "_consumption": "Tiêu dùng", "_power": "Điện", "_steel": "Thép", "_market": "Thị trường chứng khoán", "_strategy": "Khuyến nghị ngành của CTCK"}
SECS = [
 {"id": "oil", "n": "Dầu khí (lọc dầu, vận tải dầu)", "dec": "Tránh", "ev": T2("Oil & Gas"), "mk": "_oil",
  "f": {"pol": "<b>Yếu tố: giá dầu tăng mạnh</b> do xung đột Iran từ cuối tháng 2/2026 và rủi ro eo Hormuz. Đây là cú sốc giá hàng hóa, không phải tăng trưởng bền vững.",
        "news": "BSR lãi 6 tháng đầu năm gấp 12,6 lần nhờ biên lọc dầu kỷ lục; nhưng Vietcap (07/8) đặt giá mục tiêu BSR 29.250 và dự báo lợi nhuận 2027 giảm 40%, VNDirect (18/8) khuyến nghị Trung lập, BSC (07/9) cảnh báo biên dầu diesel giảm.",
        "trend": "Ngành tăng 73% trong 12 tháng (BSR +96%): đã tăng nóng.", "earn": "EPS trung vị +46%, nhưng lợi nhuận BSR gấp 2,4 lần bình quân 3 năm.",
        "val": "P/E trông rẻ (0,5 lần lịch sử) chỉ vì lợi nhuận đang ở đỉnh; tính trên lợi nhuận bình quân 3 năm, P/E của BSR là 19,1, đắt hơn trung bình 5 năm (15,8).",
        "risk": "<b>Tiêu chí đỉnh chu kỳ hàng hóa</b> (bổ sung sau hậu kiểm, chỉ dùng thông tin có trước 01/10): lợi nhuận phụ thuộc giá hàng hóa đang ở đỉnh nhiều năm + dự báo của CTCK cho thấy lợi nhuận năm sau giảm + cổ phiếu đã tăng nóng → tránh cả ngành. Giá dầu cũng từng giảm mạnh ở các đợt ngừng bắn tháng 4, 6, 7/2026."}},
 {"id": "food", "n": "Thực phẩm, tiêu dùng thiết yếu", "dec": "Tăng tỷ trọng", "ev": T2("Food Producers"), "mk": "_inflation_rates",
  "f": {"pol": "<b>Yếu tố: lạm phát chạm trần, lãi suất và tỷ giá tăng, thị trường biến động</b> (khối ngoại bán ròng, dư nợ ký quỹ kỷ lục) → ưu tiên nhóm phòng thủ có dòng tiền và cổ tức ổn định.",
        "news": "Tiêu dùng tăng (bán lẻ 8 tháng +13,3%).", "earn": "EPS trung vị ngành +28%.", "val": "P/E trung vị 9,1, bằng 0,5 lần trung bình 5 năm.",
        "risk": "Ngành thay thế dầu khí, được chọn theo quy tắc: ngành có điểm cao nhất còn lại có mã đạt cả kiểm tra P/E trên lợi nhuận bình quân 3 năm → VNM. HAG có cờ đỏ (kiểm toán nghi ngờ khả năng hoạt động liên tục); DBC lãi theo chu kỳ giá heo. <b>Phiên bản 3</b> thêm MSN (thực phẩm, bán lẻ WinMart, Techcombank) thay NT2; SAB bị loại vì thuế tiêu thụ đặc biệt với bia tăng từ 2027 và kiểm soát nồng độ cồn làm sản lượng giảm."}},
 {"id": "steel", "n": "Thép", "dec": "Tăng tỷ trọng", "ev": T2("Industrial Metals"), "mk": "_steel",
  "f": {"pol": "<b>Yếu tố: đầu tư công</b>: kế hoạch trung hạn 2026–2030 là 8,22 triệu tỷ (Quốc hội thông qua 24/4/2026); thuế chống bán phá giá 27,83% với thép cán nóng Trung Quốc từ 17/4/2026.",
        "news": "Hòa Phát Dung Quất 2 nâng sản lượng thép thô 6 tháng đầu năm lên khoảng 7 triệu tấn (+36%).", "trend": "Giá cổ phiếu ngành giảm 21% trong 12 tháng, chưa phản ánh lợi nhuận.",
        "val": "P/E so với trung bình 5 năm chỉ 0,3 lần.", "risk": "HSG, NKG có ROE dưới 10% nên trượt vòng lọc; chỉ còn HPG."}},
 {"id": "retail", "n": "Bán lẻ", "dec": "Tăng tỷ trọng", "ev": T2("General Retailers"), "mk": "_consumption",
  "f": {"pol": "<b>Yếu tố: tiêu dùng nội địa tăng</b>; bỏ thuế khoán hộ kinh doanh từ 2026 có lợi cho chuỗi bán lẻ chính thức; mùa mua sắm cuối năm.",
        "news": "MWG lãi 6 tháng +91%, Bách Hóa Xanh mở 632 cửa hàng trong 6 tháng; Điện Máy Xanh niêm yết HOSE 06/8/2026.", "earn": "EPS trung vị +66%, ROE trung vị 20%.",
        "val": "P/E so với trung bình 5 năm 0,5 lần.", "risk": "PNJ có cờ đỏ (vụ kim cương P-Lab, 02/7/2026); FRT có D/E 2,2."}},
 {"id": "power", "n": "Điện", "dec": "Theo dõi", "ev": T2("Electricity"), "mk": "_power",
  "f": {"pol": "<b>Yếu tố: nhu cầu điện tăng theo GDP</b>; EVN có lãi trở lại.", "news": "NT2 lãi 6 tháng +60%, đã vượt kế hoạch cả năm.",
        "val": "NT2: P/E 5,1, trung bình 5 năm 19,7.", "risk": "Không có công suất mới; lợi nhuận tăng do hết khấu hao (một lần). Phiên bản 2 chọn NT2 làm mã phòng thủ (β 0,76). <b>Phiên bản 3:</b> khách yêu cầu chỉ mã VN30; NT2 và POW không thuộc VN30 (GAS thuộc VN30 nhưng là dầu khí), nên ngành điện không còn mã để chọn. POW còn bị loại vì nhiệt điện than (ESG)."}},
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
 ("VNM", "Thực phẩm", "val", "P/E 11,3 so với trung bình 5 năm 15,6; tính trên lợi nhuận bình quân 3 năm vẫn chỉ 12,8.",
  "qual", "ROE 30%, gần như không vay (D/E 0,24); tỷ lệ chi trả cổ tức khoảng 54%.", "growth", "Kế hoạch 2026: lợi nhuận hơn 9.800 tỷ, cổ tức tiền mặt tối thiểu 50% lợi nhuận; EPS 12 tháng đến quý 2/2026 tăng 28% (VNDirect).",
  "risk", "Giá sữa bột nguyên liệu; cạnh tranh. Vai trò: phòng thủ (β 0,61, thấp nhất trong 5 mã)."),
 ("HPG", "Thép", "val", "P/E 7,3 so với trung bình 5 năm 26,3.", "qual", "ROE 17%; dẫn đầu thị phần thép.",
  "growth", "Dung Quất 2 đã chạy; nhà máy thép ray 700.000 tấn/năm xây hơn 50%, cấp hàng từ quý 2/2027. VDSC dự báo lợi nhuận 2026 +68%.",
  "risk", "Nợ vay kỷ lục khoảng 98.500 tỷ (73% ngắn hạn); thuế chống bán phá giá của Mexico."),
 ("MWG", "Bán lẻ", "val", "P/E 10,8 so với trung bình 5 năm 46,2.", "qual", "ROE 29%.",
  "growth", "Bách Hóa Xanh 3.400 cửa hàng (05/8), mục tiêu mở thêm hơn 1.000 cửa hàng trong 2026; Điện Máy Xanh niêm yết với vốn hóa khoảng 101.000 tỷ.",
  "risk", "ACBS hạ giá mục tiêu do chi phí vốn tăng; β 1,2, cao nhất trong 5 mã."),
 ("MSN", "Thực phẩm, bán lẻ (thay NT2)", "val", "P/E 15,0 so với trung bình 5 năm 72,2; tính trên lợi nhuận bình quân 3 năm là 28,2, vẫn thấp hơn trung bình 5 năm.",
  "qual", "ROE 15%; D/E 1,4 (sát ngưỡng 1,5); nợ ròng/EBITDA 2,4 lần; không chia cổ tức tiền mặt. 8 giá mục tiêu CTCK tháng 6–9 từ 75.000 đến 102.000 đồng so với giá khoảng 69.000.",
  "growth", "Khoảng 60% lợi nhuận từ tiêu dùng, bán lẻ và Techcombank: WinCommerce doanh thu quý 2 +27%, có lãi, mở 1.000–1.500 cửa hàng năm 2026, dự kiến IPO 2028–2029; Masan Consumer lãi 6 tháng +11%, biên ròng khoảng 21%.",
  "risk", "<b>Thận trọng:</b> khoảng 38% lãi 6 tháng đến từ vonfram (MSR). Giá vonfram tăng do Trung Quốc kiểm soát xuất khẩu, nhu cầu quốc phòng và tích trữ của Mỹ; giá nội địa Trung Quốc đã giảm khoảng 60% từ đỉnh tháng 3, giá ngoài Trung Quốc đi ngang từ tháng 6 nhưng được chính sách giữ ở vùng cao đến 2027. Mô hình Markowitz chỉ cho MSN khoảng 3% vì lợi nhuận lịch sử 3 năm thấp (0,6%/năm)."),
 ("CTG", "Ngân hàng", "val", "P/E 5,8 so với trung bình 5 năm 8,7.", "qual", "ROE 22%, nợ xấu 1,2%.",
  "growth", "Tín dụng tăng khoảng 11–12%/năm trong hạn mức NHNN; lợi nhuận giữ lại bổ sung vốn. ACBS giá mục tiêu 50.000.",
  "risk", "Nợ xấu tăng 14,4% lên 25.079 tỷ; nhóm 3–4 tăng mạnh."),
]
stocks2 = []
for t, sct, *kv in PICKS:
    r = dict(zip(kv[0::2], kv[1::2])); r["val"] = r["val"] + " " + kg_text(t)
    stocks2.append({"t": t, "sec": sct + (" · VN30" if t in S["config"]["vn30"] else " · không thuộc VN30"), "dec": "Chọn", "m": M(t), "r": r, "src": [], "recent": pj(t)})
OUT2 = [
 {"t": "BSR (phiên bản 1 có chọn)", "why": "Phiên bản 1 chọn BSR với 59,5% danh mục. Sau khi bổ sung tiêu chí đỉnh chu kỳ (chỉ dùng thông tin trước 01/10), BSR bị loại: lợi nhuận gấp 2,4 lần bình quân 3 năm, P/E trên lợi nhuận bình quân 19,1 cao hơn trung bình 5 năm, giá mục tiêu Vietcap 29.250 thấp hơn giá mua 31.350."},
 {"t": "PVP, PVT, PLX (dầu khí)", "why": "Cả ngành bị loại theo tiêu chí đỉnh chu kỳ hàng hóa; PVP còn trượt kiểm tra P/E trên lợi nhuận bình quân 3 năm."},
 {"t": "DHC, BVH", "why": "Trượt kiểm tra P/E trên lợi nhuận bình quân 3 năm (P/E chuẩn hóa cao hơn trung bình 5 năm)."},
 {"t": "DGW (bán lẻ)", "why": "Đạt chỉ số nhưng tăng trưởng đến từ chu kỳ giá linh kiện, không có năng lực mới; mới đầu tư 200 tỷ vào cổ phiếu KBC."},
 {"t": "MBB, VCB (ngân hàng)", "why": "MBB: nợ nhóm 5 tăng khoảng 60%. VCB: P/E 11,6, đắt nhất ngành (điểm định giá 1,15)."},
 {"t": "PNJ", "why": "Cờ đỏ: vụ buôn lậu kim cương tại P-Lab (02/7/2026)."},
 {"t": "VCG, PC1", "why": "Cờ đỏ pháp lý: lãnh đạo bị bắt hoặc khởi tố."},
 {"t": "POW", "why": "Nhiệt điện than chiếm khoảng 30% sản lượng (ESG); phần lớn lợi nhuận 2026 là khoản một lần."},
 {"t": "DCM, DPM", "why": "Lợi nhuận quý 2 tăng nhờ giá urê đỉnh tháng 5; đến tháng 8 giá urê đã giảm 45–60%."},
 {"t": "NT2 (phiên bản 2 có chọn)", "why": "Không thuộc VN30; khách yêu cầu mọi mã thuộc VN30 để chỉ dùng một benchmark."},
 {"t": "SAB (ứng viên VN30)", "why": "Không có công suất mới; thuế tiêu thụ đặc biệt với bia tăng từ 01/01/2027 (65% lên 90% năm 2031); xử phạt nồng độ cồn làm sản lượng quý 2 giảm, lợi nhuận quý 2 −3%."},
 {"t": "BID, VIB, SHB (ứng viên VN30)", "why": "BID: nợ nhóm 3 tăng 168%, bao phủ nợ xấu còn 76%, pha loãng lớn. VIB: nợ xấu vay mua nhà tăng, bao phủ 44%, CTCK hạ giá mục tiêu. SHB: thu nhập lãi thuần −17%, phát hành 750 triệu cổ phiếu. Thêm ngân hàng cũng làm danh mục dồn vào ngân hàng cùng CTG."},
 {"t": "GVR (ứng viên VN30)", "why": "36–43% lợi nhuận trước thuế từ đền bù đất và thanh lý vườn cây; Nhà nước nắm 96,77% và sẽ thoái vốn; giá tăng trần theo tin thoái vốn 07/08."},
 {"t": "FPT (ứng viên VN30)", "why": "Lợi nhuận lõi vẫn tăng nhưng ngành CNTT đã bị tránh (lo ngại AI thay thế gia công phần mềm); khối ngoại bán ròng mạnh, giá ở đáy 2,5 năm."}]
D2 = {"id": "o2", "short": "Bước 3 · 01/10/2026", "t": "Bước 3 · Chọn cổ phiếu và danh mục ngày 01/10/2026",
      "info": "Giá 3 năm 10/2023–9/2026 · BCTC quý 2/2026 · tin đến 30/9/2026",
      "stockTitle": "5 mã được chọn, đều thuộc VN30 (phiên bản 3)",
      "stockNote": (f"3.500 danh mục ngẫu nhiên (RAND như file Excel Week 5). Danh mục Sharpe cao nhất (dòng {S['best_sim']['row']}): lợi nhuận kỳ vọng {vn(S['best_sim']['Return']*100)}%, "
                    f"σ {vn(S['best_sim']['Sigma']*100)}%, Sharpe {vn(S['best_sim']['Sharpe'], '.2f')}. <b>Tỷ trọng:</b> " + ", ".join(f"{t} {vn(W[t]*100)}%" for t in W) +
                    f". β danh mục (trước 01/10) = {vn(S['beta_p'], '.2f')}; lợi nhuận kỳ vọng theo CAPM = 4,55% + {vn(S['beta_p'], '.2f')} × 3,9% = {vn(S['exp_capm']*100, '.2f')}%. "
                    f"Nhóm chốt <b>mỗi mã tối đa 40%</b>: danh mục được chọn là danh mục Sharpe cao nhất trong số các danh mục ngẫu nhiên thỏa giới hạn này (nếu không giới hạn, mô hình dồn gần 80% vào CTG). {TOPW} chiếm tỷ trọng lớn nhất vì lợi nhuận lịch sử 3 năm cao ({vn(S['mu'][TOPW]*100)}%/năm). Chạy lại với 50 seed khác: MSN trung bình 3,0% (0–10,5%), CTG khoảng 38%, MWG khoảng 37%, HPG khoảng 17%, VNM khoảng 5%."),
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
D3 = {"id": "o3", "short": "Bước 4 · 30/11/2026", "t": "Bước 4 · Rà soát và đánh giá sau 2 tháng (30/11/2026)",
      "info": f"{S['trading_days']} phiên, {S['days']} ngày · benchmark danh mục và từng mã: VN30-Index (khách yêu cầu chỉ mã VN30)",
      "macroTitle": "Kết quả và rà soát",
      "macro": [
       {"x": f"<b>Kết quả:</b> 200 triệu ngày 01/10 còn {vn(S['end_value']/1e6)} triệu ngày 30/11 (HPR {vn(P['HPR (%)'])}%; quy năm EAR {vn(P['EAR (%)'])}%). VN-Index {vn(BM['VN-Index']['HPR (%)'])}%, VN30-Index {vn(BM['VN30-Index']['HPR (%)'])}%."},
       {"x": f"<b>Chỉ số rủi ro–lợi nhuận:</b> Sharpe {vn(P['Sharpe'], '.2f')} (VN30-Index {vn(BM['VN30-Index']['Sharpe'], '.2f')}); Treynor {vn(P['Treynor (%)'])}%; Jensen's alpha = EAR − [4,55% + {vn(S['beta_p'], '.2f')} × 3,9%] = {vn(P['Jensen alpha, lecturer (%)'])}%; Information ratio {vn(P['Information ratio'], '.2f')}."},
       {"x": "<b>Từng mã:</b> " + "; ".join(f"{t} {vn(ST[t]['HPR (%)'])}% (chỉ số nhóm {vn(ST[t]['Benchmark HPR (%)'])}%)" for t in W) + ". Thầy nhấn mạnh lỗ hay lãi trong 2 tháng chỉ để phân tích; điểm chấm là lập luận."},
       {"x": "<b>Rà soát giữa kỳ (đầu tháng 11, sau BCTC quý 3):</b> khách chưa đổi mục tiêu; lợi nhuận quý 3 của CTG, HPG, MWG, MSN vượt kỳ vọng; không có cờ đỏ mới. Nhóm đề xuất <b>giữ nguyên danh mục</b> trong kỳ đánh giá, theo hướng dẫn của thầy rằng nếu không có thay đổi đáng kể thì có thể giữ đến cuối kỳ."},
       {"x": f"<b>Khuyến nghị cho 22 tháng còn lại (đến 10/2028):</b> sau 2 tháng, danh mục {('vượt' if P['HPR (%)'] > BM['VN30-Index']['HPR (%)'] else 'thua')} VN30-Index {vn(abs(P['HPR (%)'] - BM['VN30-Index']['HPR (%)']))} điểm %, các mã chưa có cờ đỏ mới, nên tiếp tục nắm giữ. "
             f"Giới hạn 40% mỗi mã giúp giảm rủi ro tập trung, nhưng 2 mã lớn nhất vẫn chiếm {vn(sum(sorted(W.values())[-2:])*100)}% danh mục, nên cần theo dõi sát. Rà soát IPS mỗi quý hoặc 6 tháng theo BCTC, và theo dõi các mốc đã biết: quyết định cuối về thuế Section 301 của Mỹ (tháng 2 đến 11/3/2027), lãi suất và nợ xấu ngân hàng, tiến độ dự án của HPG (thép ray từ quý 2/2027), MWG (Bách Hóa Xanh), MSN (WinCommerce, giá vonfram)."}],
      "macroRecent": [{"t": "Tin 10–11/2026 · " + v, "items": post(REC.get(k, []))} for k, v in {"_oil_geopolitics": "Giá dầu", "_trade_us": "Thuế Mỹ", "_market": "Thị trường", "_inflation_rates": "Lãi suất"}.items() if post(REC.get(k, []))],
      "stockTitle": "Kết quả từng mã (so với chỉ số của nhóm mã)", "stocks": st3, "newsTitle": "Tin 10–11/2026"}

# ---- Step 4b: post-mortem and lessons
PMN = load("postmortem_news.json")
V1 = json.load(open(os.path.join(A, "oct_summary_v1_BSR.json"))); V2 = json.load(open(os.path.join(A, "oct_summary_v2_NT2.json")))
pm2 = pd.read_csv(os.path.join(A, "postmortem_stocks.csv"), index_col=0); pm1 = pd.read_csv(os.path.join(A, "postmortem_stocks_v1_BSR.csv"), index_col=0)
PMS = json.load(open(os.path.join(A, "postmortem_summary.json")))
def pmcard(t, pm, ver):
    r = pm.loc[t]; lc = [c for c in pm.columns if c.startswith("Latest")][0]
    nw = PMN.get(t, {})
    return {"t": t, "sec": ver + " · so với " + r["Index"], "dec": "Bán" if r["Stock-specific part (%)"] < 0 else "Giữ",
            "m": {"w": round(r["Weight (%)"], 1), "beta": round(r["Beta (pre-01/10)"], 2)},
            "r": {"val": f"Giá mua 01/10: {r['Buy 01/10 (VND)']:,.0f} đ; giá {lc[7:12]}: {r[lc]:,.0f} đ ({vn(r['Return to latest (%)'])}%).".replace(",", "."),
                  "growth": f"Phần do thị trường (β × chỉ số nhóm {vn(r['Index return (%)'])}%): {vn(r['Market part (%)'])}%; <b>phần riêng của mã: {vn(r['Stock-specific part (%)'])}%</b> (dương = đúng như phân tích, âm = có thông tin đã bỏ sót).",
                  "news": nw.get("why_down", ""), "risk": ("<b>Có thể thấy trước 01/10:</b> " + nw["foreseeable_before_0110"]) if nw.get("foreseeable_before_0110") else ""},
            "src": [], "recent": sorted(nw.get("timeline", []), key=lambda x: dkey(x.get("date", "")), reverse=True)}
st4 = [pmcard("BSR", pm1, "Phiên bản 1")] + [pmcard(t, pm2, "Phiên bản 3") for t in pm2.index]
v1p = V1["perf"]["Portfolio"]; sc = PMS["screen_check"]
D4 = {"id": "o4", "short": "Hậu kiểm · bài học", "t": "Bước 4b · Hậu kiểm: giá thực tế so với phân tích, và thông tin đã bỏ sót",
      "info": f"Giá mới nhất {PMS['latest_date']} · tách lãi/lỗ theo mô hình chỉ số đơn (β × chỉ số nhóm)",
      "macroTitle": "So sánh các phiên bản và bài học",
      "macro": [
       {"x": f"<b>Phiên bản 1 (có BSR 59,5%):</b> 200 triệu → {vn(V1['end_value']/1e6)} triệu ({vn(v1p['HPR (%)'])}%), Sharpe {vn(v1p['Sharpe'], '.2f')}, IR {vn(v1p['Information ratio'], '.2f')}. "
             f"<b>Phiên bản 2 (thay BSR bằng VNM, mỗi mã tối đa 40%):</b> → {vn(V2['end_value']/1e6)} triệu ({vn(V2['perf']['Portfolio']['HPR (%)'])}%), IR so với VN-Index {vn(V2['perf']['Portfolio']['Information ratio'], '.2f')}. "
             f"<b>Phiên bản 3 (chỉ mã VN30, MSN thay NT2):</b> → {vn(S['end_value']/1e6)} triệu ({vn(P['HPR (%)'])}%), Sharpe {vn(P['Sharpe'], '.2f')}, IR so với VN30-Index {vn(P['Information ratio'], '.2f')}. VN-Index {vn(BM['VN-Index']['HPR (%)'])}%, VN30-Index {vn(BM['VN30-Index']['HPR (%)'])}%. "
             "Nếu chia đều 5 mã của phiên bản 1 (mỗi mã 20%) thì −3,1%, vẫn thắng VN-Index: khâu chọn mã cơ bản đúng, khâu chia tỷ trọng (Markowitz dựa trên lợi nhuận lịch sử) mới là chỗ sai."},
       {"x": "<b>Vì sao BSR giảm 24%:</b> ngày 15/10 BSR công bố lợi nhuận quý 3 sơ bộ giảm 9% so với quý 2 và định hướng biên lọc dầu 2027 thấp hơn khoảng 30%; từ 02/11 kỳ vọng đàm phán Mỹ–Iran kéo Brent giảm mạnh; cổ phiếu dầu khí đã tăng khoảng 40% từ cuối tháng 7 nên bị chốt lời; PVN phải thoái tối thiểu 2,13% BSR trước 11/3/2027 (nguồn cung cổ phiếu)."},
       {"x": "<b>Các loại thông tin đã bỏ sót và sẽ kiểm tra thêm từ nay:</b> (1) lợi nhuận có đang ở đỉnh chu kỳ không: so lợi nhuận hiện tại với bình quân 3 năm, tính P/E trên lợi nhuận bình quân; (2) giá mục tiêu và dự báo lợi nhuận năm sau của các CTCK so với giá mua; "
             "(3) giá hàng hóa đang ở đỉnh và dự báo (EIA, CTCK), lịch sử giá khi có tin ngừng bắn; (4) cổ phiếu đã tăng nóng (tăng hơn 40–80% trong vài tháng); (5) nguồn cung cổ phiếu sắp ra (thoái vốn Nhà nước, phát hành); "
             "(6) chất lượng lợi nhuận: dòng tiền kinh doanh, tồn kho (MWG dòng tiền quý 3 âm 531 tỷ); (7) rủi ro chung của thị trường: khối ngoại bán ròng, dư nợ ký quỹ kỷ lục, lịch các cuộc điều tra thuế của Mỹ; "
             "(8) kiểm tra độ nhạy của tỷ trọng: so danh mục Sharpe cao nhất với danh mục chia đều trước khi chốt."},
       {"x": f"<b>Bộ lọc có hiệu quả không (toàn bộ top 200 mã, 01/10–30/11):</b> nhóm bị định giá thấp theo cách cũ có trung vị −6,3%, theo cách mới (thêm P/E trên lợi nhuận bình quân 3 năm, bỏ ngành ở đỉnh chu kỳ hàng hóa) −3,5%, các mã còn lại −3,9%. Cách mới tốt hơn rõ, nhưng 2 tháng là quá ngắn để kết luận."},
       {"x": "<b>Mã bị loại vì cờ đỏ có đúng không:</b> PNJ −50,1%, DGC −13,7%, PC1 −6,1% (loại đúng); VCG +0,7%, POW +3,1%, CTS +7,7% (loại không làm mất nhiều)."}],
      "stockTitle": "Từng mã: lãi/lỗ do thị trường và phần riêng của mã", "stocks": st4, "newsTitle": "Diễn biến 10–11/2026 (ngày, sự kiện)"}
PICK = {"intro": INTRO, "steps": STEPS, "dates": [D1, D2, D3, D4]}
json.dump(PICK, open(os.path.join(R, "pick_data_oct.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", len(SECS), "sectors", len(stocks2), "picks; macro items Jun-Sep:", sum(len(pre(v)) for v in MJS.values()))
