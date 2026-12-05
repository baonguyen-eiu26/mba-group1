"""Final IPS (BMP-NT2-MWG-HPG) in the group's format.
Run from other/: uv run --no-project --with python-docx python -I -X utf8 scripts/build_final_ips.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from docx_kit import Kit

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(B, "analysis", "v4_summary.json"), encoding="utf-8"))
F, R = S["formation"], S["review"]
pct = lambda x, d=1: f"{x * 100:.{d}f}%"
wf = lambda w: ", ".join(f"{t} {pct(w[t])}" for t in S["tickers"])

k = Kit(os.path.join(B, "templates", "TPL_BUS520_Group01_IPS.docx"), keep=3, body_sz=21, cell_sz=19,
        cell_line=264, cell_after=40, first_col_fill="f2f2f2")
W2 = [2400, 7238]; W3 = [2600, 2000, 5038]

k.para("", after=0)
k.h("1. Client Profile")
k.para("The clients are a newly married couple, both 32 and working as office employees. Their combined income is "
       "stable at about VND 600 million per year and they have no debt. They entrust VND 200 million of idle savings, "
       "roughly one third of one year's income, to be invested for two years. The gains will fund the costs of having "
       "their first child; the original capital will be kept and reinvested afterwards.")

k.h("2. Investment Objectives")
k.h("2.1 Return objective", 2)
k.bullet("**Type:** total return (capital gains plus dividends).")
k.bullet("**Target:** 15% per year. Over two years this compounds to about 32%, or roughly VND 64.5 million of gains "
         "on VND 200 million.")
k.bullet("**Interpretation:** a desired rather than a required return. Missing the target delays part of the "
         "childbirth budget but does not threaten the household's living standard.")
k.bullet("**Feasibility rule:** if no portfolio reaches 15% within the risk limits in 2.2 and section 4, the group "
         "first replaces a stock or a sector; if 15% is still out of reach, the target becomes the highest expected "
         f"return that meets the limits. Result: the chosen four stocks can reach up to {pct(F['max_E_within_limits']['E(r)'])} "
         "with σ below 25%, so the target stays at 15%.")
k.h("2.2 Risk objective", 2)
k.table([["Dimension", "Assessment", "Reason"],
         ["Ability to bear risk", "Above average", "Stable income, no debt, capital equals about 4 months of income, "
          "principal not needed for living expenses"],
         ["Willingness to bear risk", "Above average", "Stated in the interview; accepts equity volatility to reach 15%"],
         ["Overall risk tolerance", "Above average", "Ability and willingness agree"],
         ["Volatility limit", "σ < 25% per year", "Standard deviation of daily portfolio returns × √252"],
         ["Shortfall limit", "P(loss > 15% in one year) ≤ 15%", "Safety-first form of the client's statement that a "
          "loss above 15% in one year is unacceptable; normal approximation Φ((−15% − E(r)) / σ)"]], W3)
k.para("", after=0)

k.h("3. Investment Constraints")
k.table([["Constraint", "Policy"],
         ["Time horizon", "Two years (October 2026 – September 2028), single stage. The IPS is reviewed every six months "
          "and after any major life event. For this assignment, performance is measured from 1 October to 30 November "
          "2026, with an interim review on 2 November 2026."],
         ["Liquidity", "No withdrawals are planned during the two years. Each stock must trade at least VND 9 billion a "
          "day (20-day average), so that the largest position (40% × VND 200 million = VND 80 million) is under 1% of a "
          "day's trading and can be sold within one session."],
         ["Legal and regulatory", "Long-only: no short selling, no margin or other borrowing. Only shares listed on HOSE."],
         ["Taxes and costs", "Personal income tax of 0.1% on the value of every sale; 5% tax on cash dividends. "
          "Brokerage fee 0.15% of trade value on each side (industry average)."],
         ["Exclusions and unique circumstances", "Excluded: tobacco, gambling, coal mining and coal-fired power, "
          "residential real-estate developers. Companies are not required to publish a sustainability report."]], W2)
k.para("", after=0)

k.h("4. Investment Universe and Allocation Guidelines")
k.table([["Guideline", "Policy"],
         ["Market", "Vietnam only (HOSE), top 200 stocks by market capitalisation"],
         ["Asset classes", "Listed common shares only, 100% invested (course Week 5 method). The government bond yield "
          "is used only as the risk-free benchmark; bank deposits and bonds are not held."],
         ["Number of stocks", "4, in 3 to 4 sectors, at most 2 stocks per sector"],
         ["Maximum weight per stock", "40%; no minimum weight"],
         ["Portfolio rule", "The point on the efficient frontier with an expected return of 15% and the lowest "
          "standard deviation (random-weight Monte Carlo, exact weights by Solver)"],
         ["Sector choice", "Not fixed in advance: decided by the macro factors in Step 2, within the exclusions above"]], W2)
k.h("Why Vietnam and not other markets", 2)
k.bullet("**Currency match:** the clients' spending goal is in VND, so a VND portfolio carries no exchange-rate risk.")
k.bullet("**Access and cost:** as individual domestic investors, the clients can trade HOSE shares directly at low "
         "cost, while investing abroad is less practical for them.")
k.bullet("**Market upgrade:** FTSE Russell upgraded Vietnam from Frontier to Secondary Emerging status, effective "
         "21 September 2026, which is expected to attract foreign index and active fund inflows.")
k.bullet("**Growth:** GDP grew an estimated 9.01% in the first nine months of 2026.")

k.h("5. Benchmark, Risk-free Rate and Data")
k.table([["Item", "Policy"],
         ["Primary benchmark", "VN-Index"],
         ["Secondary benchmark", "VN30 (large-cap reference; MWG and HPG are VN30 members)"],
         ["Risk-free rate (Rf)", "4.55%: winning yield of the 15-year government bond at the August 2026 auction, the "
          "latest 15-year auction before 1 October 2026"],
         ["Market risk premium (Rm − Rf)", "3.72%: Damodaran country risk premium for Vietnam, July 2026 update (the "
          "latest version published before the investment date)"],
         ["Expected return", "(1 + mean daily return)^252 − 1 from three years of history; CAPM k = Rf + β(Rm − Rf) is "
          "used for valuation, Jensen's alpha and as a reality check"],
         ["Price data", "Daily adjusted closing prices (VNDirect), 252 trading days per year"],
         ["Estimation window", f"2 October 2023 – 30 September 2026 ({F['est_days']} daily returns) at formation; "
          "the three years to 30 October 2026 at the review"],
         ["Financial data", "Point-in-time ratios at 30 September 2026 and statements to 30 June 2026 (VNDirect), "
          "the latest available on the formation date"]], W2)
k.para("", after=0)

k.h("6. Monitoring, Review and Rebalancing Policy")
k.para("The portfolio is reviewed when any of the following occurs:", after=60)
k.bullet("**Scheduled review:** every six months over the two-year horizon; for this assignment, on 2 November 2026 "
         "(22 trading days after formation).")
k.bullet("**Drift:** the weight of any stock rises above 40% or moves more than ±5 percentage points from its target.")
k.bullet("**Thesis check:** a stock falls more than 15% from its purchase price or its valuation case no longer holds.")
k.bullet("**Client event:** any change in the clients' circumstances triggers an update of this IPS before the "
         "portfolio is re-optimised.")
k.h("IPS amendment at the planned review on 2 November 2026", 2)
k.table([["Area", "Finding and action"],
         ["Client change", "The wife is pregnant earlier than planned. Childbirth costs now arrive within about nine "
          "months, so the ability to bear risk falls. The objective changes from \"15% at the lowest σ\" to \"the "
          "lowest σ possible\": the global minimum-variance portfolio of the same four stocks. All other limits are "
          "unchanged (100% shares, at most 40% per stock, σ < 25%, P(loss > 15%) ≤ 15%)."],
         ["Market change", "The VN-Index fell 1.5% in October 2026 (30 September – 30 October). The estimation window "
          "is extended to 30 October 2026."],
         ["Portfolio change", "Third-quarter results published before 30 October confirm HPG (net profit +106%), MWG "
          "(record quarter) and NT2 (+95%). BMP's profit fell 8.9% because PVC input costs rose; this is a caution, not "
          "a red flag. All four stocks are kept and re-weighted: " + wf(R["weights"]) + "."]], W2)
k.para("", after=0)

k.h("7. How the IPS Drives the Portfolio Process")
k.table([["Step", "IPS inputs used", "Output"],
         ["2. Market and sectors", "Vietnam only; exclusions; 3–4 sectors",
          "Four macro factors → steel and construction materials, retail, power; ports and logistics screened but no "
          "stock passed"],
         ["3. Stocks and frontier", "Top-200 HOSE; liquidity ≥ VND 9 bn; 40% cap; E(r) = 15%, σ < 25%, P(loss) ≤ 15%",
          "6 undervalued candidates; 9 eligible 4-stock combinations; BMP–NT2–MWG–HPG has the lowest σ at 15%"],
         ["4. Review and evaluation", "Client-event rule; VN-Index and VN30; Rf 4.55%, Rm − Rf 3.72%",
          "Minimum-variance re-weighting on 2 November; performance to 30 November against both benchmarks"]],
        [2200, 3200, 4238])
k.para("", after=0)

k.h("8. Feasibility Check")
k.para("Estimated from three years of daily data with the constraints above (Monte Carlo and Solver in Excel, checked "
       "in Python). Each portfolio meets the return, volatility and shortfall limits that apply at that date.")
capm_f = S["params"]["rf"] + F["beta_p"] * S["params"]["mrp"]
beta_r = sum(R["weights"][t] * R["beta"][t] for t in S["tickers"])
capm_r = S["params"]["rf"] + beta_r * S["params"]["mrp"]
k.table([["Measure", "At formation (1 Oct 2026)", "After review (2 Nov 2026)"],
         ["Weights", wf(F["weights"]), wf(R["weights"])],
         ["Expected return (historical)", f"{pct(F['E(r)'])} per year (target 15%)", f"{pct(R['E(r)'])} per year"],
         ["Standard deviation", f"{pct(F['sigma'])} (limit 25%)", f"{pct(R['sigma'])} (limit 25%)"],
         ["P(loss > 15% in 1 year)", f"{pct(F['P(loss>15%)'])} (limit 15%)", f"{pct(R['P(loss>15%)'])} (limit 15%)"],
         ["Portfolio beta (Σ w·β)", f"{F['beta_p']:.2f}", f"{beta_r:.2f}"],
         ["CAPM required return", pct(capm_f), pct(capm_r)]], [2600, 3519, 3519])
k.para(f"CAPM gives a required return of only {pct(capm_f)}, so the 15% target assumes that the past three years' "
       "outperformance continues, mostly BMP's 39% a year. This is the main risk of the plan and is monitored at every "
       "review. After the review, standard deviation falls only slightly "
       f"({pct(R['old weights re-estimated']['sigma'], 2)} → {pct(R['sigma'], 2)}) because the original weights were "
       "already close to the minimum-variance point; a larger cut in risk would require a cash or bond buffer, which "
       "the 100%-equity method does not include.")
k.h("Sources", 2)
for s in ["FTSE Russell upgrade of Vietnam, effective 21/9/2026 – Doanh nhân (Báo Pháp luật)",
          "GDP 9M2026 +9.01% – Stockbiz",
          "Risk-free rate: 15-year government bond auctions in August 2026 – Báo Đấu thầu, 17/09/2026 "
          "(baodauthau.vn/huy-dong-hon-27756-ty-dong-trai-phieu-chinh-phu-qua-dau-thau-trong-thang-8-post207553.html)",
          "Damodaran, A. (July 2026), Country Default Spreads and Risk Premiums "
          "(pages.stern.nyu.edu/~adamodar/pc/datasets/ctrypremJuly26.xlsx)",
          "Brokerage fee 0.15%: Tuổi Trẻ / Saigon Times, 19/07/2026 "
          "(tuoitre.vn/saigontimes/cat-giam-chi-phi-dang-la-tam-diem-cua-cac-cong-ty-chung-khoan-1061143861.htm)",
          "Personal income tax 0.1% per sale of securities – Thư viện Pháp luật",
          "Third-quarter 2026 results: CafeF (BMP 18/10, HPG 29/10); Báo Pháp luật (NT2, 21/10); Người Quan Sát (MWG, "
          "results announced 28/10)",
          "Prices and ratios: VNDirect dchart and finfo APIs"]:
    k.small(s)
k.h("Group information (for the report cover page)", 2)
# Members table removed in the public repository (names and student IDs are in the group Drive version).
k.table([["No.", "Full name", "Student ID"]] + [[str(i), "[Full name]", "[Student ID]"] for i in range(1, 7)], [800, 5000, 3838], first_bold=False)

out = os.path.join(B, "final", "BUS520_Group01_IPS_Final.docx")
k.save(out); print("saved", out)
