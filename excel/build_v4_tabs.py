"""Build the V4 tabs (05/12/2026) as a separate workbook, to be imported into the member's Google Sheet
(BUS520_Group01_Portfolio_Model) with File > Import > Insert new sheet(s). Formulas reproduce scripts/v4_portfolio.py.
Run: uv run --no-project --with pandas --with openpyxl python -I build_v4_tabs.py"""
import os, json, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import ScatterChart, Reference, Series
from openpyxl.utils import get_column_letter as L

H = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H); A = os.path.join(B, "analysis")
P = json.load(open(os.path.join(B, "research", "params_v4.json"), encoding="utf-8"))
S = json.load(open(os.path.join(A, "v4_summary.json"), encoding="utf-8"))
TK = S["tickers"]; n = len(TK); DT = P["dates"]
px = pd.read_csv(os.path.join(B, "data", "prices_oct2026.csv"), index_col=0, parse_dates=True)[TK + ["VNINDEX"]].ffill()
BOLD = Font(bold=True); HDR = PatternFill("solid", fgColor="DDEBF7"); INP = PatternFill("solid", fgColor="FFF2CC"); TITLE = Font(bold=True, size=13)
wb = Workbook()

def header(ws, row, vals, col=1):
    for j, v in enumerate(vals):
        c = ws.cell(row, col + j, v); c.font = BOLD; c.fill = HDR; c.alignment = Alignment(wrap_text=True, vertical="top")

# ---------------- V4_Params
ws = wb.active; ws.title = "V4_Params"
ws["A1"] = "V4 parameters (05/12/2026) - every value has a source published before 01/10/2026"; ws["A1"].font = TITLE
header(ws, 2, ["Parameter", "Value", "What / source", "URL"])
prm = [("Rf", P["rf"]["value"], P["rf"]["what"] + " | " + P["rf"]["source"], P["rf"]["url"]),
       ("Rm - Rf (MRP)", P["mrp"]["value"], P["mrp"]["what"] + " | " + P["mrp"]["source"], P["mrp"]["url"]),
       ("Broker fee per side", P["fees"]["broker_fee"], P["fees"]["note"], P["fees"]["url"]),
       ("Tax on sale value", P["fees"]["sell_tax"], "PIT on securities transfers, 0.1% of sale value", ""),
       ("Target return", P["constraints"]["target"], "IPS (group decision 05/12/2026)", ""),
       ("Sigma max", P["constraints"]["sigma_max"], "IPS: sigma < 25%", ""),
       ("Shortfall loss", P["constraints"]["shortfall_loss"], "IPS: loss > 15% in one year ...", ""),
       ("Shortfall probability max", P["constraints"]["shortfall_prob_max"], "... with probability <= 15%", ""),
       ("Max weight per stock", P["constraints"]["max_weight"], "IPS", ""),
       ("Min weight per stock", P["constraints"]["min_weight"], P["constraints"]["min_weight_note"], ""),
       ("Liquidity threshold (bn VND/day)", P["constraints"]["liquidity_bn"], P["constraints"]["liquidity_note"], ""),
       ("Capital (VND)", 200_000_000, "Client brief; 100% in stocks (Week 5 method, no bank deposit)", ""),
       ("Trading days per year", 252, "Week 5 Excel", "")]
for i, r in enumerate(prm):
    for j, v in enumerate(r): ws.cell(3 + i, 1 + j, v)
    ws.cell(3 + i, 2).fill = INP
PR = {k: f"V4_Params!$B${3 + i}" for i, k in enumerate(["rf", "mrp", "fee", "tax", "target", "smax", "sloss", "sprob", "wmax", "wmin", "liq", "cap", "td"])}
ws.cell(17, 1, "Excluded stocks: " + "; ".join(f"{k} - {v}" for k, v in P["constraints"]["excluded_stocks"].items()))
ws.cell(18, 1, "Review 02/11/2026 (client pregnancy): " + P["constraints"]["review_rule"])
ws.cell(19, 1, "Dates: estimation 01/10/2023-30/09/2026 (3 years daily); invest at the 01/10/2026 close; review at the 02/11/2026 close with data to 30/10/2026; evaluation to 30/11/2026.")
for c, w in zip("ABCD", [28, 12, 110, 60]): ws.column_dimensions[c].width = w

# ---------------- V4_Screen
sc = pd.read_csv(os.path.join(A, "v4_screen.csv"), index_col=0)
cols = ["Macro sector", "Sector", "P/E", "P/E 5Y avg", "ROE (%)", "EPS growth YoY (%)", "D/E", "Value traded 20D (bn)", "Beta (3y vs VN-Index)", "k (%)",
        "No-growth P/E = 1/k", "PVGO share of price (%)", "P/E vs own 5Y", "Normalised P/E vs own 5Y", "Quality pass", "Quality failed", "Undervalued", "Undervalued failed",
        "Hist. return (%/yr)", "Hist. sigma (%/yr)"]
sc = sc.sort_values(["Macro sector", "Quality pass", "Undervalued"], ascending=[True, False, False])[cols]
ws = wb.create_sheet("V4_Screen"); ws["A1"] = "Step 3 screen: top-200 HOSE stocks in the 4 macro sectors (ratios at 30/09/2026, statements to 30/06/2026). Candidates = Quality pass AND Undervalued."; ws["A1"].font = TITLE
ws["A2"] = "Quality: EPS>0, ROE>=10%, 20-day value traded >= 9bn, D/E<=1.5, not excluded (POW: coal ~30% of output; PVT: oil & gas tanker shipping, a sector avoided in step 2). Undervalued: P/E < own 5Y avg, normalised P/E < own 5Y avg, PVGO share = 1 - 1/(k*PE) <= 50%, EPS growth > 0; k = Rf + beta*MRP."
header(ws, 3, ["Code"] + cols)
for i, (code, r) in enumerate(sc.iterrows()):
    ws.cell(4 + i, 1, code)
    for j, c in enumerate(cols):
        v = r[c]; ws.cell(4 + i, 2 + j, None if pd.isna(v) else (round(float(v), 4) if isinstance(v, float) else (bool(v) if str(v) in ("True", "False") else v)))
    if r["Quality pass"] and r["Undervalued"]:
        for j in range(len(cols) + 1): ws.cell(4 + i, 1 + j).fill = INP
ws.column_dimensions["B"].width = 34; ws.freeze_panes = "B4"

# ---------------- V4_Combos
cb = pd.read_csv(os.path.join(A, "v4_combos.csv")); mr = pd.read_csv(os.path.join(A, "v4_maxret.csv"))
ws = wb.create_sheet("V4_Combos"); ws["A1"] = "All 4-stock combinations of the 6 candidates with >= 3 sectors: minimum sigma at E(r) = 15% (weights 0-40%), sorted; OK = sigma < 25% and P(loss>15%) <= 15%"; ws["A1"].font = TITLE
header(ws, 2, list(cb.columns))
for i, r in enumerate(cb.itertuples(index=False)):
    for j, v in enumerate(r): ws.cell(3 + i, 1 + j, None if pd.isna(v) else (bool(v) if isinstance(v, (bool,)) else v))
r0 = 5 + len(cb); ws.cell(r0, 1, "Highest attainable E(r) within sigma < 25% and the shortfall limit, per combination").font = BOLD
header(ws, r0 + 1, list(mr.columns))
for i, r in enumerate(mr.itertuples(index=False)):
    for j, v in enumerate(r): ws.cell(r0 + 2 + i, 1 + j, None if pd.isna(v) else v)
ws.column_dimensions["A"].width = 22

# ---------------- V4_Data (daily prices 01/10/2023 - 30/10/2026, returns as formulas)
d = px.loc["2023-10-01":DT["review_data"]]
ws = wb.create_sheet("V4_Data"); header(ws, 1, ["Date"] + [f"{t} price (adj., thousand VND)" for t in TK] + ["VN-Index"] + [f"r {t}" for t in TK] + ["r VN-Index"])
for i, (dt, row) in enumerate(d.iterrows()):
    rr = 2 + i; ws.cell(rr, 1, dt.date()).number_format = "dd/mm/yyyy"
    for j, v in enumerate(row.values): ws.cell(rr, 2 + j, float(v))
    if i > 0:
        for j in range(n + 1): c = L(2 + j); ws.cell(rr, 2 + n + 1 + j, f"={c}{rr}/{c}{rr - 1}-1")
row_of = {dt: 2 + i for i, dt in enumerate(d.index)}
f_first = row_of[d.index[1]]; f_last = row_of[d.loc[:DT["estimation"][1]].index[-1]]
rv = d.loc["2023-10-31":]; r_first = row_of[rv.index[1]]; r_last = row_of[rv.index[-1]]
ws.freeze_panes = "B2"; ws.column_dimensions["A"].width = 12
RC = [L(2 + n + 1 + j) for j in range(n + 1)]  # return columns, last = VN-Index

# ---------------- V4_Optimal (formation + CAL + review), all formulas except optimiser weights
ws = wb.create_sheet("V4_Optimal")
F = S["formation"]; R = S["review"]
def stats_block(top, a, b, title):
    ws.cell(top, 1, title).font = TITLE
    header(ws, top + 1, ["", *TK])
    lab = ["Mean daily return", "E(r) annual = (1+mean)^252-1", "Sigma annual = STDEV.S*SQRT(252)", "Beta vs VN-Index (SLOPE)", "CAPM k = Rf + beta*MRP"]
    for i, l in enumerate(lab): ws.cell(top + 2 + i, 1, l)
    for j in range(n):
        c, col = RC[j], L(2 + j); rng = f"V4_Data!{c}{a}:{c}{b}"; mk = f"V4_Data!{RC[-1]}{a}:{RC[-1]}{b}"
        ws[f"{col}{top + 2}"] = f"=AVERAGE({rng})"; ws[f"{col}{top + 3}"] = f"=(1+{col}{top + 2})^{PR['td']}-1"
        ws[f"{col}{top + 4}"] = f"=_xlfn.STDEV.S({rng})*SQRT({PR['td']})"; ws[f"{col}{top + 5}"] = f"=SLOPE({rng},{mk})"
        ws[f"{col}{top + 6}"] = f"={PR['rf']}+{col}{top + 5}*{PR['mrp']}"
    ws.cell(top + 8, 1, "Covariance matrix (annual) = COVARIANCE.S*252").font = BOLD; header(ws, top + 9, ["", *TK])
    for i in range(n):
        ws.cell(top + 10 + i, 1, TK[i]).font = BOLD
        for j in range(n):
            ws.cell(top + 10 + i, 2 + j, f"=_xlfn.COVARIANCE.S(V4_Data!{RC[i]}{a}:{RC[i]}{b},V4_Data!{RC[j]}{a}:{RC[j]}{b})*{PR['td']}")
    return {"mu": f"$B${top + 3}:${L(1 + n)}${top + 3}", "beta": f"$B${top + 5}:${L(1 + n)}${top + 5}", "cov": top + 10}
def port_block(top, title, w, st, note=""):
    ws.cell(top, 1, title).font = BOLD; ws.cell(top, 2 + n, note)
    ws.cell(top + 1, 1, "Weights (solver output, see note)")
    for j in range(n): c = ws.cell(top + 1, 2 + j, round(float(w[TK[j]]), 6)); c.fill = INP
    ws.cell(top + 2, 1, "Sum of weights"); ws.cell(top + 2, 2, f"=SUM(B{top + 1}:{L(1 + n)}{top + 1})")
    ws.cell(top + 3, 1, "E(r)"); ws.cell(top + 3, 2, f"=SUMPRODUCT(B{top + 1}:{L(1 + n)}{top + 1},{st['mu']})")
    # sigma = sqrt(sum_i w_i * sum_j cov_ij w_j), helper cells in row top+7
    ws.cell(top + 7, 1, "helper: (Cov x w)_i")
    for i in range(n): ws.cell(top + 7, 2 + i, f"=SUMPRODUCT(B{st['cov'] + i}:{L(1 + n)}{st['cov'] + i},$B${top + 1}:${L(1 + n)}${top + 1})")
    ws.cell(top + 4, 1, "Sigma"); ws.cell(top + 4, 2, f"=SQRT(SUMPRODUCT(B{top + 1}:{L(1 + n)}{top + 1},B{top + 7}:{L(1 + n)}{top + 7}))")
    ws.cell(top + 5, 1, "P(loss > 15% in 1 yr) = NORM.DIST(-15%, E, sigma)"); ws.cell(top + 5, 2, f"=_xlfn.NORM.DIST(-{PR['sloss']},B{top + 3},B{top + 4},TRUE)")
    ws.cell(top + 6, 1, "Beta_p = SUMPRODUCT(w, beta)"); ws.cell(top + 6, 2, f"=SUMPRODUCT(B{top + 1}:{L(1 + n)}{top + 1},{st['beta']})")
    return {"E": f"B{top + 3}", "s": f"B{top + 4}", "b": f"B{top + 6}"}
ws["A1"] = "V4 optimal portfolio - lecturer's Week 5 method: frontier point with E(r) = client target (15%) and minimum sigma; weights 0-40%; 100% stocks"; ws["A1"].font = TITLE
ws["A2"] = "Weights in yellow come from the optimiser (scripts/v4_portfolio.py, SLSQP = Excel Solver: minimise sigma s.t. E(r)=15%, sum=1, 0<=w<=40%). Everything else is a formula; check: E(r) = 15.00%, sigma < 25%."
st = stats_block(4, f_first, f_last, "Formation inputs: 3-year daily returns 01/10/2023 - 30/09/2026")
t = 4 + 10 + n + 2
main = port_block(t, "MAIN RESULT: minimum sigma at E(r) = 15%", F["weights"], st, "Solver: min sigma, E(r)=target")
ws.cell(t + 8, 1, "Checks: E(r)=target, sigma<25%, P(loss)<=15%"); ws.cell(t + 8, 2, f'=IF(AND(ABS({main["E"]}-{PR["target"]})<0.0001,{main["s"]}<{PR["smax"]},B{t + 5}<={PR["sprob"]}),"PASS","FAIL")')
ws.cell(t + 9, 1, "CAPM reality check: Rf + beta_p*MRP"); ws.cell(t + 9, 2, f"={PR['rf']}+{main['b']}*{PR['mrp']}")
t2 = t + 11
mv = port_block(t2, "Global minimum-variance portfolio (weights 0-40%)", F["min_var"]["weights"], st, "Solver: min sigma")
t3 = t2 + 9
mx = port_block(t3, "Highest E(r) within sigma < 25% (the 15% target is attainable)", F["max_E_within_limits"]["weights"], st, "Solver: max E(r) s.t. sigma < 25%")
t4 = t3 + 10
st1 = stats_block(t4, r_first, r_last, "REVIEW 02/11/2026: re-estimated with 3-year data 31/10/2023 - 30/10/2026")
t5 = t4 + 10 + n + 2
old1 = port_block(t5, "Review: formation weights re-estimated with data to 30/10", F["weights"], st1, "Same weights as 01/10")
t6 = t5 + 9
gmv1 = port_block(t6, "Review: global minimum-variance point (client pregnancy -> lowest risk on the frontier)", R["weights"], st1, "Solver: min sigma")
ws.cell(t6 + 8, 1, "New expected return of the reviewed portfolio (rounded down to 0.5%)"); ws.cell(t6 + 8, 2, f"=ROUNDDOWN({gmv1['E']}*200,0)/200")
REV_Y = None
ws.column_dimensions["A"].width = 58
for c in range(2, 3 + n): ws.column_dimensions[L(c)].width = 13
for row in ws.iter_rows(min_row=4, max_row=ws.max_row, min_col=2, max_col=1 + n):
    for c in row:
        if isinstance(c.value, (str, float)) and not (isinstance(c.value, str) and not c.value.startswith("=")): c.number_format = "0.00%"
OPT = {"main_b": f"V4_Optimal!{main['b']}", "check": f"V4_Optimal!B{t + 8}", "E": f"V4_Optimal!{main['E']}", "s": f"V4_Optimal!{main['s']}",
       "P": f"V4_Optimal!B{t + 5}", "capm": f"V4_Optimal!B{t + 9}", "minv": f"V4_Optimal!{mv['s']}", "maxE": f"V4_Optimal!{mx['E']}",
       "rev_E": f"V4_Optimal!{gmv1['E']}", "rev_s": f"V4_Optimal!{gmv1['s']}", "old_s": f"V4_Optimal!{old1['s']}"}
# percentage formats for the cells holding labels in col A rows
for r in range(1, ws.max_row + 1):
    lab = str(ws.cell(r, 1).value or "")
    if lab.startswith(("Beta", "Sharpe", "helper", "Sum of")) or "SLOPE" in lab:
        for c in range(2, 2 + n): ws.cell(r, c).number_format = "0.0000"
for r in [4 + 2, t4 + 2]:
    for c in range(2, 2 + n): ws.cell(r, c).number_format = "0.0000%"

# ---------------- V4_Frontier
sim = pd.read_csv(os.path.join(A, "v4_simulation.csv")); fr = pd.read_csv(os.path.join(A, "v4_frontier.csv"))
ws = wb.create_sheet("V4_Frontier")
ws["A1"] = "Random-weight portfolios (Week 5 style: w = RAND/SUM(RAND), 5,000 draws, seed 520, stored as values) and the exact frontier with weights 0-40%"; ws["A1"].font = TITLE
header(ws, 3, list(fr.columns))
for i, r in enumerate(fr.itertuples(index=False)):
    for j, v in enumerate(r): ws.cell(4 + i, 1 + j, float(v)).number_format = "0.00%"
fe = 3 + len(fr)
ws.cell(fe + 2, 1, "Chosen point (E = 15%)").font = BOLD; ws.cell(fe + 3, 1, f"={OPT['E']}"); ws.cell(fe + 3, 2, f"={OPT['s']}")
ws.cell(fe + 3, 1).number_format = ws.cell(fe + 3, 2).number_format = "0.00%"
sc0 = len(fr.columns) + 2
header(ws, 3, list(sim.columns), col=sc0)
for i, r in enumerate(sim.itertuples(index=False)):
    for j, v in enumerate(r): ws.cell(4 + i, sc0 + j, bool(v) if isinstance(v, (bool,)) or str(v) in ("True", "False") else float(v))
ch = ScatterChart(); ch.title = "V4 frontier: " + ", ".join(TK) + " (data to 30/09/2026)"; ch.x_axis.title = "Sigma"; ch.y_axis.title = "E(r)"; ch.style = 13
sx = Reference(ws, min_col=sc0 + 1 + n + 1, min_row=4, max_row=3 + len(sim)); sy = Reference(ws, min_col=sc0 + 1 + n, min_row=4, max_row=3 + len(sim))
s1 = Series(sy, sx, title="Random portfolios"); s1.marker.symbol = "circle"; s1.marker.size = 2; s1.graphicalProperties.line.noFill = True
fx = Reference(ws, min_col=2, min_row=4, max_row=fe); fy = Reference(ws, min_col=1, min_row=4, max_row=fe)
s2 = Series(fy, fx, title="Frontier (0-40%)"); s2.marker.symbol = "none"
px_ = Reference(ws, min_col=2, min_row=fe + 3); py_ = Reference(ws, min_col=1, min_row=fe + 3)
s3 = Series(py_, px_, title="Chosen: E=15%, min sigma"); s3.marker.symbol = "diamond"; s3.marker.size = 10; s3.graphicalProperties.line.noFill = True
for s_ in (s1, s2, s3): ch.series.append(s_)
ch.width, ch.height = 22, 13; ws.add_chart(ch, f"A{fe + 6}")

# ---------------- V4_Holding (01/10 - 30/11/2026) and performance
h = px.loc[DT["invest"]:DT["end"]]; hm = pd.read_csv(os.path.join(A, "v4_holdings_main.csv"), index_col=0, parse_dates=True)
ws = wb.create_sheet("V4_Holding")
ws["A1"] = "Holding 01/10 - 30/11/2026: buy at 01/10 close (fee 0.15%), review trade at 02/11 close to the minimum-variance weights (fee 0.15% + 0.1% tax on sales); leftover cash from rounding earns nothing"; ws["A1"].font = TITLE
cols = ["Date"] + [f"{t} price (VND)" for t in TK] + [f"{t} shares" for t in TK] + ["Equity value", "Cash (from script)", "Total value", "VN-Index",
        "r portfolio", "r VN-Index", "r port - r VNI", "Running max", "Drawdown"]
header(ws, 3, cols); top = 4; last = top + len(h) - 1
cE, cD, cT, cV, cR, cM, cX, cRM, cDD = [L(2 + 2 * n + k) for k in range(9)]
rev_day = pd.Timestamp(S["review_day"])
for i, (dt, row) in enumerate(h.iterrows()):
    rr = top + i; ws.cell(rr, 1, dt.date()).number_format = "dd/mm/yyyy"
    for j, t_ in enumerate(TK):
        ws.cell(rr, 2 + j, float(row[t_]) * 1000); ws.cell(rr, 2 + n + j, float(hm.loc[dt, f"sh_{t_}"]))
    ws[f"{cE}{rr}"] = f"=SUMPRODUCT(B{rr}:{L(1 + n)}{rr},{L(2 + n)}{rr}:{L(1 + 2 * n)}{rr})"
    ws[f"{cD}{rr}"] = float(hm.loc[dt, "Cash"]); ws[f"{cT}{rr}"] = f"={cE}{rr}+{cD}{rr}"; ws[f"{cV}{rr}"] = float(row["VNINDEX"])
    ws[f"{cRM}{rr}"] = f"={cT}{rr}" if i == 0 else f"=MAX({cRM}{rr - 1},{cT}{rr})"; ws[f"{cDD}{rr}"] = f"={cT}{rr}/{cRM}{rr}-1"
    if i > 0:
        ws[f"{cR}{rr}"] = f"={cT}{rr}/{cT}{rr - 1}-1"; ws[f"{cM}{rr}"] = f"={cV}{rr}/{cV}{rr - 1}-1"; ws[f"{cX}{rr}"] = f"={cR}{rr}-{cM}{rr}"
    for c in (cR, cM, cX, cDD): ws[f"{c}{rr}"].number_format = "0.00%"
    for c in [cE, cD, cT] + [L(2 + j) for j in range(n)]: ws[f"{c}{rr}"].number_format = "#,##0"
mc = 2 + 2 * n + 10; M = L(mc); V = L(mc + 1)
ws.cell(3, mc, "Performance 01/10 - 30/11/2026 (lecturer, Week 6)").font = TITLE
met = [("Days held", f"=A{last}-A{top}"),
       ("Start value (after buy fees)", f"={cT}{top}"), ("End value 30/11", f"={cT}{last}"),
       ("HPR portfolio", f"={cT}{last}/{cT}{top}-1"), ("EAR portfolio = (1+HPR)^(365/days)-1", f"=(1+{V}7)^(365/{V}4)-1"),
       ("Volatility = STDEV.S(daily r)*SQRT(252)", f"=_xlfn.STDEV.S({cR}{top + 1}:{cR}{last})*SQRT({PR['td']})"),
       ("Realised beta = SLOPE(r port, r VNI)", f"=SLOPE({cR}{top + 1}:{cR}{last},{cM}{top + 1}:{cM}{last})"),
       ("Sharpe = (EAR - Rf)/volatility", f"=({V}8-{PR['rf']})/{V}9"), ("Treynor = (EAR - Rf)/beta", f"=({V}8-{PR['rf']})/{V}10"),
       ("Beta_p ex-ante = SUMPRODUCT(w, beta) at 30/09", f"={OPT['main_b']}"),
       ("Jensen alpha = EAR - [Rf + beta_p*(Rm-Rf)]", f"={V}8-({PR['rf']}+{V}13*{PR['mrp']})"),
       ("HPR VN-Index", f"={cV}{last}/{cV}{top}-1"), ("EAR VN-Index", f"=(1+{V}15)^(365/{V}4)-1"),
       ("Tracking error = STDEV.S(r port - r VNI)*SQRT(252)", f"=_xlfn.STDEV.S({cX}{top + 1}:{cX}{last})*SQRT({PR['td']})"),
       ("Information ratio = (EAR port - EAR VNI)/TE", f"=({V}8-{V}16)/{V}17"), ("Max drawdown", f"=MIN({cDD}{top}:{cDD}{last})"),
       ("Excess return vs VN-Index (HPR, pp)", f"={V}7-{V}15"),
       ("HPR without the review (counterfactual, from script)", S["performance"]["No review (counterfactual)"]["HPR (%)"] / 100),
       ("Review effect = HPR with review - without", f"={V}7-{V}21"),
       ("Python check (v4_summary.json): HPR", S["performance"]["Portfolio (with review)"]["HPR (%)"] / 100),
       ("Python check: Jensen alpha", S["performance"]["Portfolio (with review)"]["Jensen alpha, lecturer (%)"] / 100)]
for i, (l, f) in enumerate(met):
    ws.cell(4 + i, mc, l); c = ws.cell(4 + i, mc + 1, f)
    c.number_format = "#,##0" if i in (0, 1, 2) else ("0.000" if i in (6, 7, 9, 14) else "0.00%")
r_ = 4 + len(met) + 1
ws.cell(r_, mc, "Review trade 02/11 (from script)").font = BOLD
for k, v in S["trades"][0].items():
    if k == "shares after": continue
    r_ += 1; ws.cell(r_, mc, k); ws.cell(r_, mc + 1, v).number_format = "#,##0"
r_ += 2; ws.cell(r_, mc, "Per-stock HPR 01/10-30/11").font = BOLD
for t_ in TK: r_ += 1; ws.cell(r_, mc, t_); ws.cell(r_, mc + 1, f"=INDEX(B{top}:{L(1 + n)}{last},{len(h)},{TK.index(t_) + 1})/INDEX(B{top}:{L(1 + n)}{last},1,{TK.index(t_) + 1})-1").number_format = "0.00%"
ws.column_dimensions[M].width = 52; ws.column_dimensions[V].width = 16; ws.freeze_panes = "B4"
MET_ROW = {l: 4 + i for i, (l, _) in enumerate(met)}

out = os.path.join(H, "BUS520_Group01_V4_tabs.xlsx"); wb.save(out)
json.dump({"opt": OPT, "met_col": V, "met_rows": MET_ROW}, open(os.path.join(H, "v4_cellmap.json"), "w"), indent=1)
print("saved", out, "rows", f_first, f_last, r_first, r_last)
