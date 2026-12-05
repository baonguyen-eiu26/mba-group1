# Dashboard danh mục BUS520 – Nhóm 01

Dashboard Streamlit tái hiện đúng mô hình trong Report và file Excel (BMP–NT2–MWG–HPG, vốn 200 triệu, 01/10–30/11/2026), và cho phép **chuyển kịch bản** để mọi chỉ số tự cập nhật.

## Cách chạy – bấm đúp là xong

1. Tải cả thư mục `BUS520_Group01_Dashboard` từ Google Drive về máy (chuột phải → Tải xuống, rồi giải nén) hoặc mở thẳng nếu máy có Google Drive for desktop.
2. **Windows:** bấm đúp `Chay_dashboard.bat`.
   **Mac:** chuột phải `Chay_dashboard.command` → Open (lần đầu macOS hỏi xác nhận). Nếu báo không có quyền chạy: mở Terminal, gõ `bash ` rồi kéo file vào cửa sổ Terminal và nhấn Enter.
3. Lần đầu file tự cài công cụ **uv** (của Astral, không cần quyền admin), uv tự tải Python 3.12 và các thư viện (1–3 phút, cần mạng). Máy **không cần cài Python trước**. Các lần sau mở ngay.
4. File tự tìm **cổng trống** trên máy (8501, 8502, …), chạy dashboard ở `http://127.0.0.1:<cổng>` và tự mở trình duyệt. Cửa sổ đen phải để mở trong lúc dùng; đóng nó là tắt dashboard.

Python và thư viện được uv lưu trong bộ nhớ đệm của máy, không nằm trong thư mục Drive của nhóm.

Chạy thủ công (nếu cần): `pip install -r requirements.txt` rồi `python run_dashboard.py`.

## Các chế độ (thanh bên)

| Chế độ | Dùng để |
|---|---|
| Bài nộp (gốc) | Xem đúng số liệu Report/Excel |
| Stress test: Base / Best / Worst | Theo đề bài và lời thầy: 2 biến đầu vào (giá nhựa PVC → E(r) BMP; σ tối đa khách chấp nhận), 3 nút Base/Best/Worst + thanh trượt; tab "Stress test" vẽ lại đường biên (so với Base), danh mục tối ưu và E(r) kỳ vọng; kết quả thực tế của danh mục đã đầu tư giữ nguyên. Biến và giá trị nằm trong `stress.json` |
| Biến cố: vợ sinh sớm, cần tiền trước hạn | Kéo **số tiền cần rút** và **ngày cần tiền**; tab "Xử lý biến cố" so sánh 4 cách xử lý (bán hết / bán đều / bán mã vượt tỷ trọng / lập quỹ dự phòng từ 02/11) trên mọi ngày có thể cần tiền và chọn phương án tối ưu (tài sản còn lại cao nhất ở trường hợp xấu nhất) |
| Tùy chỉnh | Tự kéo/nhập mọi thông số để thấy chỉ số thay đổi liên tục |
| Kịch bản khác | Các tình huống soạn sẵn trong `scenarios.json` |

## Các file

| File | Nội dung |
|---|---|
| `app.py` | Giao diện (thêm tab Stress test hoặc Xử lý biến cố theo chế độ; 5 tab chung: Tổng quan, Đường biên, Hiệu quả & đóng góp, So sánh kịch bản, Cách tính) |
| `model.py` | Mô hình: E(r), σ, β, CAPM, tối ưu đường biên, mô phỏng nắm giữ, chỉ số hiệu quả |
| `stress.json` | Biến và giá trị Base/Best/Worst của stress test, kèm nguồn (DEMO = chờ nhóm xác nhận) |
| `scenarios.json` | Danh sách kịch bản – **nhóm sửa/thêm ở đây** |
| `data/prices.csv` | Giá đóng cửa điều chỉnh (nghìn đồng) 05/09/2023–30/11/2026: BMP, NT2, MWG, HPG, DGW, PC1, VNINDEX, VN30 (cùng dữ liệu với sheet Prices) |

## Thêm kịch bản mới

Mở `scenarios.json` bằng Notepad/VS Code, chép một khối `{ ... }`, đổi `id`, `name`, `description` và **chỉ ghi các thông số khác bài nộp**. Lưu file rồi bấm **"Tải lại scenarios.json"** ở thanh bên.

Ví dụ – khách hàng rút 20 triệu ngày 16/11 (chi phí sinh con) và giảm σ tối đa:

```json
{
  "id": "rut_20tr",
  "name": "15. Rút 20 triệu ngày 16/11",
  "group": "Khách hàng",
  "description": "GIẢ ĐỊNH: rút 20 triệu cho chi phí sinh (nguồn: ...).",
  "cash_flows": [{"date": "2026-11-16", "amount": -20000000}],
  "sigma_max": 0.20
}
```

| Khoá | Ý nghĩa | Giá trị gốc |
|---|---|---|
| `stocks` | danh sách mã (trong BMP, NT2, MWG, HPG, DGW, PC1) | ["BMP","NT2","MWG","HPG"] |
| `target` | E(r) mục tiêu/năm | 0.15 |
| `sigma_max` | σ tối đa | 0.25 |
| `max_weight` | tỷ trọng tối đa mỗi mã | 0.40 |
| `ploss_max` | P(lỗ > 15%/năm) tối đa | 0.15 |
| `rf`, `mrp` | lãi suất phi rủi ro, phần bù rủi ro thị trường | 0.0455, 0.0372 |
| `er_method` | `hist` (lịch sử), `capm`, `blend` (50/50) | "hist" |
| `mu_shift` | cộng/trừ E(r) năm từng mã, ví dụ `{"BMP": -0.2}` | {} |
| `vol_mult` | nhân σ mọi mã | 1.0 |
| `corr_add` | đẩy tương quan về 1 (0 → 1) | 0.0 |
| `review_rule` | `gmv`, `target`, `none` | "gmv" |
| `price_shock` | cú sốc giá giả định `[{"ticker":"NT2","date":"2026-11-10","pct":-0.15}]` | [] |
| `capital` | vốn ban đầu (VND) | 200000000 |
| `cash_flows` | nộp (+) / rút (−) giữa kỳ `[{"date":"2026-11-02","amount":100000000}]` | [] |
| `liquidate_date` | ngày kết thúc đầu tư (bán toàn bộ) `"2026-11-30"` | null |
| `withdraw_mode` | khi rút tiền thì bán: `smart` (mã vượt tỷ trọng), `prorata` (đều các mã), `all` (bán hết) | prorata |
| `reserve` | quỹ dự phòng giữ tiền mặt từ lần review 02/11 (VND) | 0 |
| `client_event` | mô tả sự kiện (chỉ hiển thị) | |

Quy ước: thông số giả định ghi rõ **"GIẢ ĐỊNH"** trong `description`; thông số thật phải ghi nguồn. Ngày phải nằm trong 01/10–30/11/2026 (khoảng có dữ liệu).

Muốn thử nhanh mà không sửa file: chọn chế độ **Tùy chỉnh**, hoặc trong **Kịch bản khác** mở "Điều chỉnh thêm cho kịch bản này".

## Kiểm tra khớp với Excel

Kịch bản "0. Bài nộp (gốc)" phải cho: tỷ trọng 01/10 BMP 23,99% – NT2 34,93% – MWG 9,83% – HPG 31,25%; σ 21,29%; HPR +3,23%; giá trị 30/11 206.453.887 VND; Sharpe 1,05; Jensen 13,7%.
