/* ---------- tab 4: sector & stock selection (data in PICK, injected by build_artifact.py) ---------- */
const FBO=["Đồng ý","Không đồng ý","Cần research thêm"];
const DEC_CLS={"Tăng tỷ trọng":"d-ow","Trung lập":"d-n","Tránh":"d-av","Chọn":"d-ow","Giữ":"d-ow","Thay mới":"d-ow","Bán":"d-av","Loại":"d-av","Theo dõi":"d-n"};
function srcLinks(a){if(!a||!a.length)return null;const w=el("div",{class:"pk-src"},document.createTextNode("Nguồn: "));
  a.forEach(([t,u],i)=>{if(i)w.append(document.createTextNode(" · "));w.append(el("a",{href:u,target:"_blank",rel:"noopener",text:t}))});return w}
function fbBlock(k,label){
  const box=el("div",{class:"pk-fb"});
  const dot=el("span",{class:"dot"});dots[k+"_v"]=dot;dots[k+"_n"]=el("span");
  const sel=el("select",{id:"in-"+k+"_v","aria-label":"Ý kiến của nhóm về "+label});sel.append(el("option",{value:"",text:"— ý kiến nhóm —"}));FBO.forEach(o=>sel.append(el("option",{value:o,text:o})));
  const ta=el("textarea",{id:"in-"+k+"_n",placeholder:"Góp ý / thông tin nhóm biết thêm / mã muốn Claude research…",rows:"2"});
  inputs[k+"_v"]=sel;inputs[k+"_n"]=ta;
  const m1=el("div",{class:"meta"}),m2=el("div",{class:"meta"});metaEls[k+"_v"]=m1;metaEls[k+"_n"]=m2;
  sel.addEventListener("change",()=>queue(k+"_v",0));
  ta.addEventListener("input",()=>queue(k+"_n",900));ta.addEventListener("blur",()=>flush(k+"_n"));
  box.append(el("div",{class:"pk-fbh"},dot,el("b",{text:"Nhóm góp ý"})),sel,m1,ta,m2);
  return box;
}
function newsList(items,title,note){if(!items||!items.length)return null;
  const box=el("details",{class:"pk-news"});box.open=items.length<=4;
  box.append(el("summary",{},el("b",{text:title}),document.createTextNode(` (${items.length} tin${note?" · "+note:""})`)));
  const ul=el("ul");items.forEach(x=>{const li=el("li");li.append(el("span",{class:"pk-date-t",text:x.date}),document.createTextNode(" "+x.fact+" "));
    if(x.url)li.append(el("a",{href:x.url,target:"_blank",rel:"noopener",text:"["+(x.source||"nguồn")+"]"}));ul.append(li)});
  box.append(ul);return box}
function factorList(rows){
  const dl=el("dl",{class:"pk-dl"});
  for(const[l,v]of rows){if(!v)continue;dl.append(el("dt",{text:l}));const dd=el("dd");dd.innerHTML=v;dl.append(dd)}
  return dl;
}
const SECF=[["pol","Chính sách & vĩ mô"],["news","Tin tức"],["trend","Xu hướng giá"],["earn","Lợi nhuận"],["val","Định giá"],["risk","Rủi ro"]];
const STKF=[["val","Định giá"],["qual","Chất lượng"],["growth","Tăng trưởng"],["news","Tin tức & sự kiện"],["next","Sắp tới"],["risk","Rủi ro"]];
function chip(l,v,u){if(v==null||v==="")return null;return el("span",{class:"pk-chip"},el("i",{text:l}),document.createTextNode(" "+v+(u||"")))}
function buildPick(){
  const host=$("#pickSecs");
  const nav=el("nav",{class:"pk-nav","aria-label":"Các mốc quyết định"});
  PICK.dates.forEach(D=>{const a=el("a",{href:"#pk-"+D.id,text:D.short});a.addEventListener("click",e=>{e.preventDefault();document.getElementById("pk-"+D.id).scrollIntoView({behavior:"smooth",block:"start"})});nav.append(a)});
  host.append(nav);
  for(const D of PICK.dates){
    const sec=el("section",{class:"pk-date",id:"pk-"+D.id});
    sec.append(el("div",{class:"pk-dh"},el("h2",{text:D.t}),el("span",{class:"src",text:D.info})));
    if(D.macro&&D.macro.length){
      const mb=el("div",{class:"pk-macro"},el("h3",{text:D.macroTitle||"Bối cảnh vĩ mô & chính sách"}));
      const ul=el("ul");D.macro.forEach(x=>{const li=el("li");li.innerHTML=x.x;const s=srcLinks(x.src);if(s)li.append(s);ul.append(li)});mb.append(ul);
      (D.macroRecent||[]).forEach(g=>{const nl=newsList(g.items,g.t,D.newsNote);if(nl)mb.append(nl)});sec.append(mb);
    }
    if(D.sectors&&D.sectors.length){
      sec.append(el("h3",{class:"pk-h3",text:"Bước 1–2 · Chọn ngành"}));
      const grid=el("div",{class:"pk-grid"});
      for(const S of D.sectors){
        const c=el("article",{class:"pk-card",id:`pk-${D.id}-s-${S.id}`});
        c.append(el("header",{},el("h4",{text:S.n}),el("span",{class:"pk-dec "+(DEC_CLS[S.dec]||"d-n"),text:S.dec})));
        if(S.ev)c.append(el("div",{class:"pk-chips"},...S.ev.map(([l,v,u])=>chip(l,v,u)).filter(Boolean)));
        c.append(factorList(SECF.map(([k,l])=>[l,S.f[k]])));
        const s=srcLinks(S.src);if(s)c.append(s);
        const nl=newsList(S.recent,D.newsTitle||"Tin mới 06–11/2026",D.newsNote);if(nl)c.append(nl);
        c.append(fbBlock(`fb_${D.id}_s_${S.id}`,S.n));
        grid.append(c);
      }
      sec.append(grid);
    }
    if(D.stocks&&D.stocks.length){
      sec.append(el("h3",{class:"pk-h3",text:D.stockTitle||"Bước 3–4 · Lọc mã bằng chỉ số, rồi đối chiếu tin tức"}));
      if(D.stockNote){const p=el("p",{class:"pk-note"});p.innerHTML=D.stockNote;sec.append(p)}
      const grid=el("div",{class:"pk-grid"});
      for(const S of D.stocks){
        const m=S.m||{};
        const c=el("article",{class:"pk-card pk-stock",id:`pk-${D.id}-${S.t}`});
        c.append(el("header",{},el("h4",{},el("b",{text:S.t}),el("span",{class:"pk-sec",text:" · "+S.sec})),el("span",{class:"pk-dec "+(DEC_CLS[S.dec]||"d-n"),text:S.dec})));
        c.append(el("div",{class:"pk-chips"},...[chip("P/E",m.pe),chip("TB 5 năm",m.pe5),chip("P/B",m.pb),chip("ROE",m.roe,"%"),chip("EPS YoY",m.eps,"%"),chip("Nợ xấu",m.npl,"%"),chip("D/E",m.de),chip("GTGD",m.liq," tỷ/phiên"),chip("Điểm định giá",m.vs),chip("β",m.beta),chip("k",m.k,"%"),chip("g thị trường định giá",m.gp,"%"),chip("g bền vững",m.gs,"%"),chip("Tỷ trọng",m.w,"%")].filter(Boolean)));
        c.append(factorList(STKF.map(([k,l])=>[l,S.r[k]])));
        const s=srcLinks(S.src);if(s)c.append(s);
        const nl=newsList(S.recent,D.newsTitle||"Tin mới 06–11/2026",D.newsNote);if(nl)c.append(nl);
        c.append(fbBlock(`fb_${D.id}_${S.t}`,S.t));
        grid.append(c);
      }
      sec.append(grid);
    }
    if(D.out&&D.out.length){
      const ob=el("div",{class:"pk-out"},el("h3",{text:"Mã bị loại đáng chú ý"}));
      const ul=el("ul");D.out.forEach(x=>{const li=el("li");li.innerHTML=`<b>${x.t}</b>: ${x.why}`;const s=srcLinks(x.src);if(s)li.append(s);ul.append(li)});ob.append(ul);sec.append(ob);
    }
    host.append(sec);
  }
  const g=el("section",{class:"pk-date",id:"pk-general"},el("div",{class:"pk-dh"},el("h2",{text:"Góp ý chung của nhóm"})));
  g.append(fbBlock("fb_general","toàn bộ lựa chọn"));host.append(g);
}
