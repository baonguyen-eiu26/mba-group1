"""Standalone page for the NEW approach (lecturer timeline 01/10-30/11/2026): same tab-4 renderer and feedback fields,
tabs 1-3 hidden, opens on the selection tab. usage: build_new_artifact.py <built_html_with_pick_oct> <out_html>"""
import sys
src, dst = sys.argv[1:3]
h = open(src, encoding="utf-8").read()
def rep(a, b):
    global h
    assert a in h, a[:60]; h = h.replace(a, b, 1)
rep("<title>BUS520 Group Project Intake</title>", "<title>BUS520 Nhóm 01 · Cách làm mới (đầu tư 2 năm, đánh giá 01/10–30/11/2026)</title>")
rep("<h1>BUS520 Group Project Intake</h1>", "<h1>BUS520 Nhóm 01 · Cách làm mới theo hướng dẫn của thầy</h1>")
rep('<div class="sub">Nhóm 01 · thông tin đầu vào cho báo cáo, dashboard và slide. Bấm vào tên một ô để xem hướng dẫn.</div>',
    '<div class="sub">Khách đầu tư 2 năm từ 01/10/2026 · đánh giá hiệu quả bằng kết quả 2 tháng (đến 30/11/2026) · 5 mã · 3.500 danh mục ngẫu nhiên · so sánh với trang cũ (lập danh mục 12/2025).</div>')
# hide intake tabs and progress; keep the save button and status message
rep("</style>\n\n<header>", "#tab-form,#tab-guide,#tab-iv,#progTxt,.bar{display:none!important}\n</style>\n\n<header>")
rep('const tabFromHash=()=>location.hash==="#huong-dan"?"guide":location.hash==="#phong-van"?"iv":location.hash==="#chon-ma"?"pick":"form";',
    'const tabFromHash=()=>"pick";')
rep('function setTab(which){\n  if(!TABS[which])which="form";', 'function setTab(which){\n  which="pick";')
open(dst, "w", encoding="utf-8").write(h); print("ok", len(h))
