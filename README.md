# BUS520 · Group Project · Nhóm 01

Kho này chứa thông tin, dữ liệu và phân tích cho bài tập nhóm BUS520: đóng vai nhà quản lý danh mục, tư vấn đầu tư 200 triệu VND cho một khách hàng.

> **Trạng thái (02/12/2026):** đã chuyển sang **cách làm mới theo hướng dẫn của thầy** (đầu tư 01/10/2026, đánh giá 30/11/2026). Cách làm cũ (lập danh mục 12/2025) vẫn giữ lại để nhóm so sánh. Phỏng vấn khách hàng do nhóm tự làm; báo cáo Word, dashboard và slide sẽ làm sau khi nhóm chốt.

## Đọc gì trước

| Mục đích | File |
|---|---|
| Flow làm bài theo hướng dẫn của thầy, so sánh với cách cũ | [docs/Flow_lam_bai_theo_huong_dan.md](docs/Flow_lam_bai_theo_huong_dan.md) |
| **Cách làm mới**: chọn ngành, chọn mã, danh mục, đánh giá | [intake/cach_lam_moi_offline.html](intake/cach_lam_moi_offline.html): tải về rồi mở bằng trình duyệt |
| Cách làm cũ (mốc 12/2025) để so sánh | [intake/group_intake_offline.html](intake/group_intake_offline.html), tab **4 · Chọn ngành & mã** |
| File Excel kiểu Week 5 để thầy kiểm tra cách tính | [excel/BUS520_Group01_DanhMuc_01-10-2026.xlsx](excel/BUS520_Group01_DanhMuc_01-10-2026.xlsx) |

Bản offline chỉ để xem; góp ý thì ghi trên trang chung của nhóm (link gửi trong nhóm).

## Cách làm mới (theo hướng dẫn của thầy)

| Mục | Nội dung |
|---|---|
| Thời gian | Đầu tư 01/10/2026 (giá đóng cửa), đánh giá 30/11/2026; mục tiêu của khách là 2 tháng |
| Dữ liệu ra quyết định | Giá 3 năm 10/2023–9/2026; BCTC quý 2/2026; tin tức năm 2026 đến 30/9/2026 (ưu tiên tháng 6–9; tin 2025 chỉ dùng khi thiếu) |
| Bước 2 · Ngành | Chỉ thị trường Việt Nam; quét top 200 mã HOSE theo vốn hóa ngày 30/9/2026, 22 ngành ICB; mỗi yếu tố vĩ mô dẫn tới một ngành hưởng lợi |
| Bước 3a · Mã | Chỉ số kế toán + P/E theo công thức P/E = chi trả × (1+g)/(k − g); mã bị định giá thấp khi mức tăng trưởng thị trường đang định giá thấp hơn mức công ty làm được (g = tỷ lệ giữ lại × ROE) và có dự án thật; loại mã có cờ đỏ; tối đa 5 mã |
| Bước 3b · Danh mục | 3.500 danh mục tỷ trọng ngẫu nhiên (như hàm RAND trong Excel), chọn danh mục có Sharpe cao nhất; không giới hạn tỷ trọng |
| Thông số | Rf = 4,55% (TPCP 15 năm, phiên đấu thầu thành công gần nhất tháng 8/2026); Rm − Rf = 3,9% (Damodaran, Country Risk Premium Việt Nam, 01/2026) |
| Bước 4 · Đánh giá | HPR, EAR = (1 + HPR)^(365/số ngày) − 1, Sharpe, Treynor, Jensen's alpha = EAR − [Rf + β_danh mục × 3,9%] (β tính trước 01/10), Information ratio; danh mục so với VN-Index; mỗi mã so với chỉ số nhóm của nó (VN30-Index cho mã VN30, VN-Index cho mã khác) |

**Kết quả hiện tại (chưa chốt):**

| Mã | Ngành | Yếu tố vĩ mô | Tỷ trọng |
|---|---|---|---|
| BSR | Dầu khí | Giá dầu tăng do xung đột Iran | 59,5% |
| CTG | Ngân hàng | Tín dụng tăng, BĐS bị giới hạn | 25,9% |
| MWG | Bán lẻ | Tiêu dùng tăng | 9,5% |
| NT2 | Điện | Nhu cầu điện tăng | 3,3% |
| HPG | Thép | Đầu tư công, thuế chống bán phá giá | 1,8% |

Từ 01/10 đến 30/11/2026: 200 triệu còn 171,5 triệu (−14,3%); VN-Index −5,5%, VN30-Index −6,8%. Sharpe −2,91; Treynor −94%; Jensen's alpha −69%; IR −1,59. Nguyên nhân chính là BSR giảm 24% khi giá dầu hạ. Phương án tham khảo giới hạn 35% mỗi mã nằm ở các file `*_cap35`.

## Cách làm cũ (giữ để so sánh)

Lập danh mục 01/12/2025, rà soát 01/06/2026, tái cân bằng 30/11/2026; chọn danh mục tiếp tuyến cộng tài sản phi rủi ro theo σ mục tiêu. File: `analysis/v2_*`, `analysis/news_*`, `research/config_final.json`, `scripts/pipeline2.py`, `scripts/make_pick_data.py`, và các ghi chú `research/*.md`.

## Cấu trúc thư mục

```
docs/       flow làm bài theo hướng dẫn của thầy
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
cd excel && uv run --no-project --with openpyxl --with pandas python build_excel.py
```

Đổi danh sách mã trong `research/config_oct2026.json` rồi chạy lại để xem đường biên và kết quả của danh mục khác.

## Lưu ý về dữ liệu

- Tin tức lấy từ báo chí tiếng Việt và báo cáo công ty chứng khoán, **chưa đối chiếu với BCTC gốc**; khi nguồn lệch nhau, ghi chú có nêu cả hai.
- Giá VNDirect đã điều chỉnh cổ tức. Lô lẻ được phép trên HOSE nên số cổ phiếu làm tròn theo từng cổ phiếu.
- Lợi nhuận kỳ vọng từ dữ liệu lịch sử 3 năm phản ánh đợt tăng giá dầu 2026 (BSR 47,8%/năm), nên danh mục Sharpe cao nhất dồn nhiều vào BSR.
