#!/bin/bash
# BUS520 Nhóm 01 – bấm đúp để mở dashboard (macOS). Lần đầu mất 1–3 phút để tự cài Python và thư viện.
cd "$(dirname "$0")" || exit 1
export PYTHONDONTWRITEBYTECODE=1
UV="$(command -v uv || true)"
[ -z "$UV" ] && [ -x "$HOME/.local/bin/uv" ] && UV="$HOME/.local/bin/uv"
if [ -z "$UV" ]; then
  echo "Đang cài công cụ uv (Astral) để tự cài Python và thư viện..."
  curl -LsSf https://astral.sh/uv/install.sh | sh || { read -r -p "Lỗi cài uv. Enter để đóng"; exit 1; }
  UV="$HOME/.local/bin/uv"
fi
echo "Đang chuẩn bị và khởi động dashboard, trình duyệt sẽ tự mở..."
"$UV" run --no-project --python 3.12 --with-requirements requirements.txt python run_dashboard.py || read -r -p "Có lỗi. Chụp màn hình gửi nhóm. Enter để đóng"
