"""English figures for the final report (style of the group's figures).
Run: uv run --no-project --with pandas --with matplotlib python -I -X utf8 make_final_figures.py <other_dir>"""
import sys, os, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

B = sys.argv[1]; A = os.path.join(B, "analysis"); OUT = os.path.join(B, "final", "fig")
os.makedirs(OUT, exist_ok=True)
S = json.load(open(os.path.join(A, "v4_summary.json"), encoding="utf-8"))
BLUE, LBLUE, GREY, LGREY, ORANGE, DARK = "#2680e0", "#a9c8f0", "#bdbdbd", "#e3e3e3", "#f07030", "#1a1a1a"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#b0b0b0",
                     "axes.labelcolor": DARK, "xtick.color": "#666666", "ytick.color": "#666666",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.8})

# ---- Figure 2: efficient frontier ----
sim = pd.read_csv(os.path.join(A, "v4_simulation.csv"))
fr = pd.read_csv(os.path.join(A, "v4_frontier.csv"))
f = S["formation"]
ok = (sim["E(r)"] >= 0.15) & (sim["sigma"] < 0.25)
fig, ax = plt.subplots(figsize=(7.2, 4.3), dpi=200)
ax.scatter(sim.loc[~ok, "sigma"], sim.loc[~ok, "E(r)"], s=3, color=LGREY, label="Random portfolios (2,000, RAND()/SUM)")
ax.scatter(sim.loc[ok, "sigma"], sim.loc[ok, "E(r)"], s=3, color=LBLUE, label="Random portfolios meeting E(r) ≥ 15% and σ < 25%")
ax.plot(fr["sigma"], fr["E(r)"], color=BLUE, lw=2.4, label="Efficient frontier (Solver, weights 0–40%)")
ax.axhline(0.15, color=ORANGE, lw=1.4, ls="--", label="Target return 15%")
ax.axvline(0.25, color="#888888", lw=1.0, ls=":", label="Volatility limit 25%")
ax.scatter([f["sigma"]], [f["E(r)"]], s=60, color=DARK, zorder=5, edgecolor="white", linewidth=1.2)
ax.annotate("Client portfolio, 1 Oct\nE(r) 15.0%, σ 21.3%", (f["sigma"], f["E(r)"]), xytext=(0.135, 0.205),
            fontsize=9, arrowprops=dict(arrowstyle="-", color="#666666", lw=0.8))
g = f["min_var"]
ax.scatter([g["sigma"]], [g["E(r)"]], s=40, color=DARK, zorder=5, edgecolor="white", linewidth=1.2)
ax.annotate("GMVP", (g["sigma"], g["E(r)"]), xytext=(0.165, 0.115), fontsize=9,
            arrowprops=dict(arrowstyle="-", color="#666666", lw=0.8))
for t in S["tickers"]:
    ax.scatter([f["sigma_i"][t]], [f["mu"][t]], marker="D", s=30, color="#666666", zorder=4)
    ax.annotate(t, (f["sigma_i"][t], f["mu"][t]), xytext=(5, 4), textcoords="offset points", fontsize=9, color="#555555")
ax.set_xlim(0.10, 0.40); ax.set_ylim(0, 0.42)
ax.xaxis.set_major_formatter(PercentFormatter(1, 0)); ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
ax.set_xlabel("Standard deviation (annualised)"); ax.set_ylabel("Expected return (annualised)")
ax.set_title("Efficient frontier, daily data 2 Oct 2023 – 30 Sep 2026", loc="left", fontsize=11, color=DARK)
ax.legend(loc="upper left", fontsize=7.5, frameon=False, markerscale=3)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig2_frontier.png")); plt.close(fig)

# ---- Figure 3: cumulative return ----
vc = pd.read_csv(os.path.join(A, "v4_value_curves.csv"), index_col=0, parse_dates=True)
px = pd.read_csv(os.path.join(B, "data", "prices_oct2026.csv"), index_col=0, parse_dates=True)[["VNINDEX", "VN30"]].ffill()
px = px.loc[vc.index]
cum = pd.DataFrame({"Portfolio (net of fees and taxes)": vc["Portfolio (with review)"] / 200_000_000 - 1,
                    "VN-Index": px["VNINDEX"] / px["VNINDEX"].iloc[0] - 1,
                    "VN30": px["VN30"] / px["VN30"].iloc[0] - 1})
fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=200)
for c, col, lw in zip(cum.columns, [BLUE, ORANGE, "#888888"], [2.4, 1.8, 1.8]):
    ax.plot(cum.index, cum[c], color=col, lw=lw, label=f"{c}: {cum[c].iloc[-1]:+.2%}")
ax.axvline(pd.Timestamp("2026-11-02"), color="#888888", lw=1, ls=":")
ax.text(pd.Timestamp("2026-11-02"), 0.062, " Review 2 Nov", fontsize=8.5, color="#555555")
ax.axhline(0, color="#b0b0b0", lw=0.8)
ax.yaxis.set_major_formatter(PercentFormatter(1, 0)); ax.set_ylim(-0.10, 0.075)
import matplotlib.dates as mdates
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b")); ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=0, interval=1))
plt.setp(ax.get_xticklabels(), fontsize=8)
ax.set_ylabel("Cumulative return")
ax.set_title("Cumulative return, 1 Oct – 30 Nov 2026 (base: VND 200 m / close of 1 Oct)", loc="left", fontsize=11, color=DARK)
ax.legend(loc="lower left", fontsize=8, frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig3_cumulative.png")); plt.close(fig)
print("ok", OUT)
