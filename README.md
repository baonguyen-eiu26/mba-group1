# BUS520 · Group Project · Nhóm 01

Kho này chứa thông tin, dữ liệu và kết quả phân tích cho bài tập nhóm BUS520: đóng vai nhà quản lý danh mục, tư vấn đầu tư 200 triệu VND cho một khách hàng (cặp vợ chồng 32 tuổi, thời hạn 2 năm, khoản tiền dành cho chi phí sinh con).

> **Trạng thái (02/12/2026): đang thu thập thông tin, nhóm CHƯA chốt ngành và mã.** Các danh mục dưới đây là đề xuất để nhóm thảo luận. Báo cáo Word, dashboard và slide sẽ làm sau khi nhóm chốt.

## Đọc gì trước

| Mục đích | File |
|---|---|
| Xem toàn bộ lý do chọn ngành, chọn mã, kèm nguồn và tin mới | [intake/group_intake_offline.html](intake/group_intake_offline.html): tải về rồi mở bằng trình duyệt, vào tab **4 · Chọn ngành & mã**. Bản offline chỉ để xem; góp ý thì ghi trên trang chung của nhóm. |
| Ghi chú tin tức theo ngành, từng mã, ở 3 mốc thời gian | [research/](research/) |
| Kết quả lọc mã, đường biên hiệu quả, hiệu quả danh mục | [analysis/](analysis/) |

## Khung thời gian đang dùng

| Mốc | Ngày | Dữ liệu được dùng |
|---|---|---|
| Lập danh mục | 01/12/2025 | Giá 12/2022–11/2025, BCTC quý 3/2025, **chỉ tin có trước 28/11/2025**, σ mục tiêu 15% |
| Rà soát IPS 6 tháng | 01/06/2026 | BCTC quý 1/2026, tin đến 29/5/2026 |
| Đánh giá | đến 27/11/2026 | Sharpe, Treynor, Jensen, Information Ratio, phân tích Brinson so với VN-Index |
| Tái cân bằng (hiện tại) | 30/11/2026 | Giá 12/2023–11/2026, BCTC quý 3/2026, tin đến 28/11/2026, σ mục tiêu 10% (khách còn 12 tháng) |

Rf = lợi suất TPCP 15 năm 4,5219% (như Week 5). Benchmark: VN-Index. Ràng buộc IPS: mỗi mã 5–25%, mỗi ngành ≤ 40%, không bán khống, không vay. ESG: loại rượu bia, thuốc lá, cờ bạc, than, BĐS dân cư.

## Quy trình chọn mã

1. **Đọc tin tức và vĩ mô** tại đúng ngày ra quyết định.
2. **Chọn ngành:** quét top 200 mã HOSE theo 22 ngành ICB (đà tăng giá, tăng trưởng EPS, P/E so với lịch sử, ROE), rồi đối chiếu với tin tức.
3. **Lọc mã bằng chỉ số (Week 6):** EPS > 0, ROE ≥ 10%, giá trị giao dịch ≥ 10 tỷ/phiên, nợ xấu ≤ 3% (ngân hàng), D/E ≤ 1,5. Điểm định giá tương đối là trung bình P/E, P/B, P/S, P/CF so với trung vị ngành và với trung bình 5 năm của chính mã đó; dưới 1,15 mới đạt.
4. **Đối chiếu tin tức từng mã:** có **cờ đỏ** (pháp lý, lãi bất thường một lần, làm đẹp lợi nhuận) thì loại; mã ở mức **thận trọng** chỉ chọn khi trong ngành không đủ mã ở mức **ổn**.
5. **Đường biên Markowitz như Week 5**, rồi chọn điểm trên CML theo σ mục tiêu của khách.

## Đề xuất hiện tại (chưa chốt)

| Mốc | Danh mục | Ghi chú |
|---|---|---|
| 01/12/2025 | CTG, ACB, CTS, HPG, MWG, DGW, DCM, NT2 + 41% tài sản phi rủi ro | Loại PNJ, STB, SSB, VIX, VCG vì cờ đỏ |
| 01/06/2026 | Giữ nguyên | Không mã nào trượt vòng lọc hay có cờ đỏ mới |
| 30/11/2026 | HPG, MWG, DGW, BSR, PVT, CTG, VCB, NT2 + 57% tài sản phi rủi ro | Bán ACB, CTS, DCM. Dầu khí (BSR, PVT) có ý kiến trái chiều, cần nhóm quyết định |

Kết quả từ 01/12/2025 đến 27/11/2026: 200 triệu còn 189,4 triệu (−5,3%); VN-Index −2,2%; ETF E1VFVN30 −6,6%. Nửa đầu năm thua thị trường do giữ nhiều tiền mặt; nửa sau thắng (−4,0% so với −11,2%).

## Cấu trúc thư mục

```
research/   ghi chú tin tức (.md) và tin mới 06–11/2026 (recent_*.json, mỗi tin có ngày và link)
            pick_data.json: nội dung tab 4; config_final.json: danh sách mã đang dùng để chạy mô hình
analysis/   news_screen_*      lọc mã trong ngành ở 3 mốc (f2025 = 11/2025, v2026 = 5/2026, r2026 = 11/2026)
            news_sector_*      số liệu ngành; top200_*  quét top 200 mã HOSE theo ngành ICB
            v2_*               đường biên, Monte Carlo, tỷ trọng, hiệu quả, Brinson (khung thời gian hiện tại)
            step2_country_*    bảng chấm điểm quốc gia (Week 2, Class 4)
data/       giá (VNDirect dchart), chỉ số tài chính theo thời điểm (VNDirect finfo),
            vĩ mô (World Bank), ETF quốc gia (Yahoo Finance)
scripts/    mã Python để tải dữ liệu và chạy lại toàn bộ phân tích
intake/     bản offline của trang nhập liệu của nhóm
```

## Chạy lại phân tích

Cần [uv](https://docs.astral.sh/uv/). Chạy từ thư mục gốc của repo:

```
uv run --no-project --with pandas --with scipy python scripts/pipeline2.py research/config_final.json
uv run --no-project --with pandas python scripts/scan_top200.py 2026-11-27 2026-09-30 r2026
uv run --no-project --with pandas --with scipy python scripts/step3_news_screen.py 2026-11-27 2026-09-30 r2026 "Steel & materials:2;Retail:2;Oil & gas:2;Banks:2" PNJ,FPT
```

Đổi danh sách mã trong `research/config_final.json` rồi chạy lại `pipeline2.py` để xem đường biên và hiệu quả của danh mục khác.

## Lưu ý về dữ liệu

- Tin tức lấy từ báo chí tiếng Việt và báo cáo công ty chứng khoán, **chưa đối chiếu với BCTC gốc**. Khi nguồn lệch nhau, ghi chú có nêu cả hai.
- Giá VNDirect đã điều chỉnh cổ tức, còn VN-Index là chỉ số giá, nên lợi nhuận danh mục được lợi một chút khi so sánh.
- Bỏ qua thuế cổ tức 5%; chi phí giao dịch tính 0,15% mỗi chiều, cộng 0,1% thuế khi bán.
- Lợi nhuận kỳ vọng từ dữ liệu lịch sử 3 năm thường quá lạc quan; chỉ dùng để dựng đường biên.
