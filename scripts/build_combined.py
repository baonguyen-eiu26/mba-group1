"""Add the NEW approach (tab 5) and a files tab (tab 6) to the live OLD intake artifact HTML.
usage: build_combined.py <live_html> <pick_data_oct.json> <out_dir>
out_dir gets index.html plus files/ (served next to the page)."""
import sys, os, json, csv, shutil
src, data, outd = sys.argv[1:4]
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
h = open(src, encoding="utf-8").read()
P2 = json.load(open(data, encoding="utf-8"))


def rep(old, new, count=1):
    global h
    assert old in h, f"not found: {old[:70]}"
    h = h.replace(old, new, count)


# ---------------- files for tab 6
FD = os.path.join(outd, "files"); os.makedirs(FD, exist_ok=True)


def wcsv(name, header, rows):
    with open(os.path.join(FD, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


D1, D2 = P2["dates"][0], P2["dates"][1]
news = []
for s in D1["sectors"]:
    for x in s.get("recent", []): news.append(["Ngành", s["n"], x.get("date", ""), x.get("fact", ""), x.get("source", ""), x.get("url", "")])
for g in D1.get("macroRecent", []):
    for x in g["items"]: news.append(["Vĩ mô", g["t"].split("·")[-1].strip(), x.get("date", ""), x.get("fact", ""), x.get("source", ""), x.get("url", "")])
for s in D2["stocks"]:
    for x in s.get("recent", []): news.append(["Mã", s["t"], x.get("date", ""), x.get("fact", ""), x.get("source", ""), x.get("url", "")])
wcsv("tin_tuc_chon_nganh_2026.csv", ["Loại", "Ngành / chủ đề / mã", "Ngày", "Tin", "Nguồn", "Link"], news)
ML = [("w", "Tỷ trọng %"), ("pe", "P/E"), ("pe5", "P/E TB 5 năm"), ("pb", "P/B"), ("roe", "ROE %"), ("eps", "EPS YoY %"), ("npl", "Nợ xấu %"), ("de", "D/E"),
      ("liq", "GTGD tỷ/phiên"), ("beta", "β"), ("k", "k %"), ("gp", "g thị trường định giá %"), ("gs", "g bền vững %")]
wcsv("ma_chon_chi_so.csv", ["Mã", "Ngành"] + [l for _, l in ML], [[s["t"], s["sec"]] + ["" if s["m"].get(k) is None else s["m"].get(k) for k, _ in ML] for s in D2["stocks"]])
GH = "https://github.com/baonguyen-eiu26/mba-group1/raw/main/"  # .docx/.xlsx cannot be served by the artifact: download straight from GitHub
EXT = {"BUS520_Group01_Flow_SuonBaoCao.docx": ("BUS520_Group01_Flow_SuonBaoCao.docx", "docs/"),
       "BUS520_Group01_DanhMuc_01-10-2026.xlsx": ("excel/BUS520_Group01_DanhMuc_01-10-2026.xlsx", "excel/"),
       "BUS520_Group01_DanhMuc_01-10-2026_v2_NT2.xlsx": ("excel/BUS520_Group01_DanhMuc_01-10-2026_v2_NT2.xlsx", "excel/"),
       "BUS520_Group01_DanhMuc_01-10-2026_v1_BSR.xlsx": ("excel/BUS520_Group01_DanhMuc_01-10-2026_v1_BSR.xlsx", "excel/")}
COPY = [("BUS520_Group01_Flow_SuonBaoCao.pdf", "BUS520_Group01_Flow_SuonBaoCao.pdf"),
        ("analysis/top200_sectors_o2026.csv", "top200_nganh_30-09-2026.csv"),
        ("analysis/top200_screen_o2026.csv", "top200_ma_30-09-2026.csv"),
        ("analysis/pe_kg_o2026.csv", "phan_tich_PE_k-g_30-09-2026.csv"),
        ("analysis/oct_value_curves.csv", "gia_tri_danh_muc_01-10_30-11-2026.csv"),
        ("analysis/postmortem_stocks.csv", "hau_kiem_tung_ma_v3.csv"),
        ("analysis/postmortem_stocks_v2_NT2.csv", "hau_kiem_tung_ma_v2_NT2.csv"),
        ("analysis/postmortem_stocks_v1_BSR.csv", "hau_kiem_tung_ma_v1_BSR.csv"),
        ("analysis/oct_simulation.csv", "mo_phong_3500_danh_muc_v3.csv")]
for a, b in COPY: shutil.copyfile(os.path.join(B, a), os.path.join(FD, b))
S = json.load(open(os.path.join(B, "analysis/oct_summary.json")))
VC = json.load(open(os.path.join(B, "research/vn30_candidates_news.json"), encoding="utf-8"))
wcsv("ung_vien_vn30_thay_NT2.csv", ["Mã", "Kết luận", "Lý do"], [[t, VC[t]["verdict"], VC[t]["reason"]] for t in ("MSN", "SAB", "BID", "SHB", "VIB", "GVR", "FPT")])
perf = [["Danh mục (v3, so với " + S.get("port_bench", "VN-Index") + ")"] + [S["perf"]["Portfolio"].get(k) for k in ("HPR (%)", "EAR (%)", "Sharpe", "Treynor (%)", "Jensen alpha, lecturer (%)", "Information ratio", "Max drawdown (%)")]]
for n, v in S["benchmarks"].items(): perf.append([n] + [v.get(k) for k in ("HPR (%)", "EAR (%)", "Sharpe", "Treynor (%)")] + ["", "", v.get("Max drawdown (%)")])
for t, v in S["stocks"].items(): perf.append([f"{t} (so với {v['Benchmark']})", v["HPR (%)"], v["EAR (%)"], v["Sharpe"], v["Treynor (%)"], "", v["Information ratio"], v["Max drawdown (%)"]])
wcsv("danh_gia_hieu_qua_v3.csv", ["Đối tượng", "HPR %", "EAR %", "Sharpe", "Treynor %", "Jensen alpha %", "Information ratio", "Max drawdown %"],
     [[r[0]] + ["" if x in ("", None) else round(x, 3) for x in r[1:]] for r in perf])
FILES = [
 ("Tài liệu", [("BUS520_Group01_Flow_SuonBaoCao.docx", "File Word để nhóm trao đổi: flow làm bài, sườn báo cáo có hướng dẫn từng mục, bảng mã và chỉ số, bảng tin tức chọn ngành. Tải từ GitHub."),
   ("BUS520_Group01_Flow_SuonBaoCao.pdf", "Bản PDF của file Word trên, để xem nhanh.")]),
 ("File Excel (kiểu Week 5, để thầy kiểm tra cách tính)", [
   ("BUS520_Group01_DanhMuc_01-10-2026.xlsx", "Phiên bản 3 (hiện tại): VNM, HPG, MWG, MSN, CTG, đều thuộc VN30; benchmark VN30-Index; mỗi mã tối đa 40%. Sheet Hướng dẫn, Thống kê, Mô phỏng RAND, 3.500 danh mục cố định, Biểu đồ, Danh mục 01/10, Theo dõi."),
   ("BUS520_Group01_DanhMuc_01-10-2026_v2_NT2.xlsx", "Phiên bản 2 (có NT2 ngoài VN30, danh mục so với VN-Index), giữ để so sánh."),
   ("BUS520_Group01_DanhMuc_01-10-2026_v1_BSR.xlsx", "Phiên bản 1 (có BSR, không giới hạn tỷ trọng), giữ để so sánh.")]),
 ("Bước 2 · Chọn ngành", [
   ("tin_tuc_chon_nganh_2026.csv", "Tin năm 2026 đến 30/9 dùng để chọn ngành, chọn mã: theo ngành, theo chủ đề vĩ mô và theo mã; có ngày và link."),
   ("top200_nganh_30-09-2026.csv", "Điểm ngành từ quét top 200 mã HOSE ngày 30/9/2026 (đà giá, EPS, ROE, P/E so với lịch sử)."),
   ("top200_ma_30-09-2026.csv", "200 mã với P/E, P/B, ROE, tăng trưởng, D/E, nợ xấu, thanh khoản, đạt/không đạt bộ lọc chất lượng.")]),
 ("Bước 3 · Chọn mã và danh mục", [
   ("ma_chon_chi_so.csv", "5 mã được chọn với các chỉ số làm căn cứ và tỷ trọng."),
   ("ung_vien_vn30_thay_NT2.csv", "Các mã VN30 đạt bộ lọc có thể thay NT2 và kết luận: MSN chọn; SAB, BID, SHB, VIB, GVR, FPT loại (lý do)."),
   ("phan_tich_PE_k-g_30-09-2026.csv", "Phân tích P/E = chi trả × (1+g)/(k − g): β, k, g thị trường định giá, g bền vững, P/E trên lợi nhuận bình quân 3 năm."),
   ("mo_phong_3500_danh_muc_v3.csv", "Phiên bản 3 · 3.500 danh mục tỷ trọng ngẫu nhiên: tỷ trọng, lợi nhuận, σ, Sharpe, có nằm trong giới hạn 40% không.")]),
 ("Bước 4 · Đánh giá và hậu kiểm", [
   ("danh_gia_hieu_qua_v3.csv", "Phiên bản 3 · HPR, EAR, Sharpe, Treynor, Jensen's alpha, Information ratio của danh mục (so với VN30-Index), VN30-Index, VN-Index và từng mã."),
   ("gia_tri_danh_muc_01-10_30-11-2026.csv", "Giá trị danh mục, VN-Index, VN30-Index và từng mã theo ngày (gốc = 1)."),
   ("hau_kiem_tung_ma_v3.csv", "Tách lãi/lỗ từng mã: phần do thị trường và phần riêng của mã (phiên bản 3)."),
   ("hau_kiem_tung_ma_v2_NT2.csv", "Như trên, phiên bản 2 (có NT2)."),
   ("hau_kiem_tung_ma_v1_BSR.csv", "Như trên, phiên bản 1 (có BSR).")]),
]
def item(f, d):
    if f in EXT: return {"f": f, "d": d, "size": os.path.getsize(os.path.join(B, EXT[f][0])), "url": GH + EXT[f][1] + f}
    return {"f": f, "d": d, "size": os.path.getsize(os.path.join(FD, f))}
FL = [{"g": g, "items": [item(f, d) for f, d in items]} for g, items in FILES]

# ---------------- CSS
CSS = """
/* tab 6: files */
.fl-grp{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);overflow:hidden}
.fl-grp h2{margin:0;padding:12px 18px;font-size:1rem;border-bottom:1px solid var(--line)}
.fl-row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px 16px;padding:10px 18px;border-bottom:1px solid var(--line);align-items:center}
.fl-row:last-child{border-bottom:0}
.fl-name{font-family:var(--f-mono);font-size:.82rem;font-weight:500;overflow-wrap:anywhere}
.fl-desc{font-size:.85rem;color:var(--muted);max-width:80ch}
.fl-size{font-size:.75rem;color:var(--muted);font-variant-numeric:tabular-nums;margin-left:6px}
.fl-act{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.fl-msg{font-size:.78rem;color:var(--warn);grid-column:1/-1}
.fl-msg:empty{display:none}
.fv{background:var(--surface);border:1px solid var(--accent);border-radius:var(--r);overflow:hidden;scroll-margin-top:140px}
.fv-h{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;justify-content:space-between;padding:10px 18px;border-bottom:1px solid var(--line)}
.fv-h h2{margin:0;font-size:.95rem;font-family:var(--f-mono)}
.fv-h input{max-width:260px}
.fv-scroll{overflow:auto;max-height:70vh}
.fv table{border-collapse:collapse;font-size:.8rem;font-variant-numeric:tabular-nums;min-width:100%}
.fv th{position:sticky;top:0;background:var(--accent-soft);text-align:left;font-weight:600;padding:6px 10px;border-bottom:1px solid var(--line);white-space:nowrap;cursor:pointer}
.fv td{padding:5px 10px;border-bottom:1px solid var(--line);vertical-align:top;max-width:60ch}
.fv td.n{text-align:right;white-space:nowrap}
.fv td a{color:var(--accent)}
.fv-foot{padding:8px 18px;font-size:.78rem;color:var(--muted);display:flex;gap:10px;align-items:center}
@media (max-width:720px){.fl-row{grid-template-columns:minmax(0,1fr)}.fl-act{justify-content:flex-start}}
.tabs{flex-wrap:wrap}
"""
rep("@media (prefers-reduced-motion:reduce)", CSS + "@media (prefers-reduced-motion:reduce)")

# ---------------- tab buttons + panels
rep('aria-controls="view-pick">4 · Chọn ngành &amp; mã</button>',
    'aria-controls="view-pick">4 · Cách cũ: chọn ngành &amp; mã</button>\n'
    '      <button class="tab" role="tab" id="tab-new" aria-selected="false" aria-controls="view-new">5 · Cách làm mới (01/10/2026)</button>\n'
    '      <button class="tab" role="tab" id="tab-files" aria-selected="false" aria-controls="view-files">6 · Tài liệu &amp; file</button>')
flow2 = "".join(f"<li><b>{t}</b>{d}</li>" for t, d in P2["steps"])
panels = f'''  <div class="wrap" id="view-new" role="tabpanel" aria-labelledby="tab-new" hidden>
    <div class="notice"><b>Cách làm mới theo hướng dẫn của thầy:</b> khách đầu tư 2 năm từ 01/10/2026, đánh giá hiệu quả bằng kết quả 2 tháng (01/10–30/11/2026), tối đa 5 mã, mỗi mã tối đa 40%, chọn danh mục Sharpe cao nhất trong 3.500 danh mục ngẫu nhiên. So sánh với cách cũ ở tab 4 (lập danh mục 12/2025). Góp ý ở tab này lưu chung với các tab khác.</div>
    <div class="notice">{P2["intro"]}</div>
    <ol class="pk-flow">{flow2}</ol>
    <div id="pickSecs2"></div>
  </div>
  <div class="wrap" id="view-files" role="tabpanel" aria-labelledby="tab-files" hidden>
    <div class="notice">Các file của cách làm mới. Bấm <b>Xem</b> để mở bảng ngay trên trang (lọc được, bấm tiêu đề cột để sắp xếp), <b>Tải</b> để lưu về máy. File Word và Excel tải thẳng từ GitHub của nhóm (nút <b>Tải từ GitHub</b>). Bản đầy đủ có cả script và dữ liệu giá nằm trên GitHub của nhóm.</div>
    <section class="fv" id="fv" hidden>
      <div class="fv-h"><h2 id="fvName"></h2><input type="text" id="fvFilter" placeholder="Lọc dòng…" aria-label="Lọc dòng"><button class="btn sm" type="button" id="fvClose">Đóng</button></div>
      <div class="fv-scroll"><table id="fvTable"></table></div>
      <div class="fv-foot" id="fvFoot"></div>
    </section>
    <div id="fileSecs" style="display:flex;flex-direction:column;gap:16px"></div>
  </div>
</main>'''
rep("</main>", panels)

# ---------------- data + feedback fields for the new tab
P2js = json.dumps(P2, ensure_ascii=False).replace("</", "<\\/")
FLjs = json.dumps(FL, ensure_ascii=False).replace("</", "<\\/")
rep("(function(){const add=", f"const PICK2={P2js};\nconst FILES={FLjs};\n(function(){{const add=")
rep('add("fb_general","Góp ý chung")})();',
    'for(const D of PICK2.dates){(D.sectors||[]).forEach(S=>add(`fb_${D.id}_s_${S.id}`,`Cách mới · ${D.short} · ngành ${S.n}`));(D.stocks||[]).forEach(S=>add(`fb_${D.id}_${S.t}`,`Cách mới · ${D.short} · ${S.t}`))}\n'
    ' add("fb_general","Góp ý chung");add("fb_general_new","Cách mới · góp ý chung")})();')
rep('{id:"s9",t:"9. Góp ý về lựa chọn ngành & mã (tab 4)"', '{id:"s9",t:"9. Góp ý về lựa chọn ngành & mã (tab 4 và 5)"')
rep('function buildPick(){\n  const host=$("#pickSecs");', 'function buildPick(PICK,hostSel,gk){\n  const host=$(hostSel);')
rep('const g=el("section",{class:"pk-date",id:"pk-general"}', 'const g=el("section",{class:"pk-date",id:"pk-general-"+gk}')
rep('g.append(fbBlock("fb_general","toàn bộ lựa chọn"));', 'g.append(fbBlock(gk,"toàn bộ lựa chọn"));')
rep("buildPick();refreshProgress();", 'buildPick(PICK,"#pickSecs","fb_general");buildPick(PICK2,"#pickSecs2","fb_general_new");buildFiles();refreshProgress();')

# ---------------- tabs
rep('pick:["#view-pick","#tab-pick","#chon-ma"]};', 'pick:["#view-pick","#tab-pick","#chon-ma"],new:["#view-new","#tab-new","#cach-moi"],files:["#view-files","#tab-files","#tai-lieu"]};')
rep('location.hash==="#chon-ma"?"pick":"form";', 'location.hash==="#chon-ma"?"pick":location.hash==="#cach-moi"?"new":location.hash==="#tai-lieu"?"files":"form";')
rep('$("#tab-pick").addEventListener("click",()=>setTab("pick"));',
    '$("#tab-pick").addEventListener("click",()=>setTab("pick"));\n$("#tab-new").addEventListener("click",()=>setTab("new"));\n$("#tab-files").addEventListener("click",()=>setTab("files"));')

# ---------------- files tab JS
JS = r"""
/* ---------- tab 6: files (served next to the page under files/) ---------- */
const fmtSize=b=>b>=1048576?(b/1048576).toFixed(1).replace(".",",")+" MB":Math.max(1,Math.round(b/1024))+" KB";
function parseCSV(t){t=t.replace(/^﻿/,"");const rows=[];let row=[],f="",q=false;
  for(let i=0;i<t.length;i++){const c=t[i];
    if(q){if(c==='"'){if(t[i+1]==='"'){f+='"';i++}else q=false}else f+=c}
    else if(c==='"')q=true;else if(c===","){row.push(f);f=""}else if(c==="\n"){row.push(f.replace(/\r$/,""));rows.push(row);row=[];f=""}else f+=c}
  if(f||row.length){row.push(f.replace(/\r$/,""));rows.push(row)}return rows}
async function getBlob(name){const r=await fetch("files/"+encodeURIComponent(name));if(!r.ok)throw new Error("HTTP "+r.status);return r.blob()}
async function saveFile(name,msg){
  msg.textContent="";
  try{const dl=await claude.use("downloads");const blob=await getBlob(name);
    if(dl){await dl.save({filename:name,data:blob});return}
    const a=el("a",{href:URL.createObjectURL(blob),download:name});document.body.append(a);a.click();a.remove();
  }catch(e){const c=e&&e.code;if(c==="declined")return;
    msg.textContent=c==="rate_limited"?"Đang có một hộp thoại lưu file, thử lại sau vài giây.":c==="host_unavailable"?"Ứng dụng này không lưu được file; mở trang trên trình duyệt máy tính.":"Không tải được file ("+(c||e.message||e)+"). Có thể lấy bản trên GitHub của nhóm."}
}
const FV={head:[],rows:[],sort:-1,asc:true,limit:300};
function renderFV(){
  const qv=$("#fvFilter").value.trim().toLowerCase();
  let rows=qv?FV.rows.filter(r=>r.some(c=>c.toLowerCase().includes(qv))):FV.rows.slice();
  if(FV.sort>=0){const k=FV.sort,num=rows.every(r=>r[k]===""||!isNaN(+r[k]));
    rows.sort((a,b)=>{const x=a[k],y=b[k];const d=num?((x===""?-Infinity:+x)-(y===""?-Infinity:+y)):x.localeCompare(y,"vi");return FV.asc?d:-d})}
  const tb=$("#fvTable");tb.textContent="";
  const tr=el("tr");FV.head.forEach((hd,i)=>{const th=el("th",{text:hd+(FV.sort===i?(FV.asc?" ▲":" ▼"):"")});th.addEventListener("click",()=>{FV.asc=FV.sort===i?!FV.asc:true;FV.sort=i;renderFV()});tr.append(th)});
  const thead=el("thead");thead.append(tr);tb.append(thead);
  const body=el("tbody");
  for(const r of rows.slice(0,FV.limit)){const row=el("tr");
    r.forEach(c=>{const isN=c!==""&&!isNaN(+c);const td=el("td",{class:isN?"n":""});
      if(/^https:\/\//.test(c))td.append(el("a",{href:c,target:"_blank",rel:"noopener",text:"link"}));
      else td.textContent=isN&&c.includes(".")&&c.split(".")[1].length>3?(+c).toFixed(3):c;row.append(td)});body.append(row)}
  tb.append(body);
  const foot=$("#fvFoot");foot.textContent=`${Math.min(rows.length,FV.limit)} / ${rows.length} dòng`+(qv?` (lọc từ ${FV.rows.length})`:"");
  if(rows.length>FV.limit){const b=el("button",{class:"btn sm",type:"button",text:"Hiện thêm 300 dòng"});b.addEventListener("click",()=>{FV.limit+=300;renderFV()});foot.append(b)}
}
async function viewFile(name,msg){
  msg.textContent="Đang mở…";
  try{const rows=parseCSV(await (await getBlob(name)).text()).filter(r=>r.length>1||r[0]!=="");
    FV.head=rows[0]||[];FV.rows=rows.slice(1);FV.sort=-1;FV.asc=true;FV.limit=300;msg.textContent="";
    $("#fvName").textContent=name;$("#fvFilter").value="";$("#fv").hidden=false;renderFV();$("#fv").scrollIntoView({behavior:"smooth",block:"start"});
  }catch(e){msg.textContent="Không mở được file ("+(e.message||e)+")."}
}
function buildFiles(){
  const host=$("#fileSecs");
  for(const G of FILES){const sec=el("section",{class:"fl-grp"},el("h2",{text:G.g}));
    for(const f of G.items){const msg=el("div",{class:"fl-msg"});const act=el("div",{class:"fl-act"});
      if(/\.csv$/i.test(f.f)){const v=el("button",{class:"btn sm",type:"button",text:"Xem"});v.addEventListener("click",()=>viewFile(f.f,msg));act.append(v)}
      if(f.url&&/^https:\/\//.test(f.url))act.append(el("a",{class:"btn sm",href:f.url,target:"_blank",rel:"noopener",text:"Tải từ GitHub",style:"text-decoration:none"}));
      else{const d=el("button",{class:"btn sm",type:"button",text:"Tải"});d.addEventListener("click",()=>saveFile(f.f,msg));act.append(d)}
      const info=el("div",{},el("div",{},el("span",{class:"fl-name",text:f.f}),el("span",{class:"fl-size",text:fmtSize(f.size)})),el("div",{class:"fl-desc",text:f.d}));
      sec.append(el("div",{class:"fl-row"},info,act,msg))}
    host.append(sec)}
  $("#fvFilter").addEventListener("input",()=>{FV.limit=300;renderFV()});
  $("#fvClose").addEventListener("click",()=>{$("#fv").hidden=true});
}
"""
rep("/* ---------- tabs ---------- */", JS + "\n/* ---------- tabs ---------- */")
open(os.path.join(outd, "index.html"), "w", encoding="utf-8").write(h)
print("ok", len(h), "files", sum(len(g["items"]) for g in FL))
