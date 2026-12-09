"""BUS520 Group 01 – dashboard danh mục BMP–NT2–MWG–HPG, có chuyển kịch bản.
Chạy:  streamlit run app.py   (xem README.md)
"""
import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import model

HERE = Path(__file__).parent
NAVY, BLUE, GREY, LIGHT, RED, GREEN, GOLD = "#1f3864", "#2f6fd0", "#7f7f7f", "#bfbfbf", "#c0392b", "#2e7d32", "#d4a017"
ALL_TK = ["BMP", "NT2", "MWG", "HPG", "DGW", "PC1"]

st.set_page_config(page_title="BUS520 Nhóm 01 – Dashboard danh mục", layout="wide")


# ---------------- data and cached runs ----------------
@st.cache_data
def prices():
    return model.load_prices()


def scenarios():
    return json.loads((HERE / "scenarios.json").read_text(encoding="utf-8"))


@st.cache_data(show_spinner="Đang tối ưu danh mục…")
def run_cached(key: str, frontier: bool = True):
    return model.run(json.loads(key), prices(), with_frontier=frontier)


def run(scn, frontier=True):
    return run_cached(json.dumps(scn, sort_keys=True, ensure_ascii=False), frontier)


pct = lambda x, d=1: "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x * 100:.{d}f}%"
num = lambda x, d=2: "–" if x is None else f"{x:.{d}f}"
vnd = lambda x: f"{x:,.0f}"

# ---------------- sidebar: mode, scenario, manual inputs ----------------
SC = scenarios()


@st.cache_data(show_spinner="Đang so sánh các phương án xử lý…")
def event_cached(key: str, amount: float):
    cmp = model.event_compare(json.loads(key), amount, prices())
    return cmp, model.event_rank(cmp)


def manual(p0, sid):
    """All inputs a user can drag or type; returns the scenario overrides."""
    tk = st.multiselect("Cổ phiếu (3–6 mã)", ALL_TK, default=p0["stocks"], key=f"tk_{sid}")
    c1, c2 = st.columns(2)
    target = c1.slider("E(r) mục tiêu", 0.05, 0.30, float(p0["target"]), 0.005, format="%.3f", key=f"tg_{sid}")
    smax = c2.slider("σ tối đa", 0.10, 0.40, float(p0["sigma_max"]), 0.01, key=f"sm_{sid}")
    wmax = c1.slider("Tỷ trọng tối đa/mã", 0.20, 1.00, float(p0["max_weight"]), 0.05, key=f"wm_{sid}")
    plmax = c2.slider("P(lỗ>15%) tối đa", 0.05, 0.30, float(p0["ploss_max"]), 0.01, key=f"pl_{sid}")
    rf = c1.number_input("Rf", 0.0, 0.15, float(p0["rf"]), 0.0025, format="%.4f", key=f"rf_{sid}")
    mrp = c2.number_input("MRP (Rm − Rf)", 0.0, 0.15, float(p0["mrp"]), 0.0025, format="%.4f", key=f"mrp_{sid}")
    er = st.radio("Cách tính E(r)", ["hist", "capm", "blend"], index=["hist", "capm", "blend"].index(p0["er_method"]),
                  format_func={"hist": "Lịch sử", "capm": "CAPM", "blend": "50/50"}.get, horizontal=True, key=f"er_{sid}")
    vm = c1.slider("Nhân σ", 0.5, 2.5, float(p0["vol_mult"]), 0.1, key=f"vm_{sid}")
    ca = c2.slider("Tăng tương quan", 0.0, 0.9, float(p0["corr_add"]), 0.05, key=f"ca_{sid}")
    rr = st.radio("Review 02/11", ["gmv", "target", "none"], index=["gmv", "target", "none"].index(p0["review_rule"]),
                  format_func={"gmv": "GMV", "target": "Về E(r) mục tiêu", "none": "Không review"}.get, horizontal=True, key=f"rr_{sid}")
    st.markdown("**Cộng/trừ E(r) từng mã** (điểm %/năm)")
    shift = {}
    for t in tk:
        v = st.slider(t, -30, 30, int(round(100 * p0["mu_shift"].get(t, 0))), 1, key=f"mu_{sid}_{t}")
        if v:
            shift[t] = v / 100
    st.markdown("**Cú sốc giá giả định**")
    old = (p0["price_shock"] or [{}])[0]
    stk = st.selectbox("Mã", ["(không)"] + tk, index=(1 + tk.index(old["ticker"])) if old.get("ticker") in tk else 0, key=f"sk_{sid}")
    sdt = st.date_input("Từ ngày", pd.Timestamp(old.get("date", "2026-11-10")).date(), date(2026, 10, 2), date(2026, 11, 30), key=f"sd_{sid}")
    spc = st.slider("Mức thay đổi giá", -50, 50, int(round(100 * old.get("pct", 0))), 1, format="%d%%", key=f"sp_{sid}")
    st.markdown("**Tiền và thời gian của khách hàng**")
    cap = st.number_input("Vốn ban đầu (triệu VND)", 50, 2000, int(p0["capital"] / 1e6), 10, key=f"cap_{sid}")
    oldf = (p0["cash_flows"] or [{}])[0]
    famt = st.number_input("Nộp thêm (+) / rút ra (−) (triệu VND)", -1000, 1000, int(oldf.get("amount", 0) / 1e6), 5, key=f"fa_{sid}")
    fdt = st.date_input("Ngày nộp/rút", pd.Timestamp(oldf.get("date", "2026-11-16")).date(), date(2026, 10, 2), date(2026, 11, 30), key=f"fd_{sid}")
    wm = st.radio("Khi rút tiền thì bán", ["smart", "prorata", "all"], index=["smart", "prorata", "all"].index(p0["withdraw_mode"]) if p0["withdraw_mode"] in ("smart", "prorata", "all") else 0,
                  format_func={"smart": "Mã vượt tỷ trọng", "prorata": "Đều các mã", "all": "Bán hết"}.get, horizontal=True, key=f"wmode_{sid}")
    res = st.number_input("Quỹ dự phòng giữ tiền mặt từ 02/11 (triệu VND)", 0, 1000, int(p0["reserve"] / 1e6), 5, key=f"res_{sid}")
    liq = st.checkbox("Kết thúc đầu tư sớm (bán hết)", bool(p0["liquidate_date"]), key=f"lq_{sid}")
    ldt = st.date_input("Ngày kết thúc", pd.Timestamp(p0["liquidate_date"] or "2026-11-30").date(), date(2026, 10, 2), date(2026, 11, 30), key=f"ld_{sid}", disabled=not liq)
    return {"stocks": tk, "target": target, "sigma_max": smax, "max_weight": wmax, "ploss_max": plmax, "rf": rf,
            "mrp": mrp, "er_method": er, "vol_mult": vm, "corr_add": ca, "review_rule": rr, "mu_shift": shift,
            "price_shock": [{"ticker": stk, "date": str(sdt), "pct": spc / 100}] if stk != "(không)" and spc else [],
            "capital": cap * 1_000_000, "cash_flows": [{"date": str(fdt), "amount": famt * 1_000_000}] if famt else [],
            "withdraw_mode": wm, "reserve": res * 1_000_000, "liquidate_date": str(ldt) if liq else None}


def stress_cfg():
    return json.loads((HERE / "stress.json").read_text(encoding="utf-8"))


sel = -1
MODES = ["Bài nộp (gốc)", "Stress test: Base / Best / Worst", "Biến cố: vợ sinh sớm, cần tiền trước hạn",
         "Tùy chỉnh (tự kéo / nhập)", "Kịch bản khác"]
st.sidebar.title("Chế độ")
mode = st.sidebar.radio("Chọn chế độ", MODES, label_visibility="collapsed")
EV, TS = None, None
if mode == MODES[0]:
    scn, title = {}, "Bài nộp (gốc)"
    st.sidebar.info("Đúng như Report và Excel: BMP–NT2–MWG–HPG, E(r) mục tiêu 15%, σ < 25%, tối đa 40%/mã, review 02/11 về GMV.")
elif mode == MODES[1]:
    TS = stress_cfg()
    CASES = list(TS["scenarios"])

    def _preset():
        for v_ in TS["variables"]:
            st.session_state[f"st_{v_['id']}"] = float(v_["values"][st.session_state["st_case"]])

    if "st_case" not in st.session_state:
        st.session_state["st_case"] = CASES[0]
        _preset()
    st.sidebar.info("Theo hướng dẫn của thầy: 1–2 biến đầu vào, bấm Base/Best/Worst → đường biên và danh mục tối ưu vẽ lại. "
                    "Kết quả thực tế của danh mục đã đầu tư (HPR, Sharpe, Treynor, Jensen, IR) **không đổi**.")
    st.sidebar.radio("Kịch bản", CASES, key="st_case", on_change=_preset, horizontal=True)
    st.sidebar.caption("Kéo thanh trượt để thay đổi liên tục (bấm lại nút kịch bản để về giá trị gốc).")
    VALS = {}
    for v_ in TS["variables"]:
        lo, hi, stp = v_["slider"]
        VALS[v_["id"]] = st.sidebar.slider(f"[{v_['kind']}] {v_['name']} ({v_['unit']})", float(lo), float(hi), step=float(stp),
                                           key=f"st_{v_['id']}")
    scn, title = {}, "Bài nộp (kết quả thực tế giữ nguyên) · Stress test " + st.session_state["st_case"]
elif mode == MODES[2]:
    st.sidebar.info("Biến cố: người vợ sinh sớm, gia đình phải rút tiền trước kỳ hạn 2 năm. Nhóm biết tin ở lần review 02/11 "
                    "(IPS: mang thai sớm hơn dự kiến) nhưng chưa biết chính xác ngày cần tiền.")
    amt = st.sidebar.slider("Số tiền cần rút (triệu VND)", 5, 150, 20, 5, key="ev_amt")
    st.sidebar.caption("Tham khảo chi phí sinh: 7–12 triệu (sinh thường, BV An Bình – Medpro, 4/2026); 15–20 triệu "
                       "(bệnh viện quốc tế – Pharmacity). Sinh non có thể cao hơn: kéo thanh trượt để thử.")
    days = list(prices().loc["2026-11-03":"2026-11-30"].index)
    dsel = st.sidebar.select_slider("Ngày cần tiền (giả định)", options=days, value=days[min(9, len(days) - 1)],
                                    format_func=lambda d: d.strftime("%d/%m"), key="ev_date")
    EV = event_cached("{}", amt * 1e6)
    best = EV[1].iloc[0]["opt"]
    opt = st.sidebar.radio("Phương án hiển thị ở các tab", list(model.EVENT_OPTIONS), index=list(model.EVENT_OPTIONS).index(best),
                           format_func=lambda k: model.EVENT_OPTIONS[k][0] + ("  ★ tối ưu" if k == best else ""), key="ev_opt")
    scn = model.event_scn({}, opt, amt * 1e6, dsel.date())
    title = f"Biến cố: rút {amt} triệu ngày {dsel:%d/%m} – {model.EVENT_OPTIONS[opt][0]}"
elif mode == MODES[3]:
    st.sidebar.caption("Bắt đầu từ bài nộp; kéo hoặc nhập để thấy các chỉ số thay đổi liên tục.")
    scn, title = manual(model.merge({}), "free"), "Tùy chỉnh"
else:
    sel = st.sidebar.selectbox("Chọn kịch bản", range(len(SC)), format_func=lambda i: f"[{SC[i].get('group', '')}] {SC[i]['name']}")
    scn = {k: v for k, v in SC[sel].items() if k in model.BASE}
    st.sidebar.info(SC[sel].get("description", ""))
    if SC[sel].get("client_event"):
        st.sidebar.caption("Sự kiện: " + SC[sel]["client_event"])
    title = SC[sel]["name"]
    with st.sidebar.expander("Điều chỉnh thêm cho kịch bản này", expanded=False):
        if st.checkbox("Bật", key=f"on_{SC[sel]['id']}"):
            scn = {**scn, **manual(model.merge(scn), SC[sel]["id"])}
            title += " + điều chỉnh tay"

with st.sidebar.expander("Khách hàng (IPS)", expanded=False):
    st.markdown("""
- Cặp vợ chồng mới cưới, cùng 32 tuổi, nhân viên văn phòng; thu nhập ổn định ~600 triệu/năm, không nợ.
- Vốn **200 triệu VND**, kỳ hạn **2 năm** (10/2026 – 9/2028), không rút giữa kỳ.
- Mục tiêu **15%/năm** (mong muốn, không bắt buộc); khả năng và mức sẵn lòng chịu rủi ro: trên trung bình.
- Giới hạn: **σ < 25%**, **P(lỗ > 15% trong 1 năm) ≤ 15%**, tối đa **40%/mã**, chỉ cổ phiếu HOSE, không vay ký quỹ.
- Loại trừ: thuốc lá, cờ bạc, than (khai thác & nhiệt điện than).
- Review 02/11/2026: người vợ mang thai sớm hơn dự kiến → ưu tiên giảm rủi ro.
""")

if st.sidebar.button("Tải lại scenarios.json"):
    st.cache_data.clear()
    st.rerun()

# ---------------- run ----------------
R = run(scn)
B = run({})
p = R["params"]
st.title("Danh mục BUS520 – Nhóm 01")
M = R.get("money", {})
st.caption(f"**{title}** · Vốn {p['capital'] / 1e6:,.0f} triệu VND · lập danh mục 01/10/2026 · review 02/11/2026 · "
           + (f"**kết thúc {M['end_date']:%d/%m/%Y}**" if M.get("liquidated") else "đánh giá đến 30/11/2026"))
LABEL = {"stocks": "Mã", "target": "E(r) mục tiêu", "sigma_max": "σ tối đa", "max_weight": "Tỷ trọng tối đa",
         "ploss_max": "P(lỗ) tối đa", "rf": "Rf", "mrp": "MRP", "er_method": "Cách tính E(r)", "mu_shift": "Điều chỉnh E(r)",
         "vol_mult": "Nhân σ", "corr_add": "Tăng tương quan", "review_rule": "Review", "price_shock": "Cú sốc giá (giả định)",
         "capital": "Vốn ban đầu", "cash_flows": "Nộp/rút", "liquidate_date": "Kết thúc sớm",
         "withdraw_mode": "Cách bán khi rút", "reserve": "Quỹ dự phòng"}


def show(k, v):
    if k == "stocks": return "–".join(v)
    if k in ("target", "sigma_max", "max_weight", "ploss_max", "rf", "mrp"): return pct(v, 2)
    if k == "mu_shift": return ", ".join(f"{t} {d * 100:+.0f} đ%" for t, d in v.items()) or "không"
    if k == "capital": return f"{v / 1e6:,.0f} triệu"
    if k == "cash_flows": return ", ".join(f"{c['amount'] / 1e6:+,.0f} triệu ngày {c['date']}" for c in v) or "không"
    if k == "liquidate_date": return v or "không"
    if k == "withdraw_mode": return {"smart": "mã vượt tỷ trọng", "prorata": "đều các mã", "all": "bán hết"}[v]
    if k == "reserve": return f"{v / 1e6:,.0f} triệu"
    if k == "price_shock": return ", ".join(f"{s['ticker']} {s['pct']:+.0%} từ {s['date']}" for s in v) or "không"
    if k == "er_method": return {"hist": "lịch sử", "capm": "CAPM", "blend": "50/50"}[v]
    if k == "review_rule": return {"gmv": "GMV", "target": "về E(r) mục tiêu", "none": "không review"}[v]
    return f"{v:g}" if isinstance(v, float) else str(v)


diff = [f"{LABEL[k]}: {show(k, model.BASE[k])} → **{show(k, p[k])}**" for k in model.BASE if p[k] != model.BASE[k]]
if diff:
    st.warning("Khác bài nộp: " + " · ".join(diff))
if "error" in R:
    st.error(R["error"])
    st.stop()

F, V, P, A = R["formation"], R["review"], R["perf"]["Danh mục"], R["attribution"]
BF, BP = B["formation"], B["perf"]["Danh mục"]
dl = lambda x: None if not diff or abs(x) < 0.0005 else f"{x * 100:+.1f} đ% vs bài nộp"
k = st.columns(4) + st.columns(4)
k[0].metric("E(r) kỳ vọng", pct(F["E"]), dl(F['E'] - BF['E']))
k[1].metric("σ năm", pct(F["sigma"]), dl(F['sigma'] - BF['sigma']), delta_color="inverse")
k[2].metric("P(lỗ > 15%)", pct(F["P"]), dl(F['P'] - BF['P']), delta_color="inverse")
k[4].metric(f"HPR ({R['days']} ngày)", pct(P["HPR"], 2), f"{(P['HPR'] - R['perf']['VN-Index']['HPR']) * 100:+.2f} đ% vs VN-Index")
k[3].metric("β danh mục / CAPM k", f"{F['beta_p']:.2f} / {pct(F['capm_p'])}")
k[5].metric("Sharpe", num(P["Sharpe"]), None if not diff or abs(P['Sharpe'] - BP['Sharpe']) < 0.005 else f"{P['Sharpe'] - BP['Sharpe']:+.2f}")
k[6].metric("Jensen α", pct(P["Jensen"]), dl(P['Jensen'] - BP['Jensen']))
k[7].metric("Lãi/lỗ ròng (VND)", f"{M['profit'] / 1e6:+,.2f} triệu",
            f"{(M['profit'] - B['money']['profit']) / 1e6:+,.2f} tr vs bài nộp" if diff and abs(M['profit'] - B['money']['profit']) > 5e3 else None)
if M["added"] or M["withdrawn"] or M["liquidated"] or M["capital"] != model.CAP:
    st.success(f"**Tiền của khách:** vốn {M['capital'] / 1e6:,.0f} triệu"
               + (f" + nộp thêm {M['added'] / 1e6:,.0f} triệu" if M["added"] else "")
               + (f" − rút {M['withdrawn'] / 1e6:,.0f} triệu" if M["withdrawn"] else "")
               + f" → {'tiền mặt sau khi bán hết' if M['liquidated'] else 'giá trị cuối kỳ'} {M['end'] / 1e6:,.2f} triệu ngày {M['end_date']:%d/%m}"
               + f" · lãi/lỗ ròng {M['profit'] / 1e6:+,.2f} triệu. HPR/EAR/Sharpe dùng lợi suất theo thời gian (TWR), "
               "loại bỏ ảnh hưởng của tiền nộp/rút, nên so sánh được với bài nộp.")
st.info("Lập danh mục: " + F["note"] + "  \nReview 02/11: " + V["note"])

names = ["Tổng quan", "Đường biên & danh mục tối ưu", "Hiệu quả & đóng góp", "So sánh kịch bản", "Cách tính"]
if EV is not None:
    tev, t1, t2, t3, t4, t5 = st.tabs(["Xử lý biến cố"] + names)
elif TS is not None:
    tst, t1, t2, t3, t4, t5 = st.tabs(["Stress test Base / Best / Worst"] + names)
else:
    t1, t2, t3, t4, t5 = st.tabs(names)

# ---------------- stress-test tab ----------------
if TS is not None:
    with tst:
        case = st.session_state["st_case"]
        presets = {c: model.stress_scn(TS, c) for c in CASES}
        S = run(model.stress_scn(TS, case, VALS))
        moved = any(abs(VALS[v_["id"]] - v_["values"][case]) > 1e-9 for v_ in TS["variables"])
        st.subheader(f"{TS['title']} – kịch bản **{case}**" + (" (đã kéo tay)" if moved else ""))
        st.markdown(f"**Tình huống.** {TS['scenarios'][case]['story']}")
        rows = []
        for v_ in TS["variables"]:
            r_ = {"Biến": v_["name"], "Loại": v_["kind"]}
            for c in CASES:
                src = v_["sources"][c]
                r_[c] = f"{v_['values'][c]:+g}" if v_["param"].startswith("mu_shift") else f"{v_['values'][c]:g}"
                r_[c] += "" if src["status"] == "nguồn thật" else " (DEMO)"
            r_["Đang dùng"] = f"{VALS[v_['id']]:g} {v_['unit']}"
            rows.append(r_)
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        with st.expander("Cơ chế tác động và nguồn của từng giá trị", expanded=False):
            for v_ in TS["variables"]:
                st.markdown(f"**{v_['name']}** – {v_['transmission']}")
                for c in CASES:
                    src = v_["sources"][c]
                    st.markdown(f"- {c} ({src['status']}): {src['text']}")
        if "error" in S:
            st.error(S["error"])
        else:
            SF = S["formation"]; i1 = SF["inputs"]
            m = st.columns(5)
            dd = lambda x: None if abs(x) < 0.0005 else f"{x * 100:+.1f} đ% vs Base"
            m[0].metric("E(r) danh mục tối ưu", pct(SF["E"]), dd(SF["E"] - BF["E"]))
            m[1].metric("σ năm", pct(SF["sigma"]), dd(SF["sigma"] - BF["sigma"]), delta_color="inverse")
            m[2].metric("P(lỗ > 15%)", pct(SF["P"]), dd(SF["P"] - BF["P"]), delta_color="inverse")
            m[3].metric("β / CAPM k", f"{SF['beta_p']:.2f} / {pct(SF['capm_p'])}")
            ok_all = all(ok for *_, ok in S["checks"])
            m[4].metric("Đạt IPS?", "✅ Đạt" if ok_all else "❌ Không")
            st.info("**Danh mục tối ưu:** " + SF["note"] + "  \n**Hành động đề xuất (" + case + "):** " + TS["scenarios"][case]["action"])
            c1, c2 = st.columns([1.5, 1])
            with c1:
                fig = go.Figure()
                fb, fs = B["frontier"], S["frontier"]
                fig.add_scatter(x=fb["sigma"], y=fb["E(r)"], mode="lines", name="Đường biên Base (bài nộp)",
                                line=dict(color=GREY, dash="dash", width=2))
                if len(fs):
                    fig.add_scatter(x=fs["sigma"], y=fs["E(r)"], mode="lines", name=f"Đường biên {case}", line=dict(color=NAVY, width=3))
                i0 = BF["inputs"]
                fig.add_scatter(x=i0["sd"], y=i0["mu"], mode="markers", name="Từng mã (Base)",
                                marker=dict(size=9, color=LIGHT, symbol="diamond"))
                fig.add_scatter(x=i1["sd"], y=i1["mu"], mode="markers+text", text=list(i1["mu"].index), textposition="top center",
                                name=f"Từng mã ({case})", marker=dict(size=10, color=GREY, symbol="diamond"))
                for t in i1["mu"].index:
                    if t in i0["mu"].index and abs(i1["mu"][t] - i0["mu"][t]) > 1e-9:
                        fig.add_annotation(x=i1["sd"][t], y=i1["mu"][t], ax=i0["sd"][t], ay=i0["mu"][t], xref="x", yref="y",
                                           axref="x", ayref="y", arrowhead=2, arrowcolor=RED, showarrow=True, text="")
                fig.add_scatter(x=[BF["sigma"]], y=[BF["E"]], mode="markers", name="Danh mục Base",
                                marker=dict(size=15, color=GREY, symbol="star"))
                fig.add_scatter(x=[SF["sigma"]], y=[SF["E"]], mode="markers", name=f"Danh mục tối ưu {case}",
                                marker=dict(size=19, color=RED, symbol="star"))
                sp = S["params"]
                fig.add_vline(x=sp["sigma_max"], line_dash="dot", line_color=RED, annotation_text=f"σ tối đa {sp['sigma_max']:.1%}")
                fig.add_hline(y=sp["target"], line_dash="dot", line_color=GOLD, annotation_text=f"mục tiêu {sp['target']:.0%}")
                fig.update_layout(xaxis_title="σ năm", yaxis_title="E(r) năm", xaxis_tickformat=".0%", yaxis_tickformat=".0%",
                                  height=520, margin=dict(t=20), legend=dict(orientation="h", y=-0.18))
                st.plotly_chart(fig, width="stretch")
            with c2:
                tk_ = S["tickers"]
                tw = pd.DataFrame({"E(r) Base": [i0["mu"].get(t, np.nan) for t in tk_], f"E(r) {case}": [i1["mu"][t] for t in tk_],
                                   "Tỷ trọng Base": [BF["w"].get(t, 0.0) for t in tk_], f"Tỷ trọng {case}": [SF["w"][t] for t in tk_]},
                                  index=tk_)
                tw["Thay đổi tỷ trọng"] = tw[f"Tỷ trọng {case}"] - tw["Tỷ trọng Base"]
                st.markdown("**E(r) từng mã và tỷ trọng tối ưu**")
                st.dataframe(tw.map(lambda x: pct(x, 1)), width="stretch")
                st.markdown("**Kiểm tra IPS của danh mục tối ưu mới**")
                st.dataframe(pd.DataFrame([{"Điều kiện": a, "Giá trị": b, "Đạt": "✅" if ok else "❌"} for a, b, ok in S["checks"]]),
                             hide_index=True, width="stretch")
            st.markdown("**So sánh nhanh 3 kịch bản (giá trị gốc của từng nút)**")
            cmp_rows = []
            for c in CASES:
                Rc = run(presets[c], frontier=False)
                if "error" in Rc:
                    continue
                f_ = Rc["formation"]
                cmp_rows.append({"Kịch bản": c, "E(r)": pct(f_["E"]), "σ": pct(f_["sigma"]), "P(lỗ>15%)": pct(f_["P"]),
                                 **{t: pct(f_["w"][t]) for t in Rc["tickers"]},
                                 "Đạt IPS": "✅" if all(ok for *_, ok in Rc["checks"]) else "❌", "Cách chọn": f_["note"]})
            st.dataframe(pd.DataFrame(cmp_rows), hide_index=True, width="stretch")
        st.markdown("**Kết quả thực tế của danh mục đã đầu tư 01/10 – 30/11/2026 (không đổi theo kịch bản)**")
        PB = B["perf"]["Danh mục"]
        st.dataframe(pd.DataFrame([{"HPR": pct(PB["HPR"], 2), "EAR": pct(PB["EAR"]), "Sharpe": num(PB["Sharpe"]),
                                    "Treynor": pct(PB["Treynor"]), "Jensen α": pct(PB["Jensen"]), "IR": num(PB["IR"]),
                                    "MDD": pct(PB["MDD"])}]), hide_index=True, width="stretch")
        if "error" not in S and st.checkbox("Tham khảo (nhìn lại): nếu ngày 01/10 đã chọn danh mục của kịch bản này thì kết quả thực tế ra sao?",
                                            key="st_hind"):
            PS = S["perf"]["Danh mục"]
            st.dataframe(pd.DataFrame([{"Danh mục": n_, "HPR": pct(x["HPR"], 2), "EAR": pct(x["EAR"]), "Sharpe": num(x["Sharpe"]),
                                        "Treynor": pct(x["Treynor"]), "Jensen α": pct(x["Jensen"]), "IR": num(x["IR"]),
                                        "MDD": pct(x["MDD"])} for n_, x in [("Đã đầu tư (bài nộp)", PB), (f"Danh mục {case} (giả định)", PS)]]),
                         hide_index=True, width="stretch")
            st.caption("Chỉ để tham khảo: dùng cùng giá thật 01/10–30/11 nhưng tỷ trọng của kịch bản (vẫn review 02/11 như bài nộp). "
                       "Đây là kết quả nhìn lại, không phải kết quả của khách hàng, nên không thay các chỉ số ở trên.")
        st.caption("Stress test chỉ thay đầu vào kỳ vọng (E(r), giới hạn của khách) tại ngày lập danh mục 01/10/2026: đường biên, "
                   "danh mục tối ưu và E(r) kỳ vọng thay đổi; giá thật trong kỳ đánh giá không đổi nên các chỉ số đã thực hiện giữ nguyên. "
                   "Giá trị ghi (DEMO) là đề xuất của Claude, nhóm cần xác nhận nguồn (file sườn BUS520_Group01_Suon_kich_ban.docx).")

# ---------------- event tab ----------------
if EV is not None:
    with tev:
        cmp, rk = EV
        bo = rk.iloc[0]
        st.subheader("Khách hàng cần tiền sớm: xử lý thế nào là tối ưu?")
        st.markdown(f"""
**Tình huống.** Ngày 02/11 nhóm biết người vợ mang thai sớm hơn dự kiến; giả định em bé sinh sớm và gia đình cần
**{amt} triệu** trước kỳ hạn 2 năm. Chưa biết chính xác ngày cần tiền, nên mỗi phương án được chạy với **mọi ngày có thể
cần tiền từ 03/11 đến 30/11** ({cmp['Ngày cần tiền'].nunique()} phiên, giá thật), có phí 0,15% và thuế bán 0,1%.

**Tiêu chí chọn.** Khả năng chịu rủi ro của khách đã giảm, nên phương án tối ưu là phương án có **tài sản còn lại cao nhất
trong trường hợp xấu nhất** (maximin); hoà thì xét trung bình. Mọi phương án đều đảm bảo có đủ {amt} triệu đúng ngày cần.
""")
        st.success(f"**Phương án tối ưu: {bo['Phương án']}** – tài sản còn lại ngày 30/11 thấp nhất {bo['Xấu nhất'] / 1e6:,.2f} triệu, "
                   f"trung bình {bo['Trung bình'] / 1e6:,.2f} triệu, phí + thuế trung bình {bo['Phí TB']:,.0f} VND.")
        at = cmp[cmp["Ngày cần tiền"] == pd.Timestamp(dsel)].set_index("opt")
        tbl = rk.assign(**{"Ngày đã chọn": rk["opt"].map(at["Tài sản còn lại"])})
        show_t = tbl[["Phương án", "Xấu nhất", "Trung bình", "Tốt nhất", "Chênh lệch tốt–xấu", "Ngày đã chọn", "Phí TB"]].copy()
        for c in ["Xấu nhất", "Trung bình", "Tốt nhất", "Chênh lệch tốt–xấu", "Ngày đã chọn"]:
            show_t[c] = (show_t[c] / 1e6).map(lambda x: f"{x:,.2f}")
        show_t["Phí TB"] = show_t["Phí TB"].map(lambda x: f"{x:,.0f}")
        show_t.columns = ["Phương án (xếp hạng)", "Xấu nhất (tr)", "Trung bình (tr)", "Tốt nhất (tr)", "Rủi ro thời điểm (tr)",
                          f"Nếu cần ngày {pd.Timestamp(dsel):%d/%m} (tr)", "Phí + thuế TB (VND)"]
        st.dataframe(show_t, hide_index=True, width="stretch")
        st.caption("Tài sản còn lại = giá trị danh mục + tiền mặt ngày 30/11 sau khi đã chi khoản cần rút. "
                   f"Không có biến cố (bài nộp): {B['end_value'] / 1e6:,.2f} triệu.")
        fig = go.Figure()
        colors = {"A": RED, "B": GREY, "C": GREEN, "D": GOLD}
        for k_, g in cmp.groupby("opt"):
            fig.add_scatter(x=g["Ngày cần tiền"], y=g["Tài sản còn lại"] / 1e6, name=model.EVENT_OPTIONS[k_][0],
                            mode="lines+markers", line=dict(color=colors[k_], width=3 if k_ == bo["opt"] else 1.5))
        fig.add_vline(x=pd.Timestamp(dsel), line_dash="dot", line_color=NAVY)
        fig.update_layout(xaxis_title="Ngày cần tiền", yaxis_title="Tài sản còn lại 30/11 (triệu VND)", height=420,
                          margin=dict(t=20), legend=dict(orientation="h", y=-0.25))
        st.plotly_chart(fig, width="stretch")
        st.markdown("""
**Đọc kết quả**
- **A. Bán toàn bộ:** dao động mạnh nhất theo ngày bán, tốn phí + thuế gấp đôi, phần còn lại nằm im ở tiền mặt và mất cơ hội
  tăng giá. Bán đúng phiên thị trường giảm sâu là kết quả xấu nhất → không phù hợp khi chỉ cần một phần tiền.
- **B. Bán đều các mã:** chỉ bán đủ số tiền cần, phần còn lại tiếp tục đầu tư theo tỷ trọng GMV.
- **C. Bán mã vượt tỷ trọng:** cũng chỉ bán đủ số tiền cần nhưng bán trước mã đã tăng vượt tỷ trọng mục tiêu → vừa có tiền,
  vừa đưa danh mục về GMV (chốt lời mã tăng nóng, giữ mã đang dưới tỷ trọng).
- **D. Lập quỹ dự phòng ngay 02/11:** để riêng số tiền cần dưới dạng tiền mặt trong lần review → không phụ thuộc ngày cần tiền
  (rủi ro thời điểm = 0), nhưng số tiền đó không còn hưởng biến động giá sau 02/11. Phương án này thắng khi thị trường giảm sau
  ngày biết tin, thua khi thị trường tăng.

**Cập nhật IPS sau biến cố:** thêm nhu cầu thanh khoản (số tiền và thời điểm dự kiến), giữ mục tiêu rủi ro thấp nhất (GMV),
quy tắc rút tiền: chỉ bán đủ số cần, ưu tiên mã vượt tỷ trọng; nếu ngày cần tiền đã rõ và gần, chuyển phần đó sang tiền mặt/tiền gửi.
""")

# ---------------- tab 1 ----------------
with t1:
    c1, c2 = st.columns([1, 1.3])
    with c1:
        st.subheader("Kiểm tra IPS khi lập danh mục")
        st.dataframe(pd.DataFrame([{"Điều kiện": a, "Giá trị": b, "Đạt": "✅" if ok else "❌"} for a, b, ok in R["checks"]]),
                     hide_index=True, width="stretch")
        if V.get("w"):
            st.caption(f"Sau review: E(r) {pct(V['E'])}, σ {pct(V['sigma'])}, P(lỗ>15%) {pct(V['P'])}. "
                       f"Tỷ trọng cũ với dữ liệu đến 30/10: E(r) {pct(V['old_E'])}, σ {pct(V['old_sigma'])}.")
        i0 = F["inputs"]
        st.subheader("Đầu vào từng mã (đến 30/09/2026)")
        st.dataframe(pd.DataFrame({"E(r) lịch sử": i0["hist"].map(pct), "E(r) CAPM": i0["capm"].map(pct),
                                   "E(r) dùng": i0["mu"].map(pct), "σ năm": i0["sd"].map(pct), "β": i0["beta"].map(num)}),
                     width="stretch")
        st.caption(f"{i0['n']} lợi suất ngày, 3 năm đến 30/09/2026. β so với VN-Index. CAPM: Rf {pct(p['rf'], 2)} + β × MRP {pct(p['mrp'], 2)}.")
    with c2:
        st.subheader("Tỷ trọng")
        tk = R["tickers"]
        fig = go.Figure()
        if diff:
            fig.add_bar(name="Bài nộp 01/10", x=list(BF["w"]), y=list(BF["w"].values()), marker_color=LIGHT)
        fig.add_bar(name="01/10 (lập)", x=tk, y=[F["w"][t] for t in tk], marker_color=NAVY)
        if V.get("w"):
            fig.add_bar(name="02/11 (review)", x=tk, y=[V["w"][t] for t in tk], marker_color=GOLD)
        fig.add_hline(y=p["max_weight"], line_dash="dot", line_color=RED, annotation_text=f"tối đa {p['max_weight']:.0%}")
        fig.update_layout(barmode="group", yaxis_tickformat=".0%", height=380, margin=dict(t=20, b=20), legend=dict(orientation="h"))
        st.plotly_chart(fig, width="stretch")
        tw = pd.DataFrame({"01/10": [F["w"][t] for t in tk]}, index=tk)
        if V.get("w"):
            tw["02/11"] = [V["w"][t] for t in tk]
        st.dataframe(tw.map(lambda x: pct(x, 2)).T, width="stretch")

# ---------------- tab 2 ----------------
with t2:
    cl, fr, i0 = R["cloud"], R["frontier"], F["inputs"]
    fig = go.Figure()
    ok = cl["max_w"] <= p["max_weight"] + 1e-9
    fig.add_scatter(x=cl.loc[~ok, "sigma"], y=cl.loc[~ok, "E(r)"], mode="markers", name="Ngẫu nhiên (vượt tỷ trọng tối đa)",
                    marker=dict(size=3, color=LIGHT, opacity=0.5))
    fig.add_scatter(x=cl.loc[ok, "sigma"], y=cl.loc[ok, "E(r)"], mode="markers", name="Ngẫu nhiên (hợp lệ)",
                    marker=dict(size=3, color="#8fa8d0", opacity=0.6))
    if diff and len(B["frontier"]):
        fig.add_scatter(x=B["frontier"]["sigma"], y=B["frontier"]["E(r)"], mode="lines", name="Đường biên bài nộp",
                        line=dict(color=GREY, dash="dash"))
    if len(fr):
        fig.add_scatter(x=fr["sigma"], y=fr["E(r)"], mode="lines", name="Đường biên hiệu quả", line=dict(color=NAVY, width=3))
    fig.add_scatter(x=i0["sd"], y=i0["mu"], mode="markers+text", text=list(i0["mu"].index), textposition="top center",
                    name="Từng mã", marker=dict(size=10, color=GREY, symbol="diamond"))
    fig.add_scatter(x=[R["gmv"]["sigma"]], y=[R["gmv"]["E"]], mode="markers", name="GMV", marker=dict(size=12, color=GREEN))
    fig.add_scatter(x=[F["sigma"]], y=[F["E"]], mode="markers", name="Danh mục chọn", marker=dict(size=18, color=RED, symbol="star"))
    fig.add_vline(x=p["sigma_max"], line_dash="dot", line_color=RED, annotation_text=f"σ tối đa {p['sigma_max']:.0%}")
    fig.add_hline(y=p["target"], line_dash="dot", line_color=GOLD, annotation_text=f"mục tiêu {p['target']:.0%}")
    fig.update_layout(xaxis_title="σ năm", yaxis_title="E(r) năm", xaxis_tickformat=".0%", yaxis_tickformat=".0%", height=560,
                      margin=dict(t=20), legend=dict(orientation="h", y=-0.15))
    st.plotly_chart(fig, width="stretch")
    st.caption("2.000 danh mục ngẫu nhiên (RAND/SUM, seed 520) như Week 5; đường biên = σ nhỏ nhất ở mỗi mức E(r), "
               f"tỷ trọng 0–{p['max_weight']:.0%}. Danh mục chọn: E(r) {pct(F['E'])}, σ {pct(F['sigma'])}, β {num(F['beta_p'])}, "
               f"CAPM yêu cầu {pct(F['capm_p'])}.")
    st.dataframe(i0["corr"].map(num), width="stretch")
    st.caption("Ma trận tương quan dùng trong tối ưu (sau khi áp dụng 'tăng tương quan' nếu có).")

# ---------------- tab 3 ----------------
with t3:
    cv = R["curves"]
    fig = go.Figure()
    style = {"Danh mục": dict(color=BLUE, width=3), "Không review": dict(color=BLUE, dash="dot"),
             "VN-Index": dict(color=GREY), "VN30": dict(color=LIGHT)}
    for c in cv:
        if c == "Không review" and p["review_rule"] == "none":
            continue
        fig.add_scatter(x=cv.index, y=cv[c], name=c, line=style[c])
    if diff:
        fig.add_scatter(x=B["curves"].index, y=B["curves"]["Danh mục"], name="Bài nộp", line=dict(color=GOLD, dash="dash"))
    if R["rev_day"] is not None:
        fig.add_vline(x=R["rev_day"], line_dash="dot", line_color=GREY)
        fig.add_annotation(x=R["rev_day"], y=1, yref="paper", text="Review 02/11", showarrow=False)
    for c_ in p["cash_flows"]:
        fig.add_vline(x=pd.Timestamp(c_["date"]), line_dash="dash", line_color=GREEN if c_["amount"] > 0 else RED)
        fig.add_annotation(x=pd.Timestamp(c_["date"]), y=0.85, yref="paper", showarrow=False,
                           text=f"{'Nộp' if c_['amount'] > 0 else 'Rút'} {abs(c_['amount']) / 1e6:,.0f} tr")
    if M["liquidated"]:
        fig.add_vline(x=M["end_date"], line_color=RED, line_width=2)
        fig.add_annotation(x=M["end_date"], y=0.78, yref="paper", text="Bán hết", showarrow=False, font=dict(color=RED))
    for s in p["price_shock"]:
        fig.add_vline(x=pd.Timestamp(s["date"]), line_dash="dash", line_color=RED)
        fig.add_annotation(x=pd.Timestamp(s["date"]), y=0.92, yref="paper", text=f"Sốc {s['ticker']} {s['pct']:+.0%} (giả định)",
                           showarrow=False, font=dict(color=RED))
    fig.update_layout(yaxis_tickformat=".1%", yaxis_title="Lợi nhuận tích luỹ", height=430, margin=dict(t=20),
                      legend=dict(orientation="h"))
    st.plotly_chart(fig, width="stretch")

    rows = {"HPR": pct, "EAR": pct, "Vol": pct, "Beta": num, "Sharpe": num, "Treynor": pct, "Jensen": pct, "IR": num, "MDD": pct}
    names = {"HPR": "Tổng lợi nhuận kỳ (HPR)", "EAR": "Năm hoá EAR", "Vol": "σ năm hoá", "Beta": "β thực tế trong kỳ",
             "Sharpe": "Sharpe", "Treynor": "Treynor (β ex-ante)", "Jensen": "Jensen α (β ex-ante)", "IR": "Information Ratio vs VN-Index",
             "MDD": "Sụt giảm tối đa"}
    cols = [c for c in R["perf"] if not (c == "Không review" and p["review_rule"] == "none")]
    tbl = pd.DataFrame({c: [rows[m](R["perf"][c][m]) for m in rows] for c in cols}, index=[names[m] for m in rows])
    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.subheader("Chỉ số hiệu quả")
        st.dataframe(tbl, width="stretch")
        st.caption(f"Kỳ {R['days']} ngày lịch; EAR = (1+HPR)^(365/{R['days']}) − 1, chỉ để tham khảo. Sharpe/Treynor/Jensen dùng Rf {pct(p['rf'], 2)}, "
                   f"Treynor và Jensen của danh mục dùng β ex-ante Σwβ = {num(F['beta_p'])} (VN-Index, VN30: β hồi quy); Jensen dùng MRP {pct(p['mrp'], 2)}.")
    with c2:
        st.subheader("Đóng góp lời/lỗ theo mã")
        ct = A["contrib"]
        fig = go.Figure(go.Bar(x=list(ct), y=[v["Đóng góp (VND)"] / 1e6 for v in ct.values()],
                               marker_color=[GREEN if v["Đóng góp (VND)"] >= 0 else RED for v in ct.values()],
                               text=[f"{v['Đóng góp (VND)'] / 1e6:+.2f} tr<br>giá {v['HPR']:+.1%}" for v in ct.values()], textposition="outside"))
        fig.update_layout(yaxis_title="triệu VND", height=330, margin=dict(t=30))
        st.plotly_chart(fig, width="stretch")
        st.caption(f"Phí + thuế cả kỳ: {vnd(A['fees'])} VND."
                   + (f" Giao dịch review: bán {vnd(A['trade']['sold'])}, mua {vnd(A['trade']['bought'])}, phí {vnd(A['trade']['costs'])} VND."
                      if A["trade"] else ""))
    st.subheader("Vì sao thắng/thua thị trường?")
    a = st.columns(4)
    a[0].metric("Vượt VN-Index", pct(A["excess"], 2))
    a[1].metric("Phần do thị trường (β × R_VNI)", pct(A["market_part"], 2))
    a[2].metric("Phần riêng của cổ phiếu", pct(A["specific_part"], 2))
    a[3].metric("Hiệu ứng review", pct(A["review_effect"], 2) if p["review_rule"] != "none" else "–")
    st.caption("Tách đơn giản: HPR danh mục ≈ β thực tế × HPR VN-Index + phần riêng. β thấp giúp giảm lỗ khi thị trường giảm; "
               "phần riêng chủ yếu đến từ mã có đóng góp lớn nhất ở biểu đồ trên.")

# ---------------- tab 4 ----------------
with t4:
    st.subheader("Tất cả kịch bản trong scenarios.json")
    rows = []
    for s in SC:
        r = run({k: v for k, v in s.items() if k in model.BASE}, frontier=False)
        if "error" in r:
            rows.append({"Kịch bản": s["name"], "Ghi chú": r["error"]}); continue
        f, pf = r["formation"], r["perf"]["Danh mục"]
        rows.append({"Kịch bản": s["name"], "Nhóm": s.get("group", ""), "Mã": "–".join(r["tickers"]),
                     "Tỷ trọng 01/10": ", ".join(f"{t} {w:.0%}" for t, w in f["w"].items()),
                     "E(r)": f["E"], "σ": f["sigma"], "P(lỗ>15%)": f["P"], "Đạt IPS": "✅" if all(c[2] for c in r["checks"]) else "❌",
                     "HPR": pf["HPR"], "EAR": pf["EAR"], "Sharpe": pf["Sharpe"], "Jensen": pf["Jensen"], "MDD": pf["MDD"],
                     "Vốn (tr)": r["money"]["capital"] / 1e6, "Lãi/lỗ ròng (tr)": r["money"]["profit"] / 1e6})
    df = pd.DataFrame(rows)
    st.dataframe(df.style.format({c: "{:.1%}" for c in ["E(r)", "σ", "P(lỗ>15%)", "EAR", "Jensen", "MDD"]}
                                 | {"HPR": "{:.2%}", "Sharpe": "{:.2f}", "Vốn (tr)": "{:,.0f}", "Lãi/lỗ ròng (tr)": "{:+,.2f}"}, na_rep="–"),
                 hide_index=True, width="stretch")
    if "HPR" in df:
        fig = go.Figure(go.Bar(x=df["HPR"], y=df["Kịch bản"], orientation="h",
                               marker_color=[NAVY if i == sel else "#8fa8d0" for i in range(len(df))]))
        fig.add_vline(x=R["perf"]["VN-Index"]["HPR"], line_dash="dot", line_color=GREY, annotation_text="VN-Index")
        fig.update_layout(xaxis_tickformat=".1%", xaxis_title="HPR 01/10–30/11", height=40 * len(df) + 80,
                          margin=dict(t=20), yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, width="stretch")
    with st.expander("Cách thêm kịch bản mới"):
        st.markdown("""
Mở `scenarios.json`, chép một khối `{ ... }` rồi sửa. Chỉ ghi những thông số **khác** bài nộp; thông số nào bỏ trống sẽ lấy giá trị gốc.
Lưu file, bấm **Tải lại scenarios.json** ở thanh bên.

| Khoá | Ý nghĩa | Gốc |
|---|---|---|
| `stocks` | danh sách mã (chọn trong BMP, NT2, MWG, HPG, DGW, PC1) | BMP, NT2, MWG, HPG |
| `target` | E(r) mục tiêu/năm | 0.15 |
| `sigma_max` | σ tối đa | 0.25 |
| `max_weight` | tỷ trọng tối đa mỗi mã | 0.40 |
| `ploss_max` | P(lỗ > 15%/năm) tối đa | 0.15 |
| `rf`, `mrp` | lãi suất phi rủi ro, phần bù rủi ro thị trường | 0.0455, 0.0372 |
| `er_method` | `hist` (lịch sử), `capm`, `blend` (50/50) | hist |
| `mu_shift` | cộng/trừ E(r) năm từng mã, ví dụ `{"BMP": -0.2}` | {} |
| `vol_mult` | nhân σ mọi mã | 1.0 |
| `corr_add` | đẩy tương quan về 1 (0 → 1) | 0 |
| `review_rule` | `gmv`, `target`, `none` | gmv |
| `price_shock` | cú sốc giả định `[{"ticker":"NT2","date":"2026-11-10","pct":-0.15}]` | [] |
| `capital` | vốn ban đầu (VND) | 200000000 |
| `cash_flows` | nộp (+) / rút (−) giữa kỳ `[{"date":"2026-11-02","amount":100000000}]` | [] |
| `liquidate_date` | ngày kết thúc đầu tư (bán toàn bộ) `"2026-11-30"` | null |
| `withdraw_mode` | khi rút tiền thì bán: `smart`, `prorata`, `all` | prorata |
| `reserve` | quỹ dự phòng giữ tiền mặt từ 02/11 (VND) | 0 |
| `client_event` | mô tả sự kiện (chỉ để hiển thị) | |

Thông số giả định phải ghi rõ "GIẢ ĐỊNH" trong `description`; thông số thật phải ghi nguồn.
""")

# ---------------- tab 5 ----------------
with t5:
    st.subheader("Cách tính – khớp với file Excel BUS520_Group01_Portfolio_Model_Final.xlsx")
    st.markdown("""
**1. Lợi suất và thống kê (sheet Prices → Returns → Stats)**
- Lợi suất ngày: $r_t = P_t / P_{t-1} - 1$ (giá đóng cửa điều chỉnh VNDirect).
- Cửa sổ ước lượng: 3 năm đến 30/09/2026 (745 lợi suất); review dùng 3 năm đến 30/10/2026.
""")
    st.latex(r"E(r_i) = (1+\bar r_i)^{252}-1 \qquad \sigma_i=s_i\sqrt{252} \qquad \beta_i=\frac{Cov(r_i,r_{VNI})}{Var(r_{VNI})}")
    st.markdown("**2. CAPM và định giá (sheet StockScreen, Dashboard)**")
    st.latex(r"k_i = R_f + \beta_i (R_m - R_f) \qquad \frac{PVGO}{P} = 1-\frac{1}{k \cdot P/E}")
    st.markdown("Rf 4,55% (TPCP 15 năm, đấu thầu 8/2026); Rm − Rf 3,72% (Damodaran, 7/2026). Trong dashboard, `er_method = capm` thay E(r) lịch sử bằng k.")
    st.markdown("**3. Danh mục (sheet MonteCarlo, Optimal)**")
    st.latex(r"E(r_p)=\sum w_i E(r_i) \qquad \sigma_p=\sqrt{w^\top \Sigma w},\ \Sigma = Cov_{ngày}\times 252")
    st.latex(r"P(\text{lỗ}>15\%) = \Phi\!\left(\frac{-15\% - E(r_p)}{\sigma_p}\right)")
    st.markdown("""
- Monte Carlo: tỷ trọng ngẫu nhiên RAND()/SUM (2.000 danh mục, cùng số dòng với sheet MonteCarlo; dashboard cố định seed 520).
- Solver/SLSQP: min σ_p với E(r_p) = mục tiêu, Σw = 1, 0 ≤ w ≤ 40%.
- Quy tắc IPS: nếu không danh mục nào đạt mục tiêu mà vẫn thoả σ < giới hạn và P(lỗ>15%) ≤ giới hạn → lấy E(r) cao nhất thoả cả hai; nếu không danh mục nào thoả → GMV và báo ❌.
- Review 02/11: danh mục phương sai nhỏ nhất (GMV) của cùng 4 mã, dữ liệu đến 30/10.

**4. Mô phỏng nắm giữ (sheet Holding)**
- Mua ở giá đóng cửa 01/10, số cổ phiếu nguyên: $n_i=\\lfloor 200tr \\cdot w_i/(1+0{,}15\\%)/P_i \\rfloor$.
- Phí 0,15% mỗi chiều; thuế 0,1% trên giá trị bán; tiền thừa không sinh lãi.
- Review: tính lại số cổ phiếu theo tỷ trọng mới ở giá đóng cửa 02/11.
- Đóng góp mã i = Σ (số cổ phiếu hôm trước × thay đổi giá trong ngày).

**5. Đánh giá hiệu quả (sheet Performance)**
""")
    st.latex(r"HPR=\frac{V_{30/11}}{200tr}-1 \qquad EAR=(1+HPR)^{365/60}-1")
    st.latex(r"Sharpe=\frac{EAR-R_f}{\sigma_p} \quad Treynor=\frac{EAR-R_f}{\beta_{ex}} \quad \alpha_J = EAR-[R_f+\beta_{ex}(R_m-R_f)]")
    st.latex(r"IR=\frac{EAR_p-EAR_{VNI}}{TE},\ TE = sd(r_p-r_{VNI})\sqrt{252} \qquad MDD=\min\left(\frac{V_t}{\max_{s\le t}V_s}-1\right)")
    st.markdown("""
**6. Tiền nộp/rút giữa kỳ (chỉ có trong dashboard, dùng cho kịch bản khách hàng)**
- Nộp thêm: mua thêm theo tỷ trọng hiện hành (nếu đúng ngày review thì gộp vào lần tái cân bằng). Rút: dùng tiền mặt trước, thiếu thì bán đều các mã (phí + thuế).
- Bán hết sớm: bán toàn bộ ở giá đóng cửa ngày đó; kỳ đánh giá (và VN-Index, VN30) cắt tại ngày đó.
- Khi có nộp/rút, HPR là lợi suất theo thời gian (TWR) để loại ảnh hưởng của số tiền khách đưa vào/rút ra:
""")
    st.latex(r"r_t=\frac{V_t-F_t}{V_{t-1}}-1,\quad HPR_{TWR}=\prod(1+r_t)-1,\quad \text{Lãi ròng}=V_{cuối}-\text{Vốn}-\sum F_t")
    st.caption("β_ex = Σ w·β ước lượng trước ngày đầu tư (dùng cho Treynor và Jensen theo hướng dẫn); β_thực = hồi quy lợi suất ngày của danh mục theo VN-Index trong kỳ, chỉ để tham khảo và tách phần thị trường/phần riêng. Treynor của VN-Index và VN30 dùng β hồi quy.")
