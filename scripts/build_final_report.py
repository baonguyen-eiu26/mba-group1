"""Final report (BMP-NT2-MWG-HPG) in the group's format.
Run from other/: uv run --no-project --with python-docx python -I -X utf8 scripts/build_final_report.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from docx_kit import Kit

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(B, "analysis", "v4_summary.json"), encoding="utf-8"))
F, R, P = S["formation"], S["review"], S["performance"]
TK = S["tickers"]
pct = lambda x, d=1: f"{x * 100:.{d}f}%"
sp = lambda x, d=1: f"{x * 100:+.{d}f}%"
PF, NR, VI, V3 = P["Portfolio (with review)"], P["No review (counterfactual)"], P["VN-Index"], P["VN30"]
FIG = os.path.join(B, "final", "fig")

k = Kit(os.path.join(B, "templates", "TPL_BUS520_Group01_Report.docx"), keep=8, body_sz=24, cell_sz=18)
W = 9026

# ---------------- Executive summary ----------------
k.h("Executive Summary")
k.para("We manage VND 200 million for a newly married couple (both 32) who want 15% a year over two years to fund "
       "their first child. Following the course method, the portfolio is 100% Vietnamese listed shares and its weights "
       "are the point on the efficient frontier with an expected return of 15% and the lowest volatility, subject to a "
       "volatility limit of 25%, a probability of losing more than 15% in a year of at most 15%, and at most 40% in any "
       "stock.")
k.para("Four macro factors visible by 30 September 2026 – public investment, domestic consumption, industrial output "
       "and exports – pointed to steel and construction materials, retail, power and ports. A quality and valuation "
       "screen (P = E/k + PVGO) of 52 large HOSE stocks left six candidates. Of the nine eligible four-stock "
       "combinations, BMP–NT2–MWG–HPG reaches 15% with the lowest volatility (21.3%): BMP 24.0%, NT2 34.9%, "
       "MWG 9.8%, HPG 31.2%.")
k.para("At the 2 November review the clients announced a pregnancy, so the objective moved to the minimum-variance "
       "portfolio of the same four stocks (BMP 21.2%, NT2 36.3%, MWG 9.8%, HPG 32.7%). Third-quarter results "
       "supported all four holdings.")
k.para(f"From 1 October to 30 November 2026 the portfolio returned {sp(PF['HPR (%)'] / 100, 2)} after all fees and "
       f"taxes, while the VN-Index fell {abs(VI['HPR (%)']):.2f}% and the VN30 fell {abs(V3['HPR (%)']):.2f}%. "
       f"It beat both benchmarks on every risk-adjusted measure (Sharpe {PF['Sharpe']:.2f} against "
       f"{VI['Sharpe']:.2f}; Jensen's alpha {sp(PF['Jensen alpha, lecturer (%)'] / 100)}; information ratio "
       f"{PF['Information ratio vs VN-Index']:.2f}). NT2 produced almost all of the gain. We recommend holding the "
       "four stocks for the remaining 22 months.")

# ---------------- 1. IPS ----------------
k.h("1. Client Understanding and Investment Policy Statement")
k.para("The clients are office employees with a stable combined income of about VND 600 million a year and no debt. "
       "The VND 200 million entrusted is about four months of income and is not needed for living expenses; the gains "
       "will pay for childbirth and the principal will be reinvested. Because the capital is small relative to income "
       "and the goal is flexible, both their ability and willingness to bear risk are above average.")
k.table([["IPS element", "Policy"],
         ["Return objective", "Total return, 15% a year (about VND 64.5 million over two years); desired rather than "
          "required. If 15% is not attainable within the limits, the target becomes the highest attainable return"],
         ["Risk objective", "Above-average tolerance; portfolio σ < 25% a year; P(loss > 15% in one year) ≤ 15%"],
         ["Time horizon", "Two years (Oct 2026 – Sep 2028); for this assignment, evaluation 1 Oct – 30 Nov 2026 with a "
          "review on 2 Nov 2026"],
         ["Liquidity", "No withdrawals planned; each stock must trade at least VND 9 bn a day (20-day average)"],
         ["Legal and regulatory", "HOSE-listed shares only; long-only, no margin"],
         ["Taxes and costs", "0.1% personal income tax on each sale; brokerage 0.15% per side [30][31]"],
         ["ESG / ethical preferences", "Negative (exclusion) ESG screen: no tobacco, gambling, coal mining or coal-fired power, residential real-estate developers"],
         ["Allocation", "100% shares; 4 stocks in 3–4 sectors, at most 2 per sector; 0–40% per stock; weights = "
          "frontier point with E(r) = 15% and minimum σ"],
         ["Benchmarks and inputs", "VN-Index (primary), VN30 (secondary); Rf = 4.55% (15-year government bond, August "
          "2026 auction) [28]; Rm − Rf = 3.72% (Damodaran, July 2026) [29]"]], [2600, 6426])
k.caption("Table 1. Summary of the Investment Policy Statement.")
k.para("**Why Vietnam.** The clients' goal is in VND, so a domestic portfolio carries no currency mismatch, and as "
       "individual investors they can trade HOSE shares directly at low cost. The market also offered a structural "
       "catalyst: FTSE Russell's upgrade of Vietnam to Secondary Emerging status took effect on 21 September 2026 [1], "
       "and GDP grew 9.01% in the first nine months of 2026 [2].")

# ---------------- 2. Market and sectors ----------------
k.h("2. Market Analysis and Sector Selection")
k.h("2.1 Global environment and Vietnam's position", 2)
k.para("The global backdrop turned less supportive in the third quarter of 2026. The US Federal Reserve raised its "
       "policy rate by 25 basis points to 3.75–4.00% on 16 September, and the ECB and the Bank of Japan also tightened "
       "[3]. Higher global yields pressure the dong and foreign portfolio flows; foreign investors were net sellers on "
       "HOSE in September despite the FTSE upgrade [4]. Trade, by contrast, remained a strength: exports rose 30.4% "
       "year on year in the third quarter and the trade balance returned to surplus in September [5]. Registered FDI "
       "reached USD 50.36 billion in nine months (+76.4%), and disbursed FDI USD 21.07 billion (+12.1%), the highest "
       "in five years [6]. The US Section 301 tariff of 12.5% hits textiles, wood and seafood harder than electronics "
       "[15].")
k.h("2.2 From macro factors to sectors", 2)
k.para("Following the course approach, we identified the domestic factors with the clearest effect on earnings, using "
       "news published between June and September 2026, and mapped each to the sectors that benefit (Table 2).")
k.table([["Factor", "Evidence (published before 1 Oct 2026)", "Sector"],
         ["Public investment", "VND 540,597 bn disbursed by 17 Sep, 52.9% of plan [7]; 395 km of new expressway in H1 "
          "[8]; construction-steel consumption +19% in H1 [9]", "Steel and construction materials"],
         ["Domestic consumption", "Retail sales and services +13.3% in 8 months [10]; international arrivals +14.4% "
          "[11]; 30% tax cut for household businesses from 24 Aug [12]", "Retail"],
         ["Industrial output and power demand", "Industrial production +11.9% in 8 months [13]; electricity output "
          "+9.3% [14]", "Power"],
         ["Exports and FDI", "Exports USD 374.8 bn in 8 months (+22.4%); disbursed FDI USD 17.25 bn, a five-year high "
          "[13]", "Ports and logistics"]], [2000, 4826, 2200])
k.caption("Table 2. Macro factors and the sectors they favour.")
k.para("**Sectors avoided.** Banks, securities and real estate: average lending rates rose to 8.4–10.7% in August [16] "
       "and non-performing loans at 27 listed banks increased [17]; residential developers are also excluded by the "
       "IPS. Oil and gas: Brent at USD 105 on 29 September [18] reflected a geopolitical spike around Hormuz rather "
       "than a stable trend, so the sector, including the tanker operator PVT, was left out.")
k.para("The group's 13-sector scorecard (valuation against history, ROE, earnings growth and macro tailwind; Appendix A) "
       "points the same way: steel, retail and power rank highest among investable sectors, while construction ranks "
       "first but has no stock large enough to invest in.")
k.h("2.3 Market performance across regions and sectors", 2)
k.para("Table 2a compares markets over the year to 30 September 2026, the last close before our investment date. The "
       "VN-Index rose 6.4% in VND (8.4% in USD): ahead of China, Hong Kong, India and Indonesia, but well behind Korea, "
       "Taiwan and the S&P 500. Over three years it returned 17.5% a year with 18.6% volatility (Sharpe 0.70). Table 2b "
       "shows that our sectors mostly lagged: retail was the only one above the index (+12.3%), while electricity (−4.1%), "
       "construction materials (−15.0%) and steel (−30.8%) fell. Our choice therefore rests on the forward-looking drivers "
       "in Table 2, not on past momentum; steel and construction are contrarian positions after a weak year [32][33].")
k.table([["Market (index)", "1Y, local", "1Y, USD", "3Y return p.a.", "3Y σ", "Sharpe"],
         ["Vietnam (VN-Index)", "6.4%", "8.4%", "17.5%", "18.6%", "0.70"],
         ["Vietnam (VN30)", "2.3%", "4.2%", "20.3%", "19.2%", "0.82"],
         ["United States (S&P 500)", "14.4%", "14.4%", "22.8%", "15.0%", "1.21"],
         ["Japan (Nikkei 225)", "48.6%", "39.6%", "33.6%", "26.1%", "1.11"],
         ["South Korea (KOSPI)", "99.7%", "106.5%", "51.6%", "35.4%", "1.33"],
         ["Taiwan (TAIEX)", "85.7%", "77.4%", "49.4%", "23.9%", "1.87"],
         ["Singapore (STI)", "32.0%", "33.3%", "21.8%", "11.9%", "1.45"],
         ["China (Shanghai Composite)", "−1.0%", "5.1%", "9.0%", "16.2%", "0.28"],
         ["Hong Kong (Hang Seng)", "−8.3%", "−9.1%", "14.8%", "23.2%", "0.44"],
         ["India (BSE Sensex)", "−9.7%", "−16.4%", "4.3%", "13.3%", "−0.02"],
         ["Indonesia (Jakarta Composite)", "−24.7%", "−29.8%", "−2.7%", "19.7%", "−0.37"],
         ["Emerging markets (EEM ETF, USD)", "25.1%", "25.1%", "23.3%", "20.1%", "0.93"]],
        [3226, 1100, 1100, 1300, 1100, 1200], right=(1, 2, 3, 4, 5), bold_rows=(1,), fill_rows={1: "deeaf6"})
k.caption("Table 2a. Equity markets, 30/09/2025–30/09/2026 (price indices; 3-year statistics from daily returns, "
          "(1 + mean)^252 − 1; Sharpe uses Rf 4.55% and is indicative outside Vietnam).")
k.table([["Vietnam sector (equal-weight, top-200 HOSE)", "Macro factor", "Stock", "1Y", "3Y return p.a.", "3Y σ"],
         ["General retailers (9 stocks)", "Consumption", "MWG", "12.3%", "13.3%", "19.3%"],
         ["Electricity (13 stocks)", "Power demand", "NT2", "−4.1%", "8.1%", "11.7%"],
         ["Construction and materials (12 stocks)", "Public investment", "BMP", "−15.0%", "11.2%", "19.7%"],
         ["Industrial metals – steel (3 stocks)", "Public investment", "HPG", "−30.8%", "−2.1%", "29.2%"],
         ["Ports and logistics (15 stocks)", "Exports and FDI", "–", "−2.2%", "12.6%", "17.3%"],
         ["VN-Index", "", "", "6.4%", "17.5%", "18.6%"]],
        [3426, 1800, 800, 900, 1200, 900], right=(3, 4, 5), bold_rows=(6,))
k.caption("Table 2b. Performance of the macro-factor sectors to 30/09/2026 (full list of 22 sectors in "
          "analysis/step2_sectors_2026.csv).")
k.picture(os.path.join(FIG, "fig0_market_perf.png"), 16)
k.caption("Figure 1. One-year return of regional equity markets and Vietnamese sectors to 30/09/2026.")

# ---------------- 3. Stocks and portfolio ----------------
k.h("3. Stock Selection and Portfolio Construction")
k.h("3.1 Screening for quality and value", 2)
k.para("We screened the 52 top-200 HOSE stocks in the four sectors with point-in-time data at 30 September 2026. "
       "**Quality:** EPS > 0, ROE ≥ 10%, debt/equity ≤ 1.5, average value traded ≥ VND 9 bn a day and not excluded; "
       "12 stocks passed. **Value (Week 6):** the price is split into the no-growth value and the present value of "
       "growth opportunities, P = E/k + PVGO, with k = Rf + β(Rm − Rf). The share of the price that depends on growth "
       "is PVGO/P = 1 − 1/(k × P/E). A stock is undervalued when its P/E is below its own five-year average, its P/E "
       "on three-year average EPS is also below that average (earnings are not at a cyclical peak), PVGO/P ≤ 50% and "
       "EPS is growing.")
k.para("All five ports and logistics stocks that passed the quality test failed here (VOS and HAH had falling EPS; "
       "PVP and GMD were expensive on average EPS; VTP was expensive), so that sector dropped out. The liquidity "
       "threshold of VND 9 bn is a group judgement: at 10 bn no combination reached 15% within the volatility limit, "
       "while at 9 bn the largest position (VND 80 million) is still under 1% of a day's trading.")
k.table([["Stock", "Sector", "P/E", "5-yr avg P/E", "ROE", "EPS growth", "β", "k", "PVGO/P", "Value traded (bn/day)"],
         ["BMP", "Building materials", "9.1x", "11.3x", "42.6%", "+12.8%", "0.62", "6.9%", "−60%", "9.9"],
         ["HPG", "Steel", "7.3x", "26.3x", "17.2%", "+57.1%", "0.97", "8.2%", "−67%", "372.2"],
         ["PC1", "Construction / energy", "7.4x", "21.1x", "13.0%", "+136.3%", "1.09", "8.6%", "−58%", "31.8"],
         ["MWG", "Retail", "10.8x", "46.2x", "28.7%", "+105.0%", "1.20", "9.0%", "−2%", "175.6"],
         ["DGW", "Retail / distribution", "12.0x", "18.2x", "23.5%", "+71.1%", "1.25", "9.2%", "9%", "96.6"],
         ["NT2", "Power (gas)", "5.1x", "19.7x", "25.9%", "+160.3%", "0.76", "7.4%", "−168%", "11.0"]],
        [700, 1726, 650, 850, 750, 900, 550, 650, 850, 1400], right=range(2, 10))
k.caption("Table 3. The six undervalued candidates at 30 September 2026 (Excel sheet StockScreen).")
k.note("P/E, ROE and value traded: VNDirect point-in-time data; β from three years of daily returns against the "
       "VN-Index. A negative PVGO/P means the price is below E/k: the market prices in no growth at all.")
k.para("**News check before purchase.** **BMP** reported a record second-quarter profit of about VND 367 bn as selling "
       "expenses fell [19], and ACBS set a target of VND 174,800 against a price of about VND 148,100 [20]. **HPG** "
       "reached a record 1 million tonnes of hot metal a month at Dung Quat in August, although MBS expected "
       "third-quarter profit about 12% below the second quarter [21]. **MWG**: ACBS cut its target by 14% to VND "
       "94,000 because of higher funding costs, still well above the late-September price of about VND 71,000 [22]. **NT2**: "
       "depreciation fell from VND 343.5 bn to 76.5 bn in H1 because the plant is fully depreciated, so the profit "
       "recovery is structural [23]. No red flag was found.")

k.h("3.2 Return and risk estimates", 2)
k.para(f"Expected returns are three-year historical means of daily returns (2 October 2023 – 30 September 2026, "
       f"{F['est_days']} returns), annualised as (1 + mean)^252 − 1 as in the Week 5 workbook. Correlations between "
       "the four stocks are low (0.24–0.55, Appendix B), which is why the portfolio's volatility is well below that of "
       "each stock.")
k.table([["Stock", "E(r), annual", "σ, annual", "β vs VN-Index", "CAPM k", "Weight, 1 Oct"]] +
        [[t, pct(F["mu"][t]), pct(F["sigma_i"][t]), f"{F['beta'][t]:.2f}", pct(F["CAPM k"][t]), pct(F["weights"][t])]
         for t in TK] +
        [["Client portfolio", pct(F["E(r)"]), pct(F["sigma"]), f"{F['beta_p']:.2f}",
          pct(S["params"]["rf"] + F["beta_p"] * S["params"]["mrp"]), "100%"],
         ["VN-Index", "17.5%", "18.6%", "1.00", pct(S["params"]["rf"] + S["params"]["mrp"]), "–"]],
        [2026, 1400, 1400, 1400, 1400, 1400], right=range(1, 6), bold_rows=(5,), fill_rows={5: "deeaf6"})
k.caption("Table 4. Historical estimates and the client portfolio formed at the close of 1 October 2026 "
          "(Excel sheets Stats and Optimal).")

k.h("3.3 Combination, efficient frontier and the client's portfolio", 2)
k.para("Nine of the fifteen four-stock combinations of the six candidates satisfy 3–4 sectors with at most two stocks "
       "per sector. For each, we found the minimum-σ weights with E(r) = 15%. Five pass every IPS limit, and all five "
       "include BMP (Table 5). We chose the combination with the lowest σ.")
k.table([["Combination", "σ at E(r) = 15%", "P(loss > 15%)", "Max E(r) with σ < 25%"],
         ["BMP–NT2–MWG–HPG (chosen)", "21.29%", "7.9%", "25.2%"],
         ["BMP–NT2–DGW–HPG", "21.46%", "8.1%", "21.4%"],
         ["BMP–NT2–MWG–PC1", "22.98%", "9.6%", "24.8%"],
         ["BMP–NT2–DGW–MWG", "23.10%", "9.7%", "24.8%"],
         ["BMP–NT2–DGW–PC1", "23.53%", "10.1%", "20.4%"]], [3326, 1900, 1900, 1900], right=(1, 2, 3),
        bold_rows=(1,), fill_rows={1: "deeaf6"})
k.caption("Table 5. Combinations that meet every IPS limit (Excel sheet Combos).")
k.picture(os.path.join(FIG, "fig2_frontier.png"), 13.5)
k.caption("Figure 2. Random portfolios, efficient frontier and the client portfolio (Excel sheets MonteCarlo and Optimal).")
k.para("Following the Week 5 workbook, 2,000 random weight vectors (RAND()/SUM) map the feasible region; Solver then "
       "finds the exact point with E(r) = 15% and minimum σ. The random cloud gives almost the same weights "
       "(25/35/12/29%, E 15.4%, σ 21.3%).")
capm_f = S["params"]["rf"] + F["beta_p"] * S["params"]["mrp"]
k.para(f"The portfolio meets all IPS limits: σ {pct(F['sigma'])} (limit 25%) and a {pct(F['P(loss>15%)'])} "
       "probability of losing more than 15% in a year (limit 15%). NT2 has the largest weight despite the lowest "
       "historical return because it has the lowest correlations with the other stocks. As a reality check, CAPM "
       f"requires only {pct(S['params']['rf'], 2)} + {F['beta_p']:.2f} × 3.72% = {pct(capm_f)}: the 15% target "
       "assumes that the past three years' outperformance, mostly BMP's 39% a year, continues. This is the main risk "
       "of the plan.")

# ---------------- 4. Review ----------------
k.h("4. Portfolio Review and Rebalancing (2 November 2026)")
k.para("Following the IPS review policy, we reassessed the portfolio after 22 trading days, using information "
       "available on 30 October 2026.")
k.para("**Market.** The VN-Index fell 1.5% in October. NT2 (+6.2%), HPG (+4.2%) and MWG (+3.6%) rose, while BMP fell "
       "3.9%.")
k.para("**Client.** The wife is pregnant earlier than planned, so childbirth costs move forward to within about nine "
       "months and the clients' ability to bear risk falls. The IPS objective changes from \"15% at the lowest σ\" to "
       "\"the lowest σ possible\" with the same four stocks; all other limits are unchanged.")
k.para("**Thesis check.** We updated each stock with third-quarter results published before 30 October (Table 6). "
       "No holding broke its investment case, so all four are kept.", after=60)
k.table([["Stock", "Q3 2026 net profit", "Change y/y", "Comment", "Action"],
         ["HPG", "VND 8,265 bn", "+106%", "Above the MBS forecast; nine-month profit above the annual plan [26]", "Hold"],
         ["MWG", "VND 3,521 bn", "Record", "Nine-month profit above the annual plan (announced 28 Oct) [27]", "Hold"],
         ["NT2", "VND 419 bn", "+95%", "Lower depreciation; 2.1 times the annual plan after nine months [25]", "Hold"],
         ["BMP", "VND 319 bn", "−8.9%", "Gross margin about 40% vs 48% as PVC input costs rose; caution, not a red "
          "flag, since demand did not fall [24]", "Hold, watch margin"]],
        [700, 1600, 1100, 4226, 1400], right=(1, 2))
k.caption("Table 6. Third-quarter thesis check.")
k.table([["Weights", "BMP", "NT2", "MWG", "HPG", "E(r)", "σ", "P(loss > 15%)"],
         ["Before (1 Oct), re-estimated"] + [pct(F["weights"][t]) for t in TK] +
         [pct(R["old weights re-estimated"]["E(r)"]), pct(R["old weights re-estimated"]["sigma"], 2), "–"],
         ["After (2 Nov), minimum variance"] + [pct(R["weights"][t]) for t in TK] +
         [pct(R["E(r)"]), pct(R["sigma"], 2), pct(R["P(loss>15%)"])]],
        [2426, 850, 850, 850, 850, 950, 1000, 1250], right=range(1, 8))
k.caption("Table 7. Weights before and after the review (data to 30 October 2026).")
tr = S["trades"][0]
k.para(f"The new weights are close to the old ones, so the reduction in risk is small ({pct(R['old weights re-estimated']['sigma'], 2)} → "
       f"{pct(R['sigma'], 2)}). The trade at the 2 November close sold VND {tr['sold value'] / 1e6:.2f} million and "
       f"bought VND {tr['bought value'] / 1e6:.2f} million, at a cost of VND {tr['costs']:,.0f}. A larger cut in risk "
       "would need a cash or bond buffer, which the 100%-equity method agreed in the IPS does not include.")

# ---------------- 5. Performance ----------------
k.h("5. Performance Evaluation (1 October – 30 November 2026)")
k.picture(os.path.join(FIG, "fig3_cumulative.png"), 13.5)
k.caption("Figure 3. Cumulative return of the portfolio versus VN-Index and VN30 (Excel sheet Holding).")
f2 = lambda d, key, fmt: "–" if d.get(key) is None else fmt(d[key])
pp = lambda v: f"{v:+.2f}%"; p1 = lambda v: f"{v:.1f}%"; r2 = lambda v: f"{v:.2f}"
rows = [["Measure", "Portfolio", "Without review", "VN-Index", "VN30"],
        ["Total return for the period (HPR)"] + [f2(d, "HPR (%)", pp) for d in (PF, NR, VI, V3)],
        ["Annualised return, EAR = (1 + HPR)^(365/60) − 1"] + [f2(d, "EAR (%)", p1) for d in (PF, NR, VI, V3)],
        ["Annualised volatility"] + [f2(d, "Volatility (%/yr)", p1) for d in (PF, NR, VI, V3)],
        ["Realised β vs VN-Index"] + [f2(d, "Beta (realised)", r2) for d in (PF, NR, VI, V3)],
        ["Sharpe = (EAR − Rf) / σ"] + [f2(d, "Sharpe", r2) for d in (PF, NR, VI, V3)],
        ["Treynor = (EAR − Rf) / realised β"] + [f2(d, "Treynor (%)", p1) for d in (PF, NR, VI, V3)],
        ["Jensen's α = EAR − [Rf + β_p(Rm − Rf)], β_p = 0.83"] +
        [f2(d, "Jensen alpha, lecturer (%)", lambda v: f"{v:+.1f}%") for d in (PF, NR)] + ["–", "–"],
        ["Information ratio vs VN-Index"] + [f2(d, "Information ratio vs VN-Index", r2) for d in (PF, NR)] +
        ["–", r2(V3["Information ratio vs VN-Index"])],
        ["Maximum drawdown"] + [f2(d, "Max drawdown (%)", p1) for d in (PF, NR, VI, V3)]]
k.table(rows, [3626, 1350, 1350, 1350, 1350], right=range(1, 5))
k.caption("Table 8. Risk-adjusted performance after all fees and taxes (Excel sheet Performance).")
k.para(f"The portfolio gained {sp(PF['HPR (%)'] / 100, 2)} while the VN-Index lost {abs(VI['HPR (%)']):.2f}%, an "
       f"excess return of {PF['HPR (%)'] - VI['HPR (%)']:.2f} percentage points (Figure 3). It beat them on Sharpe, Treynor and the information ratio, and its "
       f"maximum drawdown ({pct(PF['Max drawdown (%)'] / 100)}) was half that of the VN-Index. Jensen's alpha uses the "
       "lecturer's formula with the ex-ante β_p = Σwβ = 0.83 and Rm − Rf = 3.72%. Annualising a 60-day result "
       "magnifies EAR and alpha, so the period return should be read alongside them.")
st = S["stocks"]
k.para(f"**Attribution.** Part of the gap is lower market exposure: the realised β was {PF['Beta (realised)']:.2f}, "
       "so the portfolio fell less when the market fell. The rest came from stock selection, almost entirely NT2: "
       + "; ".join(f"{t} {sp(st[t]['HPR (%)'] / 100)} (VND {st[t]['Contribution (VND)'] / 1e6:+.2f} m)"
                    for t in ["NT2", "HPG", "MWG", "BMP"]) +
       f". Fees and taxes cost VND {S['fees']['with review'] / 1e6:.2f} million. The review made little difference: "
       f"keeping the original weights would have ended VND {(S['end value']['no review'] - S['end value']['with review']) / 1e6:.2f} "
       f"million ({NR['HPR (%)'] - PF['HPR (%)']:.2f} points) higher.")

# ---------------- 6-7 ----------------
k.h("6. Key Insights and Lessons Learned")
k.bullet("**The return target drives the stock choice.** Without BMP no combination reached 15% within the risk "
         "limits; the decision to set the liquidity threshold at VND 9 bn was therefore pivotal and is stated openly "
         "in the IPS.")
k.bullet("**Historical means are noisy.** The plan relied on BMP's 39% historical return, yet BMP was the weakest "
         "holding, while NT2, with the lowest historical return (3%), produced most of the gain. CAPM (7.7%) is a "
         "useful reality check on the 15% target.")
k.bullet("**Diversification works.** Low correlations cut portfolio σ to 21.3% from 27–35% for single stocks, and "
         "the low-β mix limited the drawdown in a falling market.")
k.bullet("**Valuation needs a growth benchmark.** Splitting the price into E/k and PVGO showed that all six candidates "
         "were priced for little or no growth, which gave a margin of safety when the market fell.")
k.bullet("**The method limits risk control.** With 100% in shares, the minimum-variance review lowered σ only "
         "slightly; a much lower risk tolerance would need a cash or bond buffer in the IPS. Two months of data also "
         "give indicative, not conclusive, ratios.")
k.h("7. Conclusion and Recommendation")
k.para("The IPS, the macro-to-sector analysis and the valuation screen produced a four-stock portfolio that met every "
       "risk limit at formation and after the review, and that outperformed both benchmarks in a falling market. For "
       "the remaining 22 months we recommend keeping the four stocks at the minimum-variance weights (about BMP 21%, "
       "NT2 36%, MWG 10%, HPG 33%), checking BMP's gross margin (PVC prices) and NT2's gas supply at each quarterly "
       "report, rebalancing after each quarterly report or whenever a weight exceeds 40%, and reviewing the IPS again "
       "when the child is born.")

# ---------------- References ----------------
k.h("References")
refs = [
    "Doanh nhân – Báo Pháp luật (2026), FTSE Russell confirms Vietnam upgrade effective 21/9/2026",
    "National Statistics Office (2026), GDP growth rate, Q3 and 9M 2026",
    "Thương hiệu & Công luận (2026), SBV briefing on Q3 2026 monetary policy and global rates",
    "24hMoney (2026), HOSE liquidity falls, foreign investors net sell in September 2026",
    "National Statistics Office (2026), Trade balance, Q3 2026",
    "Thời báo Tài chính Việt Nam (2026), GDP 9M +9.01%; FDI to 30/9/2026",
    "Thời báo Tài chính Việt Nam (29/09/2026), Public investment disbursement reaches 52.9% of plan, "
    "thoibaotaichinhvietnam.vn/infographics-giai-ngan-von-dau-tu-cong-dat-52-9-ke-hoach-thu-tuong-giao-204528.html",
    "VOV (12/07/2026), 395 km of expressway completed, vov.vn/xa-hoi/them-395km-cao-toc-hoan-thanh-ca-nuoc-co-3345km-"
    "duoc-dua-vao-khai-thac-post1314491.vov",
    "Người Quan Sát (03/08/2026), VSA: construction-steel consumption up 19% in H1, nguoiquansat.vn/dau-tu-cong-keo-"
    "nhu-cau-di-len-gia-ban-dong-loat-tang-diem-danh-cac-doanh-nghiep-thep-huong-loi-lon-308041.html",
    "VOV (03/09/2026), Retail sales and services in 8 months, vov.vn/kinh-te/8-thang-nguoi-viet-chi-hon-52-trieu-ty-"
    "dong-cho-mua-sam-dich-vu-post1329619.vov",
    "VTC News (03/09/2026), Foreign investment and international arrivals, vtcnews.vn/von-dau-tu-nuoc-ngoai-du-khach-"
    "quoc-te-vao-viet-nam-cao-nhat-nhieu-nam-ar1037720.html",
    "VietnamPlus (27/08/2026), 30% tax cut for household businesses, vietnamplus.vn/giam-thue-30-de-tiep-them-nguon-"
    "luc-cho-ho-kinh-doanh-va-ho-tro-tieu-dung-post1132714.vnp",
    "VnBusiness (03/09/2026), Economy in 8 months, vnbusiness.vn/kinh-te-8-thang-nhap-sieu-2046-ty-usd-lam-phat-co-"
    "ban-tang-424.html",
    "Đại biểu Nhân dân (16/09/2026), EVN power supply, daibieunhandan.vn/evn-day-nhanh-du-an-trong-diem-bao-dam-cung-"
    "ung-dien-10430744.html",
    "KBSV via CafeLand (07/2026), US Section 301 tariff and Vietnam's exports, cafeland.vn/tin-tuc/kbsv-thue-section-"
    "301-cua-my-chua-lam-thay-doi-trien-vong-xuat-khau-va-fdi-vao-viet-nam-153603.html",
    "VietnamFinance (21/09/2026), Average lending rates up to 10.7%, vietnamfinance.vn/lai-suat-cho-vay-trung-binh-"
    "len-107-nam-thuc-te-khach-vay-cham-dinh-18-d150849.html",
    "Thanh tra (05/09/2026), Bank NPLs rise, thanhtra.com.vn/tai-chinh-701717FFD/no-xau-ngan-hang-tang-manh-bo-dem-du-"
    "phong-thu-hep-4c9101b95.html",
    "VTC News (29/09/2026), Fuel prices; Brent USD 105, vtcnews.vn/gia-xang-dau-hom-nay-29-9-quay-dau-giam-nhe-"
    "ar1042374.html",
    "Tuổi Trẻ (18/07/2026), Binh Minh Plastics reports record Q2 profit, tuoitre.vn/nhua-binh-minh-bao-lai-quy-2-cao-"
    "ky-luc-100260718151550968.htm; also Vietnambiz and VnFinvest",
    "ACBS (30/07/2026), BMP quick update Q2 2026, acbs.com.vn/acbsmedia/2026/07/BMP_Cap-nhat-nhanh-Q2-2026.pdf",
    "VCCI (25/09/2026), Hoa Phat output rises, Q3 profit may fall, vcci.com.vn/tin-tuc/hoa-phat-tiep-tuc-tang-san-"
    "luong-loi-nhuan-co-the-giam-trong-quy-iii",
    "ACBS (14/08/2026), MWG update, acbs.com.vn/acbsmedia/2026/08/MWG_by_ACBS_Update-VN-_14.08.2026.pdf",
    "Nhà Đầu Tư (12/08/2026), NT2 output and profit up, nhadautu.vn/san-luong-va-loi-nhuan-tang-manh-nt2-tim-them-"
    "nguon-khi-moi-d106917.html",
    "CafeF (18/10/2026), Binh Minh Plastics Q3 2026 results, cafef.vn/nhua-binh-minh-gay-chuoi-tang-truong-loi-nhuan-"
    "lien-tuc-188261018082526136.chn",
    "Báo Pháp luật (21/10/2026), NT2 nine-month profit, doanhnhan.baophapluat.vn/dien-luc-dau-khi-nhon-trach-2-nt2-bao-"
    "lai-9-thang-tang-manh-57-vuot-xa-ke-hoach-nam.html",
    "CafeF (29/10/2026), Hoa Phat Q3 2026 profit VND 8,265 bn, cafef.vn/hoa-phat-lai-8265-ty-dong-tang-106-trong-quy-"
    "32026-188261029100153096.chn",
    "Người Quan Sát (17/11/2026), MWG Q3 results announced 28/10, nguoiquansat.vn/bach-hoa-xanh-mo-414-cua-hang-chi-"
    "trong-1-thang-328595.html",
    "Báo Đấu thầu (17/09/2026), Government bond auctions in August 2026, baodauthau.vn/huy-dong-hon-27756-ty-dong-trai-"
    "phieu-chinh-phu-qua-dau-thau-trong-thang-8-post207553.html",
    "Damodaran, A. (July 2026), Country Default Spreads and Risk Premiums, pages.stern.nyu.edu/~adamodar/pc/datasets/"
    "ctrypremJuly26.xlsx",
    "Tuổi Trẻ / Saigon Times (19/07/2026), Brokerage fees, tuoitre.vn/saigontimes/cat-giam-chi-phi-dang-la-tam-diem-"
    "cua-cac-cong-ty-chung-khoan-1061143861.htm",
    "Thư viện Pháp luật, Personal income tax of 0.1% on securities transfers",
    "VNDirect dchart and finfo APIs: daily adjusted prices, indices and point-in-time ratios (accessed December 2026)",
    "Yahoo Finance chart API: daily closes of foreign equity indices, ETFs and exchange rates (accessed December 2026)"]
for i, r in enumerate(refs, 1):
    k.note(f"[{i}] {r}", after=0)

# ---------------- Appendices ----------------
k.page_break()
k.h("Appendix A. Sector Scorecard (data to 30 September 2026)")
k.table([["Sector", "Stocks", "Mkt cap (VND trn)", "P/E", "P/E / 5y", "ROE", "EPS TTM", "Score", "Rank", "Invest."],
         ["Construction", "3", "22", "4.1x", "0.18", "15.0%", "+218%", "0.923", "1", "No"],
         ["Steel", "3", "183", "7.7x", "0.54", "14.7%", "+80%", "0.727", "2", "Yes"],
         ["Retail", "3", "144", "12.2x", "0.59", "25.7%", "+104%", "0.717", "3", "Yes"],
         ["Power", "4", "85", "7.8x", "0.42", "12.8%", "+139%", "0.656", "4", "Yes"],
         ["Consumer staples", "2", "224", "13.3x", "0.50", "19.8%", "+63%", "0.629", "5", "Yes"],
         ["IT", "2", "125", "12.7x", "0.60", "21.9%", "+33%", "0.590", "6", "Yes"],
         ["Chemicals", "3", "52", "8.6x", "0.65", "15.2%", "+28%", "0.529", "7", "Yes"],
         ["Ports & logistics", "3", "48", "12.3x", "0.85", "13.7%", "+21%", "0.523", "8", "Yes"],
         ["Banks", "17", "2,525", "8.9x", "0.87", "15.8%", "+26%", "0.517", "9", "Yes"],
         ["Securities", "5", "167", "11.8x", "0.66", "11.3%", "+56%", "0.487", "10", "Yes"],
         ["Industrial parks", "5", "210", "19.6x", "0.63", "8.6%", "-4%", "0.431", "11", "Yes"],
         ["Aviation", "1", "102", "46.2x", "0.30", "8.3%", "+11%", "0.325", "12", "No"],
         ["Oil & gas", "4", "280", "16.3x", "0.94", "13.3%", "+17%", "0.321", "13", "Yes"]],
        [1726, 700, 1100, 700, 800, 800, 900, 800, 600, 900], right=range(1, 10))
k.caption("Table A1. Market-cap-weighted sector metrics and composite score (Excel sheet SectorScreen).")
k.h("Appendix B. Correlation Matrix (daily returns, 2 Oct 2023 – 30 Sep 2026)")
C = F["corr"]
k.table([[""] + TK] + [[a] + [f"{C[a][b]:.2f}" for b in TK] for a in TK], [1826, 1800, 1800, 1800, 1800],
        right=range(1, 5))
k.caption("Table B1. Correlation of daily returns (Excel sheet Stats).")
k.h("Appendix C. Trading Costs")
buy = S["fees"]["with review"] - tr["costs"]
k.table([["Item", "VND"],
         ["Initial purchase fees (0.15%)", f"{buy:,.0f}"],
         ["Rebalancing on 2 Nov (fees 0.15% + sales tax 0.1%)", f"{tr['costs']:,.0f}"],
         ["Total fees and taxes", f"{S['fees']['with review']:,.0f}"],
         ["Portfolio value on 30 Nov (positions kept for the remaining 22 months)", f"{S['end value']['with review']:,.0f}"]],
        [6826, 2200], right=(1,))
k.caption("Table C1. Costs over the evaluation period on VND 200 million.")
k.h("Appendix D. Excel Model and Dashboard")
k.para("The workbook BUS520_Group01_Portfolio_Model_Final.xlsx contains every calculation in this report: inputs, "
       "prices, returns and statistics, 2,000 random portfolios (MonteCarlo), the target-return frontier point and "
       "Solver weights (Optimal), the combinations (Combos), the daily holding simulation with whole shares, fees and "
       "taxes (Holding), performance ratios and both screens. On the Dashboard users can change the target return, "
       "the volatility limit, Rf, the risk premium and the stocks included; the frontier point and weights update "
       "instantly. The results match an independent Python model.")

out = os.path.join(B, "final", "BUS520_Group01_Report_Final.docx")
k.save(out); print("saved", out)
