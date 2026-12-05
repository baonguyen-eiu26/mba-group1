# BUS520 · Group Project · Nhóm 01

Kho này chứa dữ liệu, mô hình và dashboard cho bài tập nhóm BUS520: đóng vai nhà quản lý danh mục, tư vấn đầu tư 200 triệu VND cho một cặp vợ chồng 32 tuổi trong 2 năm (01/10/2026 – 9/2028), đánh giá kết quả 01/10 – 30/11/2026.

> **Trạng thái (05/12/2026): BẢN CUỐI** – danh mục **BMP – NT2 – MWG – HPG**. Report, IPS và Excel bản cuối nằm trên Google Drive của nhóm (Report và IPS có tên, mã số sinh viên nên không đưa lên kho công khai này). Slide PowerPoint làm sau.

## Đọc gì trước

| Mục đích | File |
|---|---|
| **Hướng dẫn tóm tắt cho nhóm** (đi từ input → IPS → từng bước → kết quả; bảng chỉ số và ý nghĩa; hỏi–đáp; dashboard; xử lý biến cố) | [final/BUS520_Group01_Huong_dan_tom_tat.docx](final/BUS520_Group01_Huong_dan_tom_tat.docx) |
| **Dashboard Streamlit** (có chế độ *Stress test Base / Best / Worst*): bấm đúp `Chay_dashboard.bat` (Windows) hoặc `Chay_dashboard.command` (Mac), tự cài và tự mở ở cổng trống | [dashboard/](dashboard/) – xem [dashboard/README.md](dashboard/README.md) |
| **File sườn kịch bản stress test** (nhóm điền giá trị Base/Best/Worst và nguồn, xác nhận các giá trị DEMO) | [final/BUS520_Group01_Suon_kich_ban.docx](final/BUS520_Group01_Suon_kich_ban.docx) |
| File Excel mô hình bản cuối (định dạng của nhóm, ô thêm mới tô vàng) | [final/BUS520_Group01_Portfolio_Model_Final.xlsx](final/BUS520_Group01_Portfolio_Model_Final.xlsx) |
| Hình trong Report | [final/fig/](final/fig/) |

## Bản cuối: cách làm và kết quả

| Bước | Nội dung |
|---|---|
| 1 · IPS | Mục tiêu 15%/năm; σ < 25%; P(lỗ > 15% trong 1 năm) ≤ 15%; 100% cổ phiếu HOSE, 0–40%/mã, 4 mã ở 3–4 ngành; loại trừ thuốc lá, cờ bạc, than, BĐS nhà ở; Rf 4,55% (TPCP 15 năm, đấu thầu 8/2026); Rm − Rf 3,72% (Damodaran 7/2026) |
| 2 · Ngành | 4 yếu tố vĩ mô (đầu tư công, tiêu dùng, sản xuất công nghiệp – điện, xuất khẩu – FDI) → thép & VLXD, bán lẻ, điện, cảng; bảng điểm 13 ngành |
| 3 · Mã và danh mục | 52 mã → 12 đạt chất lượng (EPS > 0, ROE ≥ 10%, nợ/vốn ≤ 1,5, GTGD ≥ 9 tỷ/ngày) → 6 mã định giá thấp (P = E/k + PVGO) → 9 tổ hợp → chọn tổ hợp σ thấp nhất tại E(r) = 15%. E(r) = (1 + trung bình ngày)^252 − 1, 3 năm đến 30/09/2026 |
| 4 · Review và đánh giá | 02/11: vợ mang thai sớm → chuyển về danh mục phương sai nhỏ nhất (GMV), dữ liệu đến 30/10; mô phỏng cổ phiếu nguyên, phí 0,15%, thuế bán 0,1% |

| | BMP | NT2 | MWG | HPG | E(r) | σ | P(lỗ>15%) |
|---|---|---|---|---|---|---|---|
| Lập 01/10 | 24,0% | 34,9% | 9,8% | 31,2% | 15,0% | 21,3% | 7,9% |
| Review 02/11 (GMV) | 21,2% | 36,3% | 9,8% | 32,7% | 20,1% | 20,6% | 4,4% |

| 01/10 → 30/11/2026 | HPR | EAR | Sharpe | Treynor | Jensen α | IR | MDD |
|---|---|---|---|---|---|---|---|
| **Danh mục** (200 tr → 206,45 tr) | +3,23% | 21,3% | 1,05 | 29,0% | +13,7% | 3,46 | −4,0% |
| Không review | +3,29% | 21,8% | 1,08 | 29,9% | +14,1% | 3,50 | −4,0% |
| VN-Index / VN30 | −5,53% / −6,83% | | −2,01 / −2,42 | | | | −8,1% / −9,3% |

### Bổ sung 05/12/2026 (chiều)

- **Stress test Base / Best / Worst** trong dashboard (`dashboard/stress.json`): biến thị trường *giá nhựa PVC → E(r) BMP* (Worst −8,9 điểm % theo lợi nhuận quý 3/2026 của BMP) và biến khách hàng *σ tối đa* (Worst 20%, DEMO). Đường biên và danh mục tối ưu vẽ lại; HPR, Sharpe, Treynor, Jensen, IR của danh mục đã đầu tư giữ nguyên.
- **Bước 2:** bảng hiệu quả thị trường khu vực và ngành Việt Nam đến 30/09/2026 (`scripts/step2_market_perf.py`, `analysis/step2_*_2026.csv`, `final/fig/fig0_market_perf.png`).
- Thống nhất **2.000 danh mục Monte Carlo** (Excel, Report, hình, dashboard); IPS/Report ghi rõ **ESG: sàng lọc loại trừ**.

### Chạy lại bản cuối

Cần [uv](https://docs.astral.sh/uv/). Từ thư mục gốc của repo:

```
uv run --no-project --with pandas --with numpy --with scipy python scripts/v4_portfolio.py
uv run --no-project --with python-docx --with pandas --with numpy --with scipy python scripts/build_guide.py
```

`dashboard/model.py` tính lại toàn bộ mô hình (khớp Excel từng đồng ở kịch bản gốc). Các script `build_final_report.py`, `build_final_ips.py` cần file template của nhóm (trên Drive, không có trong repo).

## Lưu trữ: các phiên bản trước

### Phiên bản VN30 (02–04/12/2026, không chọn)

| Mục | Nội dung |
|---|---|
| Thời gian | Khách có kế hoạch đầu tư **2 năm** từ 01/10/2026 (giá đóng cửa); **kết quả 2 tháng đến 30/11/2026 dùng để đánh giá hiệu quả**, sau đó khuyến nghị giữ hay điều chỉnh cho 22 tháng còn lại |
| Dữ liệu ra quyết định | Giá 3 năm 10/2023–9/2026; BCTC quý 2/2026; tin tức năm 2026 đến 30/9/2026 (ưu tiên tháng 6–9; tin 2025 chỉ dùng khi thiếu) |
| Bước 2 · Ngành | Chỉ thị trường Việt Nam; quét top 200 mã HOSE theo vốn hóa ngày 30/9/2026, 22 ngành ICB; mỗi yếu tố vĩ mô dẫn tới một ngành hưởng lợi |
| Bước 3a · Mã | Chỉ số kế toán + P/E theo công thức P/E = chi trả × (1+g)/(k − g); mã bị định giá thấp khi mức tăng trưởng thị trường đang định giá thấp hơn mức công ty làm được (g = tỷ lệ giữ lại × ROE) và có dự án thật; loại mã có cờ đỏ; tối đa 5 mã |
| Bước 3b · Danh mục | 3.500 danh mục tỷ trọng ngẫu nhiên (như hàm RAND trong Excel), chọn danh mục có Sharpe cao nhất với **mỗi mã tối đa 40%** |
| Thông số | Rf = 4,55% (TPCP 15 năm, phiên đấu thầu thành công gần nhất tháng 8/2026); Rm − Rf = 3,9% (Damodaran, Country Risk Premium Việt Nam, 01/2026) |
| Bước 4 · Đánh giá | HPR, EAR = (1 + HPR)^(365/số ngày) − 1, Sharpe, Treynor, Jensen's alpha = EAR − [Rf + β_danh mục × 3,9%] (β tính trước 01/10), Information ratio; **một benchmark duy nhất VN30-Index** (khách yêu cầu mọi mã thuộc VN30) cho danh mục và từng mã; VN-Index chỉ để tham khảo |

**Kết quả hiện tại, phiên bản 3 (chưa chốt):** khách muốn mọi mã thuộc VN30 để dùng một benchmark, nên NT2 (không thuộc VN30) được thay bằng **MSN**. Ứng viên VN30 khác đều bị loại: SAB (thuế tiêu thụ đặc biệt với bia tăng từ 2027, siết xử phạt nồng độ cồn), BID/VIB/SHB (chất lượng tài sản, pha loãng), GVR (lợi nhuận một lần, Nhà nước thoái vốn), FPT (ngành CNTT đã tránh); xem `research/vn30_candidates_news.json` và `research/msn_tungsten_2026.json`. Tỷ trọng được tính lại bằng 3.500 danh mục ngẫu nhiên (seed 520); thử 50 seed khác: MSN trung bình 3% (0–10,5%).

Trước đó, sau hậu kiểm, nhóm bổ sung **tiêu chí đỉnh chu kỳ** (chỉ dùng thông tin có trước 01/10/2026): P/E tính trên lợi nhuận bình quân 3 năm phải thấp hơn trung bình 5 năm, và tránh ngành có lợi nhuận phụ thuộc giá hàng hóa đang ở đỉnh. Ngành dầu khí bị loại; ngành thay thế theo quy tắc là thực phẩm (VNM).

| Mã | Ngành | Yếu tố vĩ mô | Tỷ trọng |
|---|---|---|---|
| CTG | Ngân hàng | Tín dụng tăng, BĐS bị giới hạn | 38,7% |
| MWG | Bán lẻ | Tiêu dùng tăng | 33,6% |
| HPG | Thép | Đầu tư công, thuế chống bán phá giá | 17,6% |
| VNM | Thực phẩm | Lạm phát, lãi suất tăng, thị trường biến động → phòng thủ | 6,8% |
| MSN | Thực phẩm, bán lẻ | Tiêu dùng nội địa tăng (Masan Consumer, WinCommerce) | 3,3% |

| Phương án | 01/10 → 30/11/2026 | Sharpe | IR |
|---|---|---|---|
| **Phiên bản 3** (danh mục trên, mỗi mã ≤ 40%; IR so với VN30-Index) | 200 triệu → 197,1 triệu (−1,4%) | −0,74 | 3,10 |
| Phiên bản 2 (có NT2 thay MSN; IR so với VN-Index) | 200 triệu → 198,2 triệu (−0,9%) | −0,57 | 1,93 |
| Phiên bản 1 (có BSR 59,5%) | 200 triệu → 171,5 triệu (−14,3%) | −2,91 | −1,59 |
| Phiên bản 1 chia đều 5 mã | −3,1% | | |
| VN30-Index (benchmark) / VN-Index | −6,8% / −5,5% | −2,42 / −2,01 | |

**Hậu kiểm** (`analysis/postmortem_*`, `research/postmortem_news.json`): tách lãi/lỗ từng mã thành phần do thị trường (β × chỉ số nhóm) và phần riêng của mã. 4/5 mã của phiên bản 1 có phần riêng dương; BSR −20,4%. Phần lớn nguyên nhân đã có trước 01/10: giá mục tiêu của Vietcap thấp hơn giá mua, dự báo lợi nhuận 2027 giảm, biên lọc dầu thu hẹp, cổ phiếu đã tăng nóng, Nhà nước sắp thoái vốn. Danh sách loại thông tin cần kiểm tra thêm nằm trong trang cách làm mới (Bước 4b). Phiên bản 1 giữ ở các file `*_v1_BSR`, phiên bản 2 ở `*_v2_NT2`. Jensen's alpha phiên bản 3 = EAR − [4,55% + 1,05 × 3,9%] = −17,1% (β danh mục so với VN30-Index).

### Cách làm cũ, mốc 12/2025

Lập danh mục 01/12/2025, rà soát 01/06/2026, tái cân bằng 30/11/2026; chọn danh mục tiếp tuyến cộng tài sản phi rủi ro theo σ mục tiêu. File: `analysis/v2_*`, `analysis/news_*`, `research/config_final.json`, `scripts/pipeline2.py`, `scripts/make_pick_data.py`, và các ghi chú `research/*.md`.

### Cấu trúc thư mục cũ

```
docs/       flow làm bài theo hướng dẫn của thầy; file Word flow + sườn báo cáo + bảng mã + bảng tin
excel/      file Excel kiểu Week 5 (Hướng dẫn, Thống kê, Mô phỏng RAND, 3.500 danh mục cố định, Biểu đồ,
            Danh mục 01/10, Theo dõi 01/10–30/11); build_excel.py dựng lại, verify_excel.py đối chiếu với Python
research/   tin tức theo ngành (.md); tin 2026 có ngày và link (recent_*.json, macro_jun_sep2026.json);
            dự án và cờ đỏ từng mã đến 30/9/2026 (projects_oct2026.json); thông số Rf, Damodaran, VN30 (inputs_oct2026.json)
analysis/   cách mới: top200_*_o2026, pe_kg_o2026 (phân tích P/E), oct_* (mô phỏng, danh mục, đánh giá)
            cách cũ: v2_*, news_*, top200_*_f2025/v2026/r2026; bảng chấm điểm quốc gia step2_country_*
data/       giá (VNDirect), chỉ số tài chính theo thời điểm (VNDirect finfo), vĩ mô (World Bank), ETF quốc gia (Yahoo)
scripts/    mã Python tải dữ liệu và chạy lại phân tích
intake/     bản offline của hai trang (cách mới và cách cũ)
```

### Chạy lại phiên bản VN30

Cần [uv](https://docs.astral.sh/uv/). Chạy từ thư mục gốc của repo:

```
uv run --no-project --with requests --with pandas python scripts/fetch_oct2026.py .
uv run --no-project --with pandas python scripts/scan_top200.py 2026-09-30 2026-06-30 o2026
uv run --no-project --with pandas python scripts/pe_kg.py 2026-09-30 2026-06-30 o2026 0.0455 0.039
uv run --no-project --with pandas --with scipy python scripts/oct2026_portfolio.py research/config_oct2026.json
cd excel && uv run --no-project --with openpyxl --with pandas python build_excel.py && cd ..
uv run --no-project --with pandas --with python-docx python scripts/make_word_flow.py docs/BUS520_Group01_Flow_SuonBaoCao.docx
```

Đổi danh sách mã trong `research/config_oct2026.json` rồi chạy lại để xem đường biên và kết quả của danh mục khác.

### Lưu ý về dữ liệu

- Tin tức lấy từ báo chí tiếng Việt và báo cáo công ty chứng khoán, **chưa đối chiếu với BCTC gốc**; khi nguồn lệch nhau, ghi chú có nêu cả hai.
- Giá VNDirect đã điều chỉnh cổ tức. Lô lẻ được phép trên HOSE nên số cổ phiếu làm tròn theo từng cổ phiếu.
- Danh mục Sharpe cao nhất dựa trên lợi nhuận lịch sử 3 năm nên dễ dồn tỷ trọng vào một mã (phiên bản 1 không giới hạn: BSR 59,5%). Nhóm đặt giới hạn **mỗi mã tối đa 40%** (ô MaxW trong sheet Inputs của file Excel); nên so sánh thêm với danh mục chia đều khi thuyết trình.
