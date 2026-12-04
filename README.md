# BUS520 · Group Project · Nhóm 01

Kho này chứa thông tin, dữ liệu và phân tích cho bài tập nhóm BUS520: đóng vai nhà quản lý danh mục, tư vấn đầu tư 200 triệu VND cho một khách hàng.

> **Trạng thái (02/12/2026):** đã chuyển sang **cách làm mới theo hướng dẫn của thầy** (khách đầu tư 2 năm từ 01/10/2026, đánh giá hiệu quả bằng kết quả 2 tháng đến 30/11/2026). Cách làm cũ (lập danh mục 12/2025) vẫn giữ lại để nhóm so sánh. Phỏng vấn khách hàng do nhóm tự làm; báo cáo Word, dashboard và slide sẽ làm sau khi nhóm chốt.

## Đọc gì trước

| Mục đích | File |
|---|---|
| **File Word để nhóm trao đổi**: flow làm bài, sườn báo cáo có hướng dẫn từng mục, bảng các mã và chỉ số, bảng tin tức chọn ngành | [docs/BUS520_Group01_Flow_SuonBaoCao.docx](docs/BUS520_Group01_Flow_SuonBaoCao.docx) |
| Flow làm bài theo hướng dẫn của thầy, so sánh với cách cũ | [docs/Flow_lam_bai_theo_huong_dan.md](docs/Flow_lam_bai_theo_huong_dan.md) |
| **Cách làm mới**: chọn ngành, chọn mã, danh mục, đánh giá | [intake/cach_lam_moi_offline.html](intake/cach_lam_moi_offline.html): tải về rồi mở bằng trình duyệt |
| Cách làm cũ (mốc 12/2025) để so sánh | [intake/group_intake_offline.html](intake/group_intake_offline.html), tab **4 · Chọn ngành & mã** |
| File Excel kiểu Week 5 để thầy kiểm tra cách tính | [excel/BUS520_Group01_DanhMuc_01-10-2026.xlsx](excel/BUS520_Group01_DanhMuc_01-10-2026.xlsx) (phiên bản 2); phiên bản 1 có BSR: `excel/*_v1_BSR.xlsx` |

Bản offline chỉ để xem; góp ý thì ghi trên trang chung của nhóm (link gửi trong nhóm).

## Cách làm mới (theo hướng dẫn của thầy)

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

## Cách làm cũ (giữ để so sánh)

Lập danh mục 01/12/2025, rà soát 01/06/2026, tái cân bằng 30/11/2026; chọn danh mục tiếp tuyến cộng tài sản phi rủi ro theo σ mục tiêu. File: `analysis/v2_*`, `analysis/news_*`, `research/config_final.json`, `scripts/pipeline2.py`, `scripts/make_pick_data.py`, và các ghi chú `research/*.md`.

## Cấu trúc thư mục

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

## Chạy lại cách làm mới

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

## Lưu ý về dữ liệu

- Tin tức lấy từ báo chí tiếng Việt và báo cáo công ty chứng khoán, **chưa đối chiếu với BCTC gốc**; khi nguồn lệch nhau, ghi chú có nêu cả hai.
- Giá VNDirect đã điều chỉnh cổ tức. Lô lẻ được phép trên HOSE nên số cổ phiếu làm tròn theo từng cổ phiếu.
- Danh mục Sharpe cao nhất dựa trên lợi nhuận lịch sử 3 năm nên dễ dồn tỷ trọng vào một mã (phiên bản 1 không giới hạn: BSR 59,5%). Nhóm đặt giới hạn **mỗi mã tối đa 40%** (ô MaxW trong sheet Inputs của file Excel); nên so sánh thêm với danh mục chia đều khi thuyết trình.
