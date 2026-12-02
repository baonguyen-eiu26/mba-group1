"""Builds research/pick_data.json for artifact tab 4: text written from the three research files, metrics read from the screens."""
import json, os, pandas as pd
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(B, "analysis")
S2 = json.load(open(os.path.join(A, "v2_summary.json")))


def scr(tag):
    return pd.read_csv(os.path.join(A, f"news_screen_{tag}.csv"), index_col=0)


def ev(tag):
    return pd.read_csv(os.path.join(A, f"news_sector_evidence_{tag}.csv"), index_col=0)


def m(t, tag):
    s = scr(tag)
    r = s.loc[t] if t in s.index else pd.read_csv(os.path.join(A, f"top200_screen_{tag}.csv"), index_col=0).loc[t]
    f = lambda v, d=1: None if pd.isna(v) else round(float(v), d)
    return {"pe": f(r["P/E"]), "pe5": f(r["P/E 5Y avg"]), "pb": f(r["P/B"], 2), "roe": f(r["ROE (%)"]), "eps": f(r["EPS growth YoY (%)"]),
            "npl": f(r["NPL (%)"], 2), "de": f(r["D/E"], 2), "liq": f(r["Value traded 20D (bn)"], 0), "vs": f(r["Valuation score"], 2)}


def sev(sector, tag):
    r = ev(tag).loc[sector]
    return [["12 tháng", round(r["12m return (%)"], 1), "%"], ["EPS trung vị", round(r["Median EPS growth YoY (%)"], 1), "%"],
            ["P/E", round(r["Median P/E"], 1), ""], ["P/E so với TB 5 năm", round(r["P/E vs own 5Y (median)"], 2), "×"]]


def T2(sector, tag):
    r = pd.read_csv(os.path.join(A, f"top200_sectors_{tag}.csv"), index_col=0).loc[sector]
    return [["12 tháng", round(r["12m cap-wt (%)"], 1), "%"], ["EPS trung vị", round(r["Median EPS growth (%)"], 1), "%"],
            ["P/E", round(r["Median P/E"], 1), ""], ["P/E so với TB 5 năm", round(r["P/E vs own 5Y"], 2), "×"], ["Điểm ngành", round(r["Quant score"], 2), ""]]


def vn(v, f):
    return format(v, f).replace('.', ',').replace('-', '−')


def wtxt(w):
    return ", ".join(f"{k} {vn(v*100, '.1f')}%" for k, v in w.items() if k != "RISK_FREE") + f"; tài sản phi rủi ro {vn(w['RISK_FREE']*100, '.1f')}%"


L = {  # sources
 "gdp25": ["NĐT: GDP 9T/2025", "https://nhadautu.vn/gdp-quy-iii-2025-tang-823-9-thang-uoc-dat-785-d99674.html"],
 "tgt26": ["NĐT: mục tiêu GDP 2026", "https://nhadautu.vn/quoc-hoi-giao-muc-tieu-gdp-2026-tu-10-tro-len-binh-quan-dau-nguoi-5400-5500-usd-d100699.html"],
 "cred25": ["DĐDN: tín dụng 11/2025", "https://diendandoanhnghiep.vn/den-cuoi-thang-11-tang-truong-tin-dung-dat-tren-18-2-trieu-ty-dong-tang-16-56-10167056.html"],
 "cpi25": ["Tuổi Trẻ: CPI 10T/2025", "https://tuoitre.vn/lam-phat-10-thang-tang-3-27-nhom-hang-hoa-nao-tang-gia-manh-nhat-20251106131135468.htm"],
 "ret25": ["Báo Đấu thầu: bán lẻ 10T/2025", "https://baodauthau.vn/10-thang-tong-muc-ban-le-hang-hoa-va-doanh-thu-dich-vu-tieu-dung-tang-93-post188936.html"],
 "pi25": ["VCCI: giải ngân đầu tư công 2025", "https://vcci.com.vn/en/news/infographics-giai-ngan-von-dau-tu-cong-11-thang-dat-553250-ty-dong"],
 "ftse": ["Báo Chính phủ: FTSE nâng hạng", "https://en.baochinhphu.vn/ftse-russell-upgrades-viet-nams-stock-market-to-emerging-status-11125100810301948.htm"],
 "tar20": ["TT WTO: thuế đối ứng 20%", "https://trungtamwto.vn/chuyen-de/30313-my-ap-thue-doi-ung-20-doanh-nghiep-viet-thay-doi-mo-hinh-xuat-khau-de-thich-nghi"],
 "khoan": ["VOH: bỏ thuế khoán 1/1/2026", "https://voh.com.vn/kinh-te/tu-112026-chinh-thuc-bo-thue-khoan-chuyen-sang-ke-khai-thue-642709.html"],
 "npl25": ["24hMoney: nợ xấu NH Q3/2025", "https://24hmoney.vn/news/buc-tranh-no-xau-ngan-hang-quy-3-2025-c30a2676699.html"],
 "gdp26": ["VnExpress: GDP Q3/2026", "https://vnexpress.net/gdp-quy-iii-tang-9-95-5127865.html"],
 "nso26": ["NSO: KT-XH 9T/2026", "https://www.nso.gov.vn/du-lieu-va-so-lieu-thong-ke/2026/10/bao-cao-tinh-hinh-kinh-te-xa-hoi-quy-iii-va-9-thang-nam-2026/"],
 "cpi26": ["Nhân Dân: CPI 10T/2026", "https://nhandan.vn/10-thang-nam-2026-cpi-tang-457-so-voi-cung-ky-post999862.html"],
 "rate26": ["TTTC-TT: lãi suất 11/2026", "https://thitruongtaichinhtiente.vn/lai-suat-dau-thang-11-2026-tien-gui-tiet-kiem-dong-loat-ha-nhiet-chung-chi-tien-gui-dieu-chinh-nhe-86726.html"],
 "re26": ["Vietstock: NHNN kiểm soát tín dụng BĐS 2026", "https://vietstock.vn/2026/01/ngan-hang-nha-nuoc-khong-siet-cho-vay-bat-dong-san-nam-2026-757-1390118.htm"],
 "pi26": ["Vietstock: giải ngân đầu tư công 11/2026", "https://vietstock.vn/2026/11/giai-ngan-von-dau-tu-cong-vuot-75-ke-hoach-761-1516002.htm"],
 "mid26": ["Tuổi Trẻ: kế hoạch trung hạn 8,22 triệu tỷ", "https://tuoitre.vn/quoc-hoi-dong-y-phan-bo-8-22-trieu-ti-dong-von-dau-tu-cong-trung-han-20260424114621296.htm"],
 "s301": ["Tuổi Trẻ: thuế 12,5% của Mỹ", "https://tuoitre.vn/my-ap-muc-thue-moi-125-nhieu-doanh-nghiep-noi-tac-dong-khong-lon-100260726182437649.htm"],
 "oil26": ["24hMoney: Hormuz và giá dầu", "https://24hmoney.vn/news/hormuz-tro-thanh-bien-so-cua-gia-dau-c25a2828603.html"],
 "fii26": ["24hMoney: khối ngoại sau nâng hạng", "https://24hmoney.vn/news/nang-hang-roi-khoi-ngoai-van-xa-khong-thuong-tiec-c1a2855698.html"],
 "vni26": ["Vietstock: thị trường 18/11/2026", "https://vietstock.vn/2026/11/nhip-dap-thi-truong-1811-khoi-ngoai-tiep-tuc-ban-rong-manh-vn-index-ve-sat-moc-1700-diem-1636-1515740.htm"],
 "bank26": ["TNCK: ngân hàng Q3/2026", "https://www.tinnhanhchungkhoan.vn/nganh-ngan-hang-loi-nhuan-tang-truong-ap-luc-no-xau-gia-tang-post401691.html"],
 "sec26": ["CafeF: LN ngành chứng khoán Q3/2026", "https://cafef.vn/loi-nhuan-nganh-chung-khoan-boc-hoi-hon-40-trong-quy-iii-188261102133736448.chn"],
 "fpt26": ["CafeF: chuyện gì với FPT", "https://cafef.vn/chuyen-gi-dang-xay-ra-voi-fpt-188261119160907863.chn"],
}
s = lambda *k: [L[x] for x in k]

steps = [["Đọc tin tức & vĩ mô", "chính sách, số liệu kinh tế, sự kiện tại đúng ngày quyết định"],
         ["Chọn ngành", "quét top 200 mã HOSE theo 22 ngành ICB (xu hướng giá, tăng trưởng EPS, định giá so với lịch sử, ROE), rồi đối chiếu với tin tức"],
         ["Lọc mã bằng chỉ số", "Week 6: EPS > 0, ROE ≥ 10%, thanh khoản ≥ 10 tỷ/phiên, nợ xấu ≤ 3% (NH), D/E ≤ 1,5; điểm định giá tương đối < 1,15"],
         ["Đối chiếu tin tức từng mã", "cờ đỏ (pháp lý, lãi bất thường một lần, làm đẹp lợi nhuận) thì loại; mã “thận trọng” chỉ chọn khi trong ngành không đủ mã “ổn”"],
         ["Đường biên & tỷ trọng", "Markowitz như Week 5: mỗi mã 5–25%, mỗi ngành ≤ 40%, rồi chọn điểm trên CML theo σ của khách"]]

F0 = S2["formation"]; RN = S2["rebalance_now"]; fv = S2["final_value_200m"]

D1 = {"id": "d1", "short": "Mốc 1 · 01/12/2025", "t": "Mốc 1 · Lập danh mục ngày 01/12/2025",
 "info": "Chỉ dùng tin có trước 28/11/2025 · giá 12/2022–11/2025 · BCTC quý 3/2025 · σ mục tiêu 15%",
 "macro": [
  {"x": "<b>Tăng trưởng mạnh:</b> GDP 9 tháng 2025 tăng 7,85% (quý 3 +8,23%). Quốc hội đặt mục tiêu GDP 2026 từ 10% trở lên.", "src": s("gdp25", "tgt26")},
  {"x": "<b>Tín dụng nóng:</b> tín dụng tăng 16,56% đến 27/11/2025 (cả năm khoảng 19%); CPI 10 tháng 3,27%. Thuận lợi cho ngân hàng, nhưng cần theo dõi chất lượng tài sản.", "src": s("cred25", "cpi25")},
  {"x": "<b>Đầu tư công</b> giải ngân cao kỷ lục năm 2025; dự toán 2026 dành khoảng 1,12 triệu tỷ cho đầu tư phát triển. Hưởng lợi: thép, vật liệu, xây dựng.", "src": s("pi25")},
  {"x": "<b>FTSE Russell nâng hạng Việt Nam</b> (công bố 08/10/2025, hiệu lực 21/9/2026): kỳ vọng thanh khoản và dòng vốn ngoại. Hưởng lợi: chứng khoán, cổ phiếu vốn hóa lớn.", "src": s("ftse")},
  {"x": "<b>Mỹ áp thuế đối ứng 20%</b> từ 07/8/2025 (40% với hàng trung chuyển): bất lợi cho dệt may, gỗ, thủy sản.", "src": s("tar20")},
  {"x": "<b>Tiêu dùng:</b> bán lẻ 10 tháng +9,3%; bỏ thuế khoán hộ kinh doanh từ 1/1/2026 (nhóm suy luận: lợi thế cho chuỗi bán lẻ chính thức).", "src": s("ret25", "khoan")},
  {"x": "<b>Bất động sản:</b> tín dụng BĐS tăng nhanh, nợ xấu một số ngân hàng tăng; IPS của khách đã loại BĐS dân cư (ESG). Giá dầu thấp, lợi nhuận ngành dầu khí giảm 11%.", "src": s("npl25")}],
 "sectors": [
  {"id": "bank", "n": "Ngân hàng", "dec": "Tăng tỷ trọng", "ev": sev("Banks", "f2025"),
   "f": {"pol": "Tín dụng 2025 khoảng 19%; mục tiêu GDP 10% cần vốn tín dụng.", "news": "Lợi nhuận quý 3/2025 tăng mạnh ở nhiều ngân hàng (CTG +62%).",
         "trend": "Tăng 38% trong 12 tháng, dẫn đầu thị trường.", "earn": "Phân hóa: EPS trung vị chỉ +2,5%.", "val": "P/E 8,3, thấp hơn trung bình 5 năm.",
         "risk": "Nợ xấu tăng ở STB, TPB; tín dụng BĐS lớn."}, "src": s("cred25", "npl25")},
  {"id": "sec", "n": "Chứng khoán", "dec": "Tăng tỷ trọng", "ev": sev("Securities", "f2025"),
   "f": {"pol": "FTSE nâng hạng 08/10/2025.", "news": "Thanh khoản kỷ lục, nhiều công ty vượt kế hoạch năm.", "trend": "Tăng 37% trong 12 tháng.",
         "earn": "EPS trung vị +9%.", "val": "P/E 21,8, thấp hơn trung bình 5 năm (0,92 lần).", "risk": "Biến động 37,5%/năm, cao nhất; lợi nhuận phụ thuộc tự doanh và thanh khoản."}, "src": s("ftse")},
  {"id": "steel", "n": "Thép & vật liệu", "dec": "Tăng tỷ trọng", "ev": sev("Steel & materials", "f2025"),
   "f": {"pol": "Đầu tư công 2026; thuế chống bán phá giá thép cán nóng Trung Quốc từ 06/7/2025.", "news": "Hòa Phát Dung Quất 2 đi vào hoạt động quý 3/2025.",
         "trend": "Tăng 21% trong 12 tháng.", "earn": "EPS trung vị +42%.", "val": "P/E chỉ bằng 0,75 lần trung bình 5 năm.", "risk": "Nợ vay HPG kỷ lục khoảng 96.800 tỷ."},
   "src": [["Báo Pháp luật: nợ vay HPG", "https://doanhnhan.baophapluat.vn/no-vay-hoa-phat-hpg-lap-ky-luc-96838-ty-dong-chi-phi-lai-vay-tang-vot-khi-dung-quat-2-dung-von-hoa-88228.html"]]},
  {"id": "retail", "n": "Bán lẻ", "dec": "Tăng tỷ trọng", "ev": sev("Retail", "f2025"),
   "f": {"pol": "Bán lẻ 10 tháng +9,3%; bỏ thuế khoán từ 1/1/2026; mùa mua sắm cuối năm và Tết.", "news": "MWG lãi kỷ lục, Bách Hóa Xanh có lãi.",
         "trend": "Tăng 21% trong 6 tháng.", "earn": "EPS trung vị +94%.", "val": "P/E bằng 0,71 lần trung bình 5 năm.", "risk": "PNJ bị thanh tra kinh doanh vàng (cờ đỏ)."}, "src": s("ret25", "khoan")},
  {"id": "fert", "n": "Phân bón (mới, từ quét top 200)", "dec": "Tăng tỷ trọng", "ev": T2("Chemicals", "f2025"),
   "f": {"pol": "Từ 01/7/2025, phân bón chịu VAT 5% và được khấu trừ VAT đầu vào; SSI ước lợi nhuận DCM tăng khoảng 200 tỷ/năm, phần lợi bền vững.",
         "news": "DCM lãi quý 3/2025 gấp 2,7 lần, biên gộp tăng từ 14% lên 22%.", "earn": "9 tháng 2025, lợi nhuận DCM +45%.",
         "risk": "Giá urê theo chu kỳ; giá khí đầu vào. Chỉ chọn DCM vì DPM trượt ROE (7%), DGC đắt so với ngành."},
   "src": [["Tuổi Trẻ 28/11/2025: phân bón lãi đậm", "https://tuoitre.vn/dam-phu-my-dam-ca-mau-cung-nhieu-doanh-nghiep-phan-bon-dong-loat-bao-lai-dam-20251128002726808.htm"]]},
  {"id": "power", "n": "Điện (mới, từ quét top 200)", "dec": "Trung lập", "ev": T2("Electricity", "f2025"),
   "f": {"pol": "Nhu cầu điện tăng theo GDP; EVN tăng giá bán lẻ 4,8% (5/2025).", "news": "NT2 lãi 9 tháng 2025 bằng 207% kế hoạch.",
         "val": "NT2: P/E 10,3, trung bình 5 năm 20,7.", "risk": "Thủy văn, khoản phải thu từ EVN. Chỉ chọn NT2 làm mã phòng thủ cho khách rủi ro trung bình; POW loại vì nhiệt điện than (ESG)."},
   "src": [["ACBS: NT2 quý 3/2025", "https://acbs.com.vn/?p=27121"]]},
  {"id": "food", "n": "Thực phẩm (mới, từ quét top 200)", "dec": "Trung lập", "ev": T2("Food Producers", "f2025"),
   "f": {"news": "DBC lãi tăng mạnh nhờ giá heo, nhưng giá heo đã giảm còn 46–50 nghìn/kg vào tháng 11/2025.",
         "risk": "Không chọn mã nào. VNM được đánh giá ổn nhưng đắt so với ngành (điểm định giá 1,48). DBC lãi theo chu kỳ giá heo. HAG có cờ đỏ: kiểm toán nghi ngờ khả năng hoạt động liên tục. ANV, VHC là thủy sản xuất khẩu, chịu thuế Mỹ."},
   "src": [["CafeF: giá lợn hơi giảm", "https://cafef.vn/gia-lon-hoi-giam-manh-188251116074144233.chn"]]},
  {"id": "ins", "n": "Bảo hiểm (mới, từ quét top 200)", "dec": "Trung lập", "ev": T2("Nonlife Insurance", "f2025"),
   "f": {"news": "BVH lãi 9 tháng 2025 +35%, chủ yếu từ thu nhập đầu tư.", "earn": "EPS trung vị ngành chỉ +1%.",
         "risk": "Không chọn: tăng trưởng ngành thấp, BVH có điểm định giá 1,09 (gần ngưỡng)."},
   "src": [["NĐT: BVH 9 tháng 2025", "https://nhadautu.vn/tap-doan-bao-viet-bvh-loi-nhuan-sau-thue-9-thang-dau-nam-2025-tang-truong-353-so-voi-cung-ky-d100430.html"]]},
  {"id": "cons", "n": "Xây dựng hạ tầng", "dec": "Trung lập", "ev": sev("Construction", "f2025"),
   "f": {"pol": "Hưởng lợi đầu tư công.", "earn": "ROE trung vị chỉ 5,8%: chỉ VCG qua vòng lọc, nhưng lãi của VCG là khoản thoái vốn một lần.",
         "val": "Rẻ (0,70 lần lịch sử) vì biên lợi nhuận mỏng.", "risk": "Không có mã nào vừa đạt chỉ số vừa không có cờ đỏ, nên không chọn. Đầu tư công được thể hiện qua thép."}, "src": []},
  {"id": "oil", "n": "Dầu khí", "dec": "Tránh", "ev": sev("Oil & gas", "f2025"),
   "f": {"pol": "Giá dầu thấp, cung dư.", "earn": "EPS trung vị −11%.", "trend": "Giảm 3% trong 12 tháng.", "risk": "Không có động lực tại thời điểm này."}, "src": []},
  {"id": "it", "n": "Công nghệ thông tin", "dec": "Tránh", "ev": sev("IT", "f2025"),
   "f": {"trend": "Giảm 19% trong 12 tháng.", "news": "FPT tăng trưởng chậm lại; khách hàng chuyển ngân sách sang AI.", "risk": "Rủi ro cấu trúc ngành gia công phần mềm."}, "src": []},
  {"id": "exp", "n": "Xuất khẩu (dệt may, thủy sản)", "dec": "Tránh", "ev": sev("Exporters", "f2025"),
   "f": {"pol": "Thuế đối ứng Mỹ 20%, thuế trung chuyển 40%.", "trend": "Giảm 14% trong 12 tháng."}, "src": s("tar20")},
  {"id": "re", "n": "Bất động sản", "dec": "Tránh", "ev": sev("Real estate", "f2025"),
   "f": {"pol": "IPS loại BĐS dân cư (ESG); tín dụng BĐS là rủi ro của hệ thống.", "val": "P/E 41, đắt hơn lịch sử 1,33 lần."}, "src": []},
  {"id": "port", "n": "Cảng & logistics", "dec": "Trung lập", "ev": sev("Logistics & ports", "f2025"),
   "f": {"trend": "Tăng 35% trong 12 tháng.", "risk": "Phụ thuộc xuất khẩu sang Mỹ đang chịu thuế 20%; ưu tiên ngành hưởng lợi từ trong nước."}, "src": []}],
 "stockTitle": "Bước 3–4 · Danh mục lập ngày 01/12/2025",
 "stockNote": f"Đường biên dùng giá 12/2022–11/2025. Danh mục rủi ro tối ưu: lợi nhuận kỳ vọng {vn(F0['tangency']['ret']*100, '.1f')}%, σ {vn(F0['tangency']['vol']*100, '.1f')}%. Lợi nhuận kỳ vọng này cao vì cửa sổ dữ liệu chứa đợt tăng mạnh 2025, nên cần thận trọng. Để σ = 15%, chỉ {vn(F0['y_risky']*100, '.1f')}% vốn vào cổ phiếu. <b>Tỷ trọng:</b> {wtxt(F0['w_complete'])}.",
 "stocks": [
  {"t": "CTG", "sec": "Ngân hàng", "dec": "Chọn", "m": m("CTG", "f2025"),
   "r": {"val": "P/E 7,9 so với trung bình 5 năm 9,1.", "qual": "ROE 21%, nợ xấu 1,09%, thuộc nhóm thấp nhất.", "growth": "EPS +54%.",
         "news": "Lợi nhuận trước thuế 9 tháng 2025 đạt 29.535 tỷ; quý 3 +62%.", "next": "Tăng vốn qua cổ tức bằng cổ phiếu.", "risk": "Pha loãng; bị giới hạn room tín dụng."},
   "src": [["NĐT: 10 nhà băng lãi trên 10.000 tỷ", "https://nhadautu.vn/10-nha-bang-bao-lai-tren-10000-ty-d100459.html"], L["npl25"]]},
  {"t": "ACB", "sec": "Ngân hàng", "dec": "Chọn", "m": m("ACB", "f2025"),
   "r": {"val": "P/B 1,36 so với trung bình 5 năm 1,61.", "qual": "ROE 19,9%; nợ xấu khoảng 1,1%, giảm 15% so với đầu năm.", "growth": "EPS −7%: điểm yếu.",
         "news": "Lợi nhuận trước thuế quý 3/2025 khoảng 5.382 tỷ (+11%).", "risk": "Tăng trưởng chậm hơn nhóm. Được chọn thay STB và SSB (cờ đỏ) và TPB (thận trọng)."},
   "src": [["Báo Pháp luật: ACB quý 3/2025", "https://doanhnhan.baophapluat.vn/acb-bao-lai-5382-ty-dong-quy-3-no-xau-giam-15-so-voi-dau-nam-87943.html"]]},
  {"t": "CTS", "sec": "Chứng khoán", "dec": "Chọn", "m": m("CTS", "f2025"),
   "r": {"val": "P/E 11,9 so với trung bình 5 năm 23,9.", "qual": "ROE 24,6%; thuộc VietinBank.", "growth": "EPS +108%.",
         "news": "Lợi nhuận trước thuế 9 tháng 2025 khoảng 688 tỷ, bằng 230% kế hoạch năm.", "next": "Đổi tên thành VBSE; hưởng lợi nâng hạng FTSE.",
         "risk": "Lợi nhuận theo chu kỳ thị trường; D/E 2,9 do vốn vay cho vay ký quỹ. Được chọn thay VIX (cờ đỏ)."},
   "src": [["Báo Pháp luật: CTS 9 tháng 2025", "https://doanhnhan.baophapluat.vn/vietinbank-securities-cts-sap-doi-ten-9-thang-lai-688-ty-dong-vuot-230-ke-hoach-nam-88202.html"]]},
  {"t": "HPG", "sec": "Thép", "dec": "Chọn", "m": m("HPG", "f2025"),
   "r": {"val": "P/E 14,2 so với trung bình 5 năm 26,1.", "qual": "ROE 11,9%; dẫn đầu thị phần thép.", "growth": "EPS 12 tháng −1,5% vì Dung Quất 2 chưa được ghi nhận đủ.",
         "news": "Lợi nhuận sau thuế quý 3/2025 đạt 4.012 tỷ (+33%); Dung Quất 2 đi vào hoạt động; thuế chống bán phá giá thép cán nóng Trung Quốc từ 06/7/2025.",
         "next": "Ghi nhận đủ Dung Quất 2; điều tra chống lẩn tránh thuế với thép cán nóng khổ lớn.", "risk": "Nợ vay kỷ lục khoảng 96.838 tỷ."},
   "src": [["Tạp chí Công Thương: HPG 9T/2025", "https://tapchicongthuong.vn/hoa-phat-hoan-thanh-78--ke-hoach-loi-nhuan-nam-sau-9-thang-nam-2025-289885.htm"], ["Bộ Công Thương: chống lẩn tránh", "https://moit.gov.vn/tin-tuc/bo-cong-thuong-ap-dung-bien-phap-chong-lan-tranh-bien-phap-phong-ve-thuong-mai-tam-thoi-doi-voi-mot-so-san-pham-thep-can.html"]]},
  {"t": "MWG", "sec": "Bán lẻ", "dec": "Chọn", "m": m("MWG", "f2025"),
   "r": {"val": "P/E 20,3 so với trung bình 5 năm 46,2.", "qual": "ROE 19,4%; tiền mặt khoảng 39.000 tỷ.", "growth": "EPS +94%.",
         "news": "Lợi nhuận sau thuế 9 tháng 2025 đạt 4.989 tỷ (+73%); Bách Hóa Xanh có lãi.", "next": "Mùa Tết; kế hoạch IPO Điện Máy Xanh.", "risk": "Sức mua có thể yếu đi."},
   "src": [["TTTC-TT: MWG lãi kỷ lục", "https://thitruongtaichinhtiente.vn/the-gioi-di-dong-bao-lai-ky-luc-nam-giu-gan-39-000-ty-dong-tien-mat-73342.html"]]},
  {"t": "DGW", "sec": "Bán lẻ / phân phối", "dec": "Chọn", "m": m("DGW", "f2025"),
   "r": {"val": "P/E 18,3, ngang trung bình; P/B 2,97 so với 4,0.", "qual": "ROE 16,9%.", "growth": "EPS +33%.",
         "news": "Lợi nhuận 9 tháng 2025 đạt 393 tỷ (+30%); bị phạt và truy thu thuế 7,6 tỷ, nhỏ so với quy mô.", "next": "Phân phối thêm nhãn hàng mới.",
         "risk": "Biên lợi nhuận mỏng. Được chọn thay PNJ (cờ đỏ)."},
   "src": [["Báo Pháp luật: DGW 9T/2025", "https://doanhnhan.baophapluat.vn/digiworld-dgw-hoan-tat-nop-phat-va-truy-thu-thue-hon-76-ty-dong-lai-rong-9-thang-tang-truong-30-89109.html"]]},
  {"t": "DCM", "sec": "Phân bón (mới)", "dec": "Chọn", "m": m("DCM", "f2025"),
   "r": {"val": "P/E 9,5 so với trung bình 5 năm 10,5.", "qual": "ROE 18%; tiền mặt ròng, quản trị sạch.", "growth": "EPS +23%; lợi nhuận 9 tháng 2025 +45%.",
         "news": "Lãi quý 3/2025 khoảng 328 tỷ, gấp 2,7 lần; biên gộp lên khoảng 22%.", "next": "Cả năm 2026 được hưởng lợi từ khấu trừ VAT đầu vào.",
         "risk": "Giá urê và giá khí theo chu kỳ."},
   "src": [["Báo Pháp luật: DCM quý 3/2025", "https://doanhnhan.baophapluat.vn/dam-ca-mau-dcm-bao-lai-quy-iii2025-tang-27-lan-cung-ky-88310.html"]]},
  {"t": "NT2", "sec": "Điện (mới)", "dec": "Chọn", "m": m("NT2", "f2025"),
   "r": {"val": "P/E 10,3 so với trung bình 5 năm 20,7.", "qual": "ROE 15,4%; hợp đồng mua bán điện với EVN và mua khí với PV GAS đến 2036.",
         "growth": "EPS +162%: biên lợi nhuận phục hồi.", "news": "Lãi 9 tháng 2025 bằng 207% kế hoạch năm.",
         "risk": "Lịch sử từng trích lập khoản phải thu từ EVN (2022). Vai trò: mã phòng thủ, tương quan thấp với thị trường."},
   "src": [["ACBS: NT2 quý 3/2025", "https://acbs.com.vn/?p=27121"]]}],
 "out": [
  {"t": "PNJ", "why": "Chỉ số đẹp nhưng là <b>cờ đỏ</b>. Ngày 30/5/2025, Thanh tra NHNN chuyển dấu hiệu vi phạm hóa đơn, thuế sang Bộ Công an; doanh thu vàng 24K giảm 44%. Sau đó cổ phiếu mất khoảng 80% trong năm 2026.",
   "src": [["VnEconomy: kết luận thanh tra vàng", "https://vneconomy.vn/thanh-tra-ngan-hang-nha-nuoc-cong-bo-dau-hieu-vi-pham-hinh-su-va-chuyen-co-quan-cong-an-tai-4-cong-ty-kinh-doanh-vang.htm"]]},
  {"t": "STB", "why": "Điểm định lượng cao nhất ngành ngân hàng nhưng là <b>cờ đỏ</b>. Lợi nhuận 9 tháng 2025 tăng nhờ cắt 8,1% chi phí dự phòng, trong khi nợ xấu tăng 28,6%. Ngày 08/01/2026, ngân hàng báo lỗ quý 4 khoảng 3.360 tỷ, nợ xấu lên 6,31%.",
   "src": [["Người Quan Sát 31/10/2025", "https://nguoiquansat.vn/sacombank-co-hon-11-500-ty-dong-no-xau-kha-nang-mat-von-252148.html"], ["VnBusiness 08/01/2026", "https://vnbusiness.vn/sacombank-co-the-bao-lo-hon-3300-ty-dong-trong-quy-cuoi-nam-2025.html"]]},
  {"t": "SSB", "why": "Tăng trưởng EPS +39% đến từ khoản thu một lần khi bán PTF cho AEON (AEON tranh chấp thương vụ từ 6/2025).",
   "src": [["Tuổi Trẻ News: AEON và PTF", "https://news.tuoitre.vn/aeon-financial-announces-invalidation-of-ma-deal-with-vietnams-seabank-103250607160414178.htm"]]},
  {"t": "VIX", "why": "Lợi nhuận gấp 9 lần nhưng chủ yếu từ tự doanh tập trung vào cổ phiếu hệ sinh thái Gelex. Đến 9 tháng 2026, lợi nhuận giảm khoảng 90%.",
   "src": [["Nhà Đầu tư: danh mục VIX", "https://nhadautu.vn/chung-khoan-vix-da-chot-lai-vsc-hah-bsr-d99784.html"]]},
  {"t": "VCG", "why": "Lợi nhuận quý 3/2025 gấp 41 lần nhờ bán dự án Cát Bà Amatina, lãi một lần hơn 3.000 tỷ. Tháng 3/2026, cựu chủ tịch bị bắt.",
   "src": [["Báo Pháp luật: VCG thoái vốn", "https://doanhnhan.baophapluat.vn/thoai-von-vcr-vinaconex-vcg-bao-lai-rong-quy-3-tang-41-lan-no-dai-han-giam-manh-88234.html"]]},
  {"t": "TPB", "why": "Đạt chỉ số nhưng ở mức thận trọng: nợ xấu tăng 0,7 điểm % trong quý 3/2025, trong khi ngành có mã tốt hơn.", "src": [L["npl25"]]},
  {"t": "FPT", "why": "Ngành CNTT bị tránh: tăng trưởng chậm lại, AI đe dọa mảng gia công phần mềm, cổ phiếu chưa rẻ so với ngành."},
  {"t": "POW", "why": "Nhiệt điện than Vũng Áng 1 chiếm khoảng 32% sản lượng, trái với yêu cầu ESG của khách (loại than); ROE 5,4%.",
   "src": [["PV Power: thông cáo NĐT 2025", "https://pvpower.vn/pow-media/to-ir/v--thong-cao-ndt-2025---15-1-26.pdf"]]},
  {"t": "HAG", "why": "Cờ đỏ: kiểm toán nghi ngờ khả năng hoạt động liên tục, vỡ nợ trái phiếu, chủ tịch chuyển nhượng 25 triệu cổ phiếu cho con trai.",
   "src": [["Báo Pháp luật: HAG", "https://doanhnhan.baophapluat.vn/xoa-duoc-lo-luy-ke-nhung-bi-kiem-toan-nghi-ngo-ve-kha-nang-hoat-dong-lien-tuc-hagl-hag-len-ke-hoach-thanh-ly-tai-san-va-hoan-doi-no-85753.html"]]},
  {"t": "VNM", "why": "Tin tức tốt (doanh thu quý 3/2025 kỷ lục, cổ tức cao) nhưng đắt so với ngành thực phẩm (điểm định giá 1,48) và lợi nhuận 9 tháng 2025 giảm 9,8%."}]}

rv = S2["review"]
D2 = {"id": "d2", "short": "Rà soát · 01/06/2026", "t": "Rà soát IPS 6 tháng · 01/06/2026",
 "info": "Chỉ dùng tin đến 29/5/2026 · BCTC quý 1/2026 · quy tắc: bán mã trượt vòng lọc hoặc có cờ đỏ mới",
 "macroTitle": "Sự kiện từ 12/2025 đến 5/2026 và tác động lên danh mục",
 "macro": [
  {"x": "<b>STB báo lỗ quý 4/2025</b> (08/01/2026), nợ xấu lên 6,31%. Danh mục không nắm STB vì đã gắn cờ đỏ từ mốc 1."},
  {"x": "<b>Tòa án Tối cao Mỹ hủy thuế đối ứng</b> (20/02/2026); xung đột Iran từ cuối tháng 2 đẩy Brent lên đỉnh trên 110–128 USD.", "src": s("oil26")},
  {"x": "<b>NHNN giới hạn tín dụng BĐS:</b> từ 2026, tín dụng BĐS của mỗi ngân hàng không được tăng nhanh hơn tín dụng chung.", "src": s("re26")},
  {"x": "<b>Cờ đỏ mới ở ngoài danh mục:</b> VCG (cựu chủ tịch bị bắt, 3/2026), PC1 (chủ tịch và tổng giám đốc bị khởi tố, 16/5/2026), PNJ (phạt và truy thu thuế 5,3 tỷ, 2/2026)."},
  {"x": f"<b>Kết quả rà soát:</b> cả 8 mã vẫn đạt vòng lọc với BCTC quý 1/2026 và không có cờ đỏ mới, nên <b>giữ nguyên</b>. CTS chuyển sang mức theo dõi vì đã hạ kế hoạch lợi nhuận 2026 xuống 36,5%."}],
 "stockTitle": "Kiểm tra từng mã đang nắm",
 "stocks": [
  {"t": "CTS", "sec": "Chứng khoán", "dec": "Theo dõi", "m": m("CTS", "v2026"),
   "r": {"news": "Kế hoạch lợi nhuận 2026 là 454 tỷ (−36,5%); doanh thu quý 1 −24%.", "risk": "Vẫn đạt chỉ số, nhưng nếu lợi nhuận tiếp tục giảm sẽ trượt ROE ở lần rà soát sau."},
   "src": [["Báo Pháp luật: CTS hạ kế hoạch 2026", "https://doanhnhan.baophapluat.vn/chung-khoan-vietinbank-cts-ha-chi-tieu-loi-nhuan-nam-2026-du-bao-vn-index-cham-1-775-diem.html"]]},
  {"t": "CTG", "sec": "Ngân hàng", "dec": "Giữ", "m": m("CTG", "v2026"),
   "r": {"news": "Lợi nhuận quý 1/2026 +63%, nợ xấu cải thiện."}, "src": [["Mekong ASEAN: CTG quý 1/2026", "https://mekongasean.vn/vietinbank-bao-lai-quy-12026-tang-vot-63-no-xau-cai-thien-54736.html"]]},
  {"t": "HPG", "sec": "Thép", "dec": "Giữ", "m": m("HPG", "v2026"),
   "r": {"news": "Lợi nhuận quý 1/2026 tăng mạnh (lợi nhuận quý +169% theo dữ liệu VNDirect); thuế chống bán phá giá 27,83% với thép cán nóng Trung Quốc từ 17/4/2026."}, "src": []},
  {"t": "ACB", "sec": "Ngân hàng", "dec": "Giữ", "m": m("ACB", "v2026"), "r": {"news": "Không có tin bất lợi; nợ xấu dưới 1%."}, "src": []},
  {"t": "MWG", "sec": "Bán lẻ", "dec": "Giữ", "m": m("MWG", "v2026"), "r": {"news": "ĐHCĐ 2026 đặt kế hoạch lãi kỷ lục 9.200 tỷ."},
   "src": [["Báo Pháp luật: ĐHCĐ MWG 2026", "https://doanhnhan.baophapluat.vn/dhdcd-the-gioi-di-dong-mwg-2026-muc-tieu-loi-nhuan-ky-luc-9-200-ty-bao-chi-3-000-ty-tra-co-tuc-va-tham-vong-ipo-bach-hoa-xanh.html"]]},
  {"t": "DGW", "sec": "Bán lẻ / phân phối", "dec": "Giữ", "m": m("DGW", "v2026"), "r": {"news": "Chuyển trọng tâm sang máy tính, thiết bị văn phòng sau khi giảm phụ thuộc Xiaomi."},
   "src": [["Người Quan Sát: DGW quý 1/2026", "https://nguoiquansat.vn/digiworld-sau-thoi-gan-voi-xiaomi-quy-i-2026-doi-truc-sang-may-tinh-thiet-bi-van-phong-288905.html"]]},
  {"t": "DCM", "sec": "Phân bón", "dec": "Giữ", "m": m("DCM", "v2026"),
   "r": {"news": "Lãi quý 1/2026 đạt 789 tỷ (+91%) nhờ giá urê tăng vọt sau xung đột Iran; nguồn khí được đảm bảo đến 2028.",
         "risk": "Một phần lãi đến từ hàng tồn kho giá rẻ mua cuối 2025; kế hoạch 2026 thận trọng (−39,7%)."},
   "src": [["NĐT: phân đạm quý 1/2026", "https://nhadautu.vn/nhom-phan-dam-bao-lai-quy-i-tang-manh-du-dia-quy-ii-con-rong-mo-d104663.html"]]},
  {"t": "NT2", "sec": "Điện", "dec": "Giữ", "m": m("NT2", "v2026"),
   "r": {"news": "Lãi quý 4/2025 +466%, quý 1/2026 +387%. Nguyên nhân là tài sản gần hết khấu hao, giúp giảm 500–600 tỷ chi phí mỗi năm, nên lợi nhuận này bền vững.",
         "risk": "Kế hoạch 2026 rất thận trọng (−62%); giá khí đầu vào tăng."},
   "src": [["NĐT: khoản lãi khủng của NT2", "https://nhadautu.vn/thay-gi-tu-khoan-lai-khung-cua-nt2-d102435.html"]]}]}

D3 = {"id": "d3", "short": "Mốc 2 · 30/11/2026", "t": "Mốc 2 · Tái cân bằng ngày 30/11/2026 (hiện tại)",
 "info": "Tin đến 28/11/2026 · giá 12/2023–11/2026 · BCTC quý 3/2026 · khách còn 12 tháng nên σ mục tiêu 10%",
 "macroTitle": "Kết quả năm đầu & bối cảnh hiện tại",
 "macro": [
  {"x": f"<b>Kết quả năm đầu:</b> 200 triệu còn {vn(fv['Portfolio (with 6-month review)'], '.1f')} triệu ({vn((fv['Portfolio (with 6-month review)']/200-1)*100, '+.1f')}%). Cùng kỳ VN-Index còn {vn(fv['VN-Index'], '.1f')} triệu (−2,2%) và ETF E1VFVN30 còn {vn(fv['E1VFVN30 ETF'], '.1f')} triệu. Nửa đầu năm thua vì giữ {vn(F0['w_complete']['RISK_FREE']*100, '.0f')}% tiền mặt khi thị trường tăng, và CTS giảm 20% (DCM tăng 17% bù một phần). Nửa sau thắng thị trường ({vn(S2['attribution']['H2']['Rp']*100, '.1f')}% so với {vn(S2['attribution']['H2']['Rb']*100, '.1f')}%), nhờ tỷ trọng tiền mặt cao và NT2 tăng 6%."},
  {"x": "<b>Tăng trưởng:</b> GDP 9 tháng 2026 +9,01% (quý 3 +9,95%), chưa đạt mục tiêu 10%.", "src": s("gdp26", "nso26")},
  {"x": "<b>Lạm phát và lãi suất tăng:</b> CPI 10 tháng 4,57% (tháng 10 +5,09%), vượt mục tiêu 4,5%, một phần do giá dầu. Lãi suất huy động tăng khoảng 1,15 điểm % so với cuối 2025, bắt đầu hạ nhiệt trong tháng 11.", "src": s("cpi26", "rate26")},
  {"x": "<b>Đầu tư công:</b> giải ngân 75,3% kế hoạch đến 12/11/2026 (một nguồn ghi 77,3% đến 19/11, chưa đối chiếu được). Kế hoạch trung hạn 2026–2030 là 8,22 triệu tỷ. Tuy vậy, đường sắt tốc độ cao mới giải ngân khoảng 2% và các nhà thầu niêm yết chưa có hợp đồng.", "src": s("pi26", "mid26")},
  {"x": "<b>Thuế Mỹ:</b> từ 24/7/2026, Mỹ áp thuế Section 301 (MFN +12,5%) thay cho thuế đối ứng đã bị tòa hủy; xuất khẩu 10 tháng vẫn +27,5%. <b>Mới nhất (25/11/2026):</b> USTR đề xuất áp thêm tới 35% (còn 20% nếu ký thỏa thuận), quyết định cuối dự kiến trong khoảng tháng 2 đến 11/3/2027. Đây là lý do tiếp tục tránh nhóm xuất khẩu và giữ tỷ trọng tiền mặt cao.", "src": s("s301")},
  {"x": "<b>Dầu:</b> xung đột Iran, Brent khoảng 92–96 USD giữa tháng 11, lợi nhuận lọc dầu và vận tải dầu tăng mạnh.", "src": s("oil26")},
  {"x": "<b>Tín dụng BĐS bị giới hạn</b>; nợ xấu toàn ngành ngân hàng +26,9% so với cuối 2025.", "src": s("re26", "bank26")},
  {"x": "<b>Thị trường:</b> VN-Index khoảng 1.630–1.700; khối ngoại bán ròng khoảng 122.000 tỷ từ đầu năm dù FTSE đã có hiệu lực 21/9/2026. Lợi nhuận ngành chứng khoán quý 3 giảm 42,9%.", "src": s("vni26", "fii26", "sec26")}],
 "sectors": [
  {"id": "steel", "n": "Thép & vật liệu", "dec": "Tăng tỷ trọng", "ev": sev("Steel & materials", "r2026"),
   "f": {"pol": "Đầu tư công vào cao điểm cuối năm; thuế chống bán phá giá thép cán nóng 27,83% từ 17/4/2026.", "news": "HPG lãi quý 3/2026 +106%.",
         "trend": "Giảm 17% trong 12 tháng: giá chưa theo kịp lợi nhuận.", "earn": "EPS trung vị +64%.", "val": "P/E 8,6, chỉ bằng 0,31 lần trung bình 5 năm.", "risk": "Nợ vay HPG khoảng 105.700 tỷ; Mexico áp thuế lên thép HPG."},
   "src": [["CafeF: HPG quý 3/2026", "https://cafef.vn/hoa-phat-lai-8265-ty-dong-tang-106-trong-quy-32026-188261029100153096.chn"]]},
  {"id": "retail", "n": "Bán lẻ", "dec": "Tăng tỷ trọng", "ev": sev("Retail", "r2026"),
   "f": {"pol": "Bán lẻ 10 tháng +13,5%; mùa mua sắm cuối năm và Tết 2027.", "news": "MWG vượt kế hoạch năm sau 9 tháng; FRT tăng gấp đôi nhờ Long Châu.",
         "trend": "Giảm 12% trong 12 tháng (PNJ kéo xuống).", "earn": "EPS trung vị +29%.", "val": "P/E 9,1.", "risk": "PNJ khủng hoảng (loại); năm 2027 khó tăng vì nền so sánh cao."}, "src": []},
  {"id": "oil", "n": "Dầu khí", "dec": "Tăng tỷ trọng", "ev": sev("Oil & gas", "r2026"),
   "f": {"pol": "Xung đột Iran giữ giá dầu cao.", "news": "BSR lãi 9 tháng gấp 11,6 lần; PVT lãi quý 3 +40% nhờ cước tàu tăng.",
         "trend": "Ngành duy nhất còn tăng trong 12 tháng (+13%).", "earn": "EPS trung vị +45%.", "val": "P/E 10,3, chỉ bằng 0,43 lần trung bình 5 năm.",
         "risk": "Lợi nhuận đang ở đỉnh chu kỳ; biên lọc dầu dự kiến giảm từ khoảng 32 xuống 23 USD/thùng năm 2027; EIA dự báo Brent dưới 90 USD vào quý 2/2027. <b>Ý kiến trái chiều:</b> BSC khuyên thận trọng với dầu khí và phân bón vì lợi nhuận ở đỉnh. Nhóm vẫn chọn vì P/E rất thấp (BSR 4,3) đã phản ánh phần lớn rủi ro, BSR có thêm động lực từ đấu giá thoái vốn Nhà nước trước 11/3/2027, và dầu khí phòng hộ rủi ro địa chính trị cho danh mục. Tỷ trọng giữ thấp. Nhóm có thể góp ý bỏ ngành này."},
   "src": [["24hMoney: BSR 9 tháng 2026", "https://24hmoney.vn/news/bsr-lai-hop-nhat-gan-25-000-ty-dong-sau-9-thang-c2a2855064.html"]]},
  {"id": "bank", "n": "Ngân hàng", "dec": "Trung lập", "ev": sev("Banks", "r2026"),
   "f": {"pol": "Tín dụng BĐS bị giới hạn; tín dụng chung khoảng 12% đến tháng 10.", "news": "Lợi nhuận ngành +21%, nhưng nợ xấu +26,9% và tỷ lệ CASA giảm.",
         "trend": "Giảm 11% trong 12 tháng.", "val": "P/E 7,1.", "risk": "Chỉ chọn ngân hàng nợ xấu thấp, ít dính BĐS."}, "src": s("bank26")},
  {"id": "power", "n": "Điện (mới, từ quét top 200)", "dec": "Tăng tỷ trọng", "ev": T2("Electricity", "r2026"),
   "f": {"pol": "Sản lượng điện 10 tháng 2026 +9,8%; EVN có lãi trở lại nhưng giảm giá bán lẻ 2% từ 01/11/2026.",
         "news": "NT2 lãi 9 tháng 2026 +57%, phần lớn bền vững nhờ hết khấu hao.", "risk": "El Nino làm thủy điện giảm (REE). POW loại vì than và lãi một lần. Chỉ chọn NT2: phòng thủ, phù hợp σ 10%."},
   "src": [["Báo Pháp luật: NT2 9 tháng 2026", "https://doanhnhan.baophapluat.vn/dien-luc-dau-khi-nhon-trach-2-nt2-bao-lai-9-thang-tang-manh-57-vuot-xa-ke-hoach-nam.html"]]},
  {"id": "fert", "n": "Phân bón, hóa chất, cao su", "dec": "Tránh", "ev": T2("Chemicals", "r2026"),
   "f": {"news": "Giá urê tăng vọt quý 1–2/2026 sau xung đột Iran, đến tháng 8 đã giảm 45–60% từ đỉnh. Lợi nhuận quý 3/2026 của DPM giảm 81%.",
         "risk": "Đỉnh chu kỳ: giá khí đầu vào giảm chậm hơn giá urê. DGC có cờ đỏ (chủ tịch bị khởi tố 17/3/2026). Lợi nhuận GVR, DPR dựa nhiều vào đền bù đất. Bán DCM."},
   "src": [["Tuổi Trẻ: khởi tố chủ tịch DGC", "https://tuoitre.vn/khoi-to-chu-tich-tap-doan-hoa-chat-duc-giang-dao-huu-huyen-va-13-nguoi-khac-20260317142243201.htm"]]},
  {"id": "food", "n": "Thực phẩm", "dec": "Trung lập", "ev": T2("Food Producers", "r2026"),
   "f": {"news": "VNM lãi 9 tháng 2026 +30,6%, cổ tức 25%. DBC lãi giảm 36% do giá heo. PAN lãi 2026 chủ yếu từ bán Bibica (một lần).",
         "risk": "VNM tốt nhưng đắt so với ngành (điểm định giá 1,43), trượt ngưỡng. Nhóm có thể cân nhắc VNM nếu muốn thêm mã phòng thủ."},
   "src": [["Tạp chí Công Thương: VNM quý 1/2026", "https://tapchicongthuong.vn/vinamilk-bao-lai-quy-i-2026-tang-55--so-voi-cung-ky--co-tuc-tien-mat-tiep-tuc-duy-tri-muc-cao-512333.htm"]]},
  {"id": "ins", "n": "Bảo hiểm", "dec": "Trung lập", "ev": T2("Nonlife Insurance", "r2026"),
   "f": {"news": "BVH hưởng lợi lãi tiền gửi cao (thu nhập lãi tiền gửi +43%).", "risk": "Khoảng một nửa mức tăng lợi nhuận quý 2/2026 của BVH đến từ hoàn nhập dự phòng lãi suất cam kết, có thể đảo chiều khi lãi suất giảm. BMI lãi giảm. BVH là phương án dự phòng nếu nhóm muốn thêm ngành."},
   "src": [["Elibook: BVH 2026", "https://elibook.vn/2026/09/20/bvh-lai-suat-chua-chiu-ha-nhiet-loi-nhuan-quy-2-bung-no-va-cua-thoai-von-nha-nuoc-he-mo/"]]},
  {"id": "sec", "n": "Chứng khoán", "dec": "Tránh", "ev": sev("Securities", "r2026"),
   "f": {"news": "Lợi nhuận ngành quý 3 −42,9%; VIX −90%, CTS −98%.", "trend": "Giảm 25% trong 12 tháng.", "risk": "Khối ngoại bán ròng dù đã được nâng hạng."}, "src": s("sec26", "fii26")},
  {"id": "cons", "n": "Xây dựng hạ tầng", "dec": "Tránh", "ev": sev("Construction", "r2026"),
   "f": {"news": "PC1: lãnh đạo bị khởi tố; VCG: lợi nhuận 9 tháng −73%; HHV: hoãn ghi nhận khoảng 9.400 tỷ chi phí lãi vay.",
         "risk": "Đầu tư công chưa chuyển thành lợi nhuận cho nhà thầu niêm yết."}, "src": []},
  {"id": "port", "n": "Cảng & logistics", "dec": "Trung lập", "ev": sev("Logistics & ports", "r2026"),
   "f": {"news": "GMD lãi 9 tháng có khoản bất thường 608 tỷ; HAH lãi quý 3 chưa nổi bật.", "risk": "Thuế Section 301 ảnh hưởng hàng xuất sang Mỹ; EPS trung vị −43%. Không chọn."}, "src": []},
  {"id": "it", "n": "Công nghệ thông tin", "dec": "Tránh", "ev": sev("IT", "r2026"),
   "f": {"news": "FPT giảm 46% từ đầu năm dù lãi kỷ lục: hợp đồng ký mới chậm, AI làm thay đổi ngành gia công phần mềm.", "risk": "Khối ngoại bán ròng gần 19.000 tỷ."}, "src": s("fpt26")},
  {"id": "re", "n": "Bất động sản", "dec": "Tránh", "ev": sev("Real estate", "r2026"),
   "f": {"pol": "Tín dụng BĐS bị giới hạn; IPS loại BĐS dân cư.", "trend": "Giảm 34% trong 12 tháng."}, "src": s("re26")},
  {"id": "exp", "n": "Xuất khẩu", "dec": "Tránh", "ev": sev("Exporters", "r2026"), "f": {"pol": "Thuế Section 301 12,5%.", "earn": "EPS trung vị −20%."}, "src": s("s301")}],
 "stockTitle": "Bước 3–4 · Danh mục đề xuất cho năm thứ hai của khách",
 "stockNote": f"Đường biên dùng giá 12/2023–11/2026. Danh mục rủi ro tối ưu: lợi nhuận kỳ vọng {vn(RN['tangency']['ret']*100, '.1f')}%, σ {vn(RN['tangency']['vol']*100, '.1f')}%, Sharpe {vn(RN['tangency']['sharpe'], '.2f')}. Khách cần tiền sau 12 tháng nên σ mục tiêu 10%: {vn(RN['y_risky']*100, '.1f')}% vốn vào cổ phiếu, lợi nhuận kỳ vọng {vn(RN['complete']['ret']*100, '.1f')}%. <b>Tỷ trọng:</b> {wtxt(RN['w_complete'])}. Chi phí giao dịch ước tính {vn(S2['rebalance_now_cost_pct'], '.2f')}% giá trị danh mục.",
 "stocks": [
  {"t": "HPG", "sec": "Thép", "dec": "Giữ", "m": m("HPG", "r2026"),
   "r": {"val": "P/E 6,1 so với trung bình 5 năm 26,3.", "qual": "ROE 19,5%.", "growth": "EPS +73%.",
         "news": "Lợi nhuận sau thuế quý 3/2026 đạt 8.265 tỷ (+106%); 9 tháng 23.746 tỷ, vượt kế hoạch năm.", "next": "Dung Quất 2 giai đoạn 2; thuế chống bán phá giá thép cán nóng.",
         "risk": "Nợ vay khoảng 105.700 tỷ (74% ngắn hạn), chi phí lãi vay quý 3 gấp 2,2 lần; Mexico áp thuế 285,5 USD/tấn."},
   "src": [["CafeF: HPG quý 3/2026", "https://cafef.vn/hoa-phat-lai-8265-ty-dong-tang-106-trong-quy-32026-188261029100153096.chn"], ["Người Quan Sát: nợ vay HPG", "https://nguoiquansat.vn/no-vay-cua-hoa-phat-hpg-vuot-100-000-ty-dong-325221.html"]]},
  {"t": "MWG", "sec": "Bán lẻ", "dec": "Giữ", "m": m("MWG", "r2026"),
   "r": {"val": "P/E 9,1 so với trung bình 5 năm 45,8.", "qual": "ROE 28,3%.", "growth": "EPS +93%.",
         "news": "Lợi nhuận 9 tháng 2026 đạt 9.634 tỷ, vượt kế hoạch cả năm; Điện Máy Xanh niêm yết HOSE ngày 06/8/2026; Bách Hóa Xanh có 4.267 cửa hàng.", "next": "Mùa Tết 2027.",
         "risk": "Lợi nhuận quý 3 dựa nhiều vào thu nhập tài chính; dòng tiền kinh doanh quý 3 âm 531 tỷ; nền so sánh 2027 cao."},
   "src": [["TTTC-TT: DMX niêm yết HOSE", "https://thitruongtaichinhtiente.vn/co-phieu-dmx-chinh-thuc-niem-yet-hose-von-hoa-dat-hon-101-000-ty-dong-84734.html"]]},
  {"t": "DGW", "sec": "Bán lẻ / phân phối", "dec": "Giữ", "m": m("DGW", "r2026"),
   "r": {"val": "P/E 8,7 so với trung bình 5 năm 17,7.", "qual": "ROE 26,5%.", "growth": "EPS +77%; lợi nhuận 9 tháng 789 tỷ (+101%).",
         "risk": "<b>Thận trọng:</b> biên lợi nhuận gộp giảm còn 8,4%, doanh thu tháng 10 −5%, D/E 1,4 lần, lỗ đầu tư chứng khoán. Vẫn chọn vì FRT (đánh giá ổn) có D/E 2,18, trượt vòng lọc, còn MSN đắt và lợi nhuận phụ thuộc giá vonfram."},
   "src": [["24hMoney: DGW", "https://24hmoney.vn/news/dgw-mo-san-choi-moi-voi-dau-nhon-shell-c1a2819791.html"]]},
  {"t": "BSR", "sec": "Dầu khí", "dec": "Thay mới", "m": m("BSR", "r2026"),
   "r": {"val": "P/E 4,3 so với trung bình 5 năm 15,5.", "qual": "ROE 38,9%.", "growth": "Lợi nhuận 9 tháng 24.901 tỷ, gấp 11,6 lần; biên lọc dầu 31,1 USD/thùng.",
         "next": "Nâng cấp, mở rộng nhà máy lọc dầu Dung Quất.", "risk": "<b>Thận trọng:</b> 2026 nhiều khả năng là năm đỉnh; biên lọc dầu có thể giảm khoảng 30% năm 2027."},
   "src": [["24hMoney: BSR 9 tháng 2026", "https://24hmoney.vn/news/bsr-lai-hop-nhat-gan-25-000-ty-dong-sau-9-thang-c2a2855064.html"], ["CafeF: BSR nâng kế hoạch", "https://cafef.vn/bsr-tang-manh-ke-hoach-loi-nhuan-nam-2026-len-gan-18600-ty-dong-188261108095036544.chn"]]},
  {"t": "PVT", "sec": "Dầu khí (vận tải)", "dec": "Thay mới", "m": m("PVT", "r2026"),
   "r": {"val": "P/E 6,4 so với trung bình 5 năm 8,9.", "qual": "ROE 12,7%.", "growth": "EPS +42%; lợi nhuận quý 3 +40% nhờ cước tàu tăng quanh eo biển Hormuz.",
         "next": "Mở rộng đội tàu.", "risk": "<b>Thận trọng:</b> cước tàu sẽ giảm nếu căng thẳng hạ nhiệt. Chọn vì GAS (ổn) có điểm định giá 1,21, vượt ngưỡng."},
   "src": [["Stockbiz: vận tải biển quý 2/2026", "https://stockbiz.vn/tin-tuc/van-tai-bien-quy-22026-nguoi-thang-lon-ke-hut-hoi/41387164"]]},
  {"t": "CTG", "sec": "Ngân hàng", "dec": "Giữ", "m": m("CTG", "r2026"),
   "r": {"val": "P/E 5,4 so với trung bình 5 năm 8,6.", "qual": "ROE 21,9%; nợ xấu 1,20% theo VNDirect (một nguồn báo chí ghi 2,89%, chưa đối chiếu được).",
         "growth": "Lợi nhuận trước thuế 9 tháng 2026 đạt 39.557 tỷ (+34%). EPS 12 tháng giảm vì số cổ phiếu tăng do chia cổ tức.", "next": "Phát hành riêng lẻ khoảng 6,5%.", "risk": "Pha loãng."},
   "src": [["VnBusiness: 3 ngân hàng quốc doanh", "https://vnbusiness.vn/so-gang-loi-nhuan-3-ngan-hang-quoc-doanh-sau-9-thang-luong-binh-quan-cham-644-trieu-dongthang.html"]]},
  {"t": "VCB", "sec": "Ngân hàng", "dec": "Thay mới", "m": m("VCB", "r2026"),
   "r": {"val": "P/E 9,9 so với trung bình 5 năm 14,9.", "qual": "ROE 17,4%; nợ xấu 0,71%, bao phủ nợ xấu 243%, tốt nhất ngành.", "growth": "EPS +18,7%.",
         "risk": "Định giá cao nhất ngành (điểm 1,01). Chọn thay ACB (nợ xấu tăng, bao phủ 91%), SHB, TPB (cho vay BĐS cao hoặc tăng 65%) và BID, MBB (nợ xấu tăng)."},
   "src": [["24hMoney: khối ngoại và VCB", "https://24hmoney.vn/news/nang-hang-roi-khoi-ngoai-van-xa-khong-thuong-tiec-c1a2855698.html"]]},
  {"t": "NT2", "sec": "Điện", "dec": "Giữ", "m": m("NT2", "r2026"),
   "r": {"val": "P/E 4,6 so với trung bình 5 năm 19,5.", "qual": "ROE 28,7%; lãi tiền gửi lớn.", "growth": "Lợi nhuận 9 tháng 2026 đạt 906 tỷ (+57%), bằng 211% kế hoạch; sản lượng quý 3 +47%.",
         "next": "Phụ lục 13 hợp đồng mua khí với PV GAS (chưa công bố điều khoản); sản lượng hợp đồng 2027.",
         "risk": "Giá khí đầu vào; nhà máy đã cũ. Vai trò: mã phòng thủ, tăng 6% trong nửa sau năm 2026 khi thị trường giảm 11%."},
   "src": [["Báo Pháp luật: NT2 9 tháng 2026", "https://doanhnhan.baophapluat.vn/dien-luc-dau-khi-nhon-trach-2-nt2-bao-lai-9-thang-tang-manh-57-vuot-xa-ke-hoach-nam.html"]]}],
 "out": [
  {"t": "PNJ", "why": "<b>Cờ đỏ:</b> vụ buôn lậu kim cương tại P-Lab (02/7/2026), trích lập 7.071 tỷ, dự báo lỗ khoảng 6.272 tỷ năm 2026; nhiều lãnh đạo từ nhiệm trong tháng 11; giá cổ phiếu thấp nhất từ 2016.",
   "src": [["Vietstock: lãnh đạo PNJ từ nhiệm", "https://vietstock.vn/2026/11/them-4-lanh-dao-pnj-xin-tu-nhiem-co-phieu-xuong-day-thap-ky-737-1517247.htm"], ["Tuổi Trẻ: PNJ giảm sàn", "https://tuoitre.vn/co-phieu-pnj-giam-kich-san-sau-thong-tin-lanh-dao-thua-nhan-kho-khan-tai-chinh-100261123153644513.htm"]]},
  {"t": "CTS (bán)", "why": "Lợi nhuận quý 3/2026 giảm 98%, ngành chứng khoán bị tránh.", "src": [["TTTC-TT: VBSE quý 3/2026", "https://thitruongtaichinhtiente.vn/chung-khoan-vbse-lai-gan-5-ty-dong-trong-quy-iii-2026-86436.html"]]},
  {"t": "ACB (bán)", "why": "Nợ xấu tăng hơn 40% trong quý 3, bao phủ nợ xấu giảm còn 91%, lợi nhuận chỉ +3–9%; VCB tốt hơn về chất lượng tài sản.", "src": [["VNBA: ACB 9 tháng 2026", "https://vnba.org.vn/vi/acb-dat-hon-16-600-ty-dong-loi-nhuan-truoc-thue-sau-9-thang--fitch-ratings-nang-xep-hang-len-bb-24042.htm"]]},
  {"t": "PC1, VCG", "why": "Lãnh đạo bị khởi tố hoặc bị bắt (5/2026 và 3/2026).", "src": [["Tuổi Trẻ: PC1", "https://tuoitre.vn/khoi-to-bat-tam-giam-chu-tich-tong-giam-doc-tap-doan-pc1-cung-nhieu-ca-nhan-khac-20260516220522039.htm"]]},
  {"t": "SHB, TPB", "why": "Điểm định lượng cao nhất ngành ngân hàng, nhưng SHB có 34% dư nợ là BĐS, còn TPB tăng cho vay BĐS 65% trong khi bị giới hạn. Đi ngược định hướng siết tín dụng BĐS.", "src": [["Vietbao: tỷ trọng cho vay BĐS", "https://vietbao.vn/nhung-ngan-hang-danh-ty-trong-lon-nhat-cho-vay-bat-dong-san-615537.html"]]},
  {"t": "STB", "why": "Nợ xấu 7,33%, bao phủ khoảng 49%, lợi nhuận 9 tháng −51%."},
  {"t": "FPT", "why": "Giảm 46% từ đầu năm; AI làm thay đổi ngành gia công phần mềm.", "src": s("fpt26")},
  {"t": "GAS, FRT", "why": "Tin tức tốt, nhưng trượt vòng lọc chỉ số: GAS có điểm định giá 1,21, FRT có D/E 2,18."},
  {"t": "DCM (bán)", "why": "Lợi nhuận 9 tháng 2026 kỷ lục (+49,6%) nhưng mang tính chu kỳ: giá urê giảm, giá khí đầu vào giảm chậm hơn, chi phí tài chính quý 3 tăng hơn 5 lần.",
   "src": [["Báo Pháp luật: DCM quý 3/2026", "https://doanhnhan.baophapluat.vn/phan-bon-ca-mau-dcm-doanh-thu-quy-iii-2026-tang-92-chi-phi-tai-chinh-tang-hon-5-lan.html"]]},
  {"t": "POW", "why": "Than chiếm 25–30% sản lượng (ESG); khoảng 2.800 tỷ lợi nhuận 9 tháng 2026 là khoản một lần; SSI dự báo lợi nhuận 2027 giảm 42%.",
   "src": [["CafeF: POW 9 tháng 2026", "https://cafef.vn/pv-power-pow-bao-lai-vuot-6-lan-ke-hoach-nam-chi-sau-9-thang-nho-dau-188261108101433278.chn"]]},
  {"t": "PAN, VRE, PVP", "why": "Đạt chỉ số nhưng ở mức thận trọng. PAN có lãi một lần từ bán Bibica. VRE gửi khoảng 25.800 tỷ tiền gửi dài hạn ở các bên liên quan và đối tác. PVP trùng rủi ro Hormuz với PVT.",
   "src": [["VnBusiness: PAN lãi đột biến", "https://vnbusiness.vn/lai-dot-bien-nho-ban-con-cung-pan-group-doi-mat-khoang-trong-tang-truong.html"]]}]}

# ---- attach recent news (06-11/2026) collected by the research agents; 2025 sources stay in "src"
REC = {}
for fn in ["recent_banks.json", "recent_retail_sec.json", "recent_industry.json", "recent_macro.json"]:
    pth = os.path.join(B, "research", fn)
    if os.path.exists(pth):
        try:
            for k, v in json.load(open(pth, encoding="utf-8")).items():
                if isinstance(v, list): REC.setdefault(k, []).extend(x for x in v if isinstance(x, dict) and x.get("fact"))
        except Exception as e:
            print("skip", fn, e)


def _key(d):
    try: dd, mm, yy = d.get("date", "").split("/"); return (int(yy), int(mm), int(dd))
    except Exception: return (0, 0, 0)


for k in REC: REC[k] = sorted(REC[k], key=_key, reverse=True)
SECKEY = {"bank": "_banks", "retail": "_retail", "sec": "_securities", "steel": "_steel", "oil": "_oil", "power": "_power"}
for D in (D1, D2, D3):
    for S in D.get("stocks", []):
        if S["t"] in REC: S["recent"] = REC[S["t"]]
    for S in D.get("sectors", []):
        if SECKEY.get(S["id"]) in REC: S["recent"] = REC[SECKEY[S["id"]]]
for D in (D1, D2):
    D["newsTitle"] = "Diễn biến sau mốc (06–11/2026)"; D["newsNote"] = "chỉ để đối chiếu, không dùng để ra quyết định tại mốc này"
D3["newsTitle"] = "Tin mới 06–11/2026"
MT = {"_growth": "Tăng trưởng", "_inflation_rates": "Lạm phát & lãi suất", "_fx": "Tỷ giá", "_credit_re": "Tín dụng & bất động sản",
      "_public_investment": "Đầu tư công", "_trade_us": "Thương mại & thuế Mỹ", "_oil_geopolitics": "Giá dầu & địa chính trị",
      "_market": "Thị trường chứng khoán", "_outlook2027": "Triển vọng 2027 của các công ty chứng khoán", "_policy": "Chính sách mới"}
D3["macroRecent"] = [{"t": "Tin mới 06–11/2026 · " + v, "items": REC[k]} for k, v in MT.items() if REC.get(k)]
print("recent:", {k: len(v) for k, v in REC.items()})

PICK = {"intro": "Tab này giải thích <b>vì sao chọn từng ngành và từng mã</b>, theo cách nhóm đề xuất: đọc tin tức → chọn ngành → lọc mã bằng chỉ số → đối chiếu lại tin tức của từng mã. Mốc thời gian theo quyết định của nhóm: lập danh mục 01/12/2025, rà soát 6 tháng 01/06/2026, tái cân bằng 30/11/2026. Ở mỗi mốc, chỉ dùng tin đã có tại thời điểm đó. Mỗi thẻ có ô <b>Nhóm góp ý</b>: chọn Đồng ý, Không đồng ý hoặc Cần research thêm, ghi thêm thông tin nếu có, rồi báo Claude đọc lại. Thành viên không có tài khoản thì dùng nút <b>Sao chép dạng văn bản</b> ở cuối tab 1, phần góp ý nằm ở mục 9.",
        "steps": steps, "dates": [D1, D2, D3]}
json.dump(PICK, open(os.path.join(B, "research", "pick_data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", sum(len(d.get("stocks", [])) for d in PICK["dates"]), "stocks,", sum(len(d.get("sectors", [])) for d in PICK["dates"]), "sectors")
