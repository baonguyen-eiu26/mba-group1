"""Insert tab 4 (sector & stock selection with feedback fields) into the live intake artifact HTML.
usage: build_artifact.py <live_html> <pick_data.json> <out_html>"""
import sys, json, re
src, data, dst = sys.argv[1:4]
h = open(src, encoding="utf-8").read()
PICK = json.load(open(data, encoding="utf-8"))
JS = open(__file__.replace("build_artifact.py", "pick_tab.js"), encoding="utf-8").read()

def rep(old, new, count=1):
    global h
    assert h.count(old) >= 1, f"not found: {old[:60]}"
    h = h.replace(old, new, count)

CSS = """
/* tab 4: selection */
.pk-nav{position:sticky;top:118px;z-index:3;display:flex;flex-wrap:wrap;gap:6px;padding:8px 0;background:var(--bg)}
.pk-nav a{font-size:.82rem;font-weight:600;color:var(--accent);background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:3px 12px;text-decoration:none}
.pk-nav a:hover{border-color:var(--accent)}
.pk-flow{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px;margin:0;padding:0;list-style:none;counter-reset:st}
.pk-flow li{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:10px 12px;font-size:.86rem;counter-increment:st}
.pk-flow li::before{content:counter(st);display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;background:var(--accent);color:var(--surface);font-size:.72rem;font-weight:700;margin-right:6px}
.pk-flow b{display:block;margin:4px 0 2px}
.pk-date{display:flex;flex-direction:column;gap:12px;scroll-margin-top:170px}
.pk-dh{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:baseline;justify-content:space-between;border-bottom:2px solid var(--accent);padding-bottom:6px}
.pk-dh h2{margin:0;font-size:1.15rem}
.pk-h3{margin:6px 0 0;font-size:.98rem}
.pk-note{margin:0;font-size:.86rem;color:var(--muted);max-width:90ch}
.pk-macro,.pk-out{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:12px 16px}
.pk-macro h3,.pk-out h3{margin:0 0 6px;font-size:.95rem}
.pk-macro ul,.pk-out ul{margin:0;padding-left:18px;display:flex;flex-direction:column;gap:6px;font-size:.88rem}
.pk-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px}
.pk-card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:12px 14px;display:flex;flex-direction:column;gap:8px;min-width:0}
.pk-card header{display:flex;justify-content:space-between;gap:8px;align-items:baseline}
.pk-card h4{margin:0;font-size:1rem}
.pk-sec{font-weight:400;color:var(--muted);font-size:.85rem}
.pk-dec{flex:none;font-size:.72rem;font-weight:700;border-radius:10px;padding:1px 9px;border:1px solid}
.d-ow{color:var(--ok);border-color:var(--ok);background:var(--accent-soft)}
.d-n{color:var(--muted);border-color:var(--line)}
.d-av{color:var(--warn);border-color:var(--warn);background:var(--warn-soft)}
.pk-chips{display:flex;flex-wrap:wrap;gap:4px}
.pk-chip{font-family:var(--f-mono);font-size:.72rem;background:var(--bg);border-radius:4px;padding:1px 6px;font-variant-numeric:tabular-nums}
.pk-chip i{font-style:normal;color:var(--muted);font-family:var(--f-body)}
.pk-dl{display:grid;grid-template-columns:92px minmax(0,1fr);gap:4px 10px;margin:0;font-size:.85rem}
.pk-dl dt{font-size:.68rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);font-weight:600;padding-top:3px}
.pk-dl dd{margin:0}
.pk-src{font-size:.74rem;color:var(--muted)}
.pk-src a{color:var(--accent)}
.pk-news{font-size:.82rem;border-top:1px solid var(--line);padding-top:6px}
.pk-news summary{cursor:pointer;color:var(--accent)}
.pk-news summary b{color:var(--accent)}
.pk-news ul{margin:6px 0 0;padding-left:16px;display:flex;flex-direction:column;gap:5px}
.pk-date-t{font-family:var(--f-mono);font-size:.72rem;color:var(--muted);margin-right:4px}
.pk-news a{color:var(--accent);font-size:.74rem}
.pk-fb{border-top:1px dashed var(--line);padding-top:8px;display:flex;flex-direction:column;gap:4px}
.pk-fbh{display:flex;gap:6px;align-items:center;font-size:.8rem}
.pk-fbh .dot{margin-top:0}
.pk-fb textarea{min-height:44px;font-size:.85rem}
.pk-fb select{font-size:.85rem;padding:5px 8px}
@media (max-width:720px){.pk-grid{grid-template-columns:minmax(0,1fr)}.pk-nav{top:150px}}
"""
rep("@media (max-width:720px){\n  .row{", CSS + "@media (max-width:720px){\n  .row{")
rep('aria-controls="view-iv">3 · Câu hỏi phỏng vấn</button>',
    'aria-controls="view-iv">3 · Câu hỏi phỏng vấn</button>\n      <button class="tab" role="tab" id="tab-pick" aria-selected="false" aria-controls="view-pick">4 · Chọn ngành &amp; mã</button>')
flow = "".join(f"<li><b>{t}</b>{d}</li>" for t, d in PICK["steps"])
panel = f'''  <div class="wrap" id="view-pick" role="tabpanel" aria-labelledby="tab-pick" hidden>
    <div class="notice">{PICK["intro"]}</div>
    <ol class="pk-flow">{flow}</ol>
    <div id="pickSecs"></div>
  </div>
</main>'''
rep("</main>", panel)
# feedback fields live in hidden section s9 so the existing save/sync/export logic handles them
rep(' {id:"s8",t:"8. Chốt lại sau góp ý của Claude (vòng 1)"',
    ' {id:"s9",t:"9. Góp ý về lựa chọn ngành & mã (tab 4)",src:"",note:"",pick:true},\n {id:"s8",t:"8. Chốt lại sau góp ý của Claude (vòng 1)"')
rep("const FIXED_NOTE=", "const PICK=" + json.dumps(PICK, ensure_ascii=False) + ";\n" +
    """(function(){const add=(k,l)=>{F.push({s:"s9",k:k+"_v",l:l+": ý kiến",ty:"select",o:FBO_LIST});F.push({s:"s9",k:k+"_n",l:l+": ghi chú",ty:"textarea"})};
 for(const D of PICK.dates){(D.sectors||[]).forEach(S=>add(`fb_${D.id}_s_${S.id}`,`${D.short} · ngành ${S.n}`));(D.stocks||[]).forEach(S=>add(`fb_${D.id}_${S.t}`,`${D.short} · ${S.t}`))}
 add("fb_general","Góp ý chung")})();
const FIXED_NOTE=""")
rep("const SECTIONS=[", 'const FBO_LIST=["Đồng ý","Không đồng ý","Cần research thêm"];\nconst SECTIONS=[')
rep("  for(const S of SECTIONS){\n    const sec=el(\"section\",{class:\"sec\",id:\"f-\"+S.id});",
    "  for(const S of SECTIONS){if(S.pick)continue;\n    const sec=el(\"section\",{class:\"sec\",id:\"f-\"+S.id});")
rep("  for(const S of SECTIONS){\n    const g=el(\"div\",{class:\"g-sec\"},el(\"h2\",{text:S.t}));",
    "  for(const S of SECTIONS){if(S.pick)continue;\n    const g=el(\"div\",{class:\"g-sec\"},el(\"h2\",{text:S.t}));")
# progress counts tab-1 fields only
rep("  let n=0;for(const f of F){const on=filled(vals[f.k]);dots[f.k].classList.toggle(\"on\",on);if(on)n++}\n  $(\"#progTxt\").textContent=`${n}/${F.length} ô đã điền`;$(\"#progBar\").style.width=(100*n/F.length)+\"%\";",
    "  let n=0,N=0;for(const f of F){const on=filled(vals[f.k]);if(dots[f.k])dots[f.k].classList.toggle(\"on\",on);if(f.s===\"s9\")continue;N++;if(on)n++}\n  $(\"#progTxt\").textContent=`${n}/${N} ô đã điền`;$(\"#progBar\").style.width=(100*n/N)+\"%\";")
# export: only filled feedback lines
rep("    for(const f of F.filter(x=>x.s===S.id)){const v=vals[f.k];out.push(",
    "    for(const f of F.filter(x=>x.s===S.id)){const v=vals[f.k];if(S.pick&&!filled(v))continue;out.push(")
# tabs
rep('iv:["#view-iv","#tab-iv","#phong-van"]};', 'iv:["#view-iv","#tab-iv","#phong-van"],pick:["#view-pick","#tab-pick","#chon-ma"]};')
rep('const tabFromHash=()=>location.hash==="#huong-dan"?"guide":location.hash==="#phong-van"?"iv":"form";',
    'const tabFromHash=()=>location.hash==="#huong-dan"?"guide":location.hash==="#phong-van"?"iv":location.hash==="#chon-ma"?"pick":"form";')
rep('$("#tab-iv").addEventListener("click",()=>setTab("iv"));', '$("#tab-iv").addEventListener("click",()=>setTab("iv"));\n$("#tab-pick").addEventListener("click",()=>setTab("pick"));')
rep("/* ---------- tabs ---------- */", JS + "\n/* ---------- tabs ---------- */")
rep("buildForm();buildGuide();buildInterview();refreshProgress();", "buildForm();buildGuide();buildInterview();buildPick();refreshProgress();")
open(dst, "w", encoding="utf-8").write(h)
print("ok", len(h))
