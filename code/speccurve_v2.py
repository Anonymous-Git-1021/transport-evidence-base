import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
S = pd.read_csv("speccurve_table.csv")
S["trr_in"] = S.trr_in.astype(str).str.lower().eq("true"); S["post"] = S.early.eq("2010-2014")
eo = {"2000-2006": 0, "2000-2009": 1, "2003-2009": 2, "2010-2014": 3}; lo = {"2019-2025": 0, "2019-2024": 1}
S["k"] = S.early.map(eo)*2 + S.late.map(lo)
S = S.sort_values(["trr_in", "k"], ascending=[False, True]).reset_index(drop=True)
n_in = int(S.trr_in.sum()); x = np.r_[np.arange(n_in), np.arange(len(S)-n_in) + n_in + 1.2]
base = S.index[S.trr_in & S.early.eq("2000-2006") & S.late.eq("2019-2025")][0]
gx = (x[n_in-1] + x[n_in])/2
GREY, ELEC, AI, W, R, N = "#7a7a7a", "#8f2d56", "#e9a03b", "#2a6f97", "#e9a03b", "#8f2d56"
fig, ax = plt.subplots(4, 1, figsize=(7.4, 9.2), sharex=True, gridspec_kw={"height_ratios": [2.6, 2.6, 2.2, 3.0], "hspace": 0.55})
for a in ax:
    for xi in x[S.post.values]: a.axvspan(xi-.5, xi+.5, color="#f0e6cf", zorder=0, lw=0)
    a.axvline(gx, color="#bbbbbb", lw=.8, ls=":"); a.set_xlim(x[0]-.8, x[-1]+.8)
    a.yaxis.grid(True, color="#eeeeee", lw=.6); a.set_axisbelow(True)

# (a) pathway shares
for c, col, mk, l in [("p_within", W, "o", "Within journals"), ("p_rew", R, "s", "Reweighting among existing journals"), ("p_new", N, "^", "New-journal entry")]:
    ax[0].plot(x, S[c], mk, color=col, ms=5, label=l)
ax[0].set_ylim(0.15, 0.56); ax[0].set_ylabel("Pathway share\n(summed |contributions|)")
ax[0].legend(frameon=False, fontsize=7, ncol=3, loc="lower center", bbox_to_anchor=(.5, 1.02), columnspacing=1.2, handletextpad=.3)
ax[0].text(x[:n_in].mean(), 0.535, "TRR included", ha="center", fontsize=8, weight="bold")
ax[0].text(x[n_in:].mean(), 0.535, "TRR excluded", ha="center", fontsize=8, weight="bold")

# (b) dominant-path shares; hollow where |total change| < 2 pp
m = (S.infra_delta.abs() >= 2).values
ax[1].plot(x, S.elec_new, "o", color=ELEC, ms=5, label="Electrification: new-journal entry share")
ax[1].plot(x, S.ai_rew, "s", color=AI, ms=5, label="AI sensing: reweighting share")
ax[1].plot(x[m], S.infra_rew[m], "D", color=GREY, ms=5, label="Infrastructure: reweighting share")
ax[1].plot(x[~m], S.infra_rew[~m], "D", mfc="white", mec=GREY, ms=5, label="Infrastructure, total change < 2 pp (not interpreted)")
ax[1].set_ylim(0, 1); ax[1].set_ylabel("Dominant-path share")
ax[1].legend(frameon=False, fontsize=7, ncol=2, loc="lower center", bbox_to_anchor=(.5, 1.02), columnspacing=1.2, handletextpad=.3)

# (c) infrastructure change
cols = ["#3d3d3d" if i == base else "#a8a8a8" for i in range(len(S))]
ax[2].bar(x, S.infra_delta, width=.7, color=cols); ax[2].axhline(0, color="k", lw=.6)
for xi, v in zip(x, S.infra_delta): ax[2].text(xi, v-.7, f"{v:.1f}", ha="center", va="top", fontsize=6.5)
ax[2].set_ylim(-27, 1.5); ax[2].set_ylabel("Infrastructure\nchange (pp)")
ax[2].text(x[-1], -13, "dark bar = baseline specification", ha="right", fontsize=7, color="#3d3d3d")

# (d) specification matrix
rows = [("TRR included", S.trr_in), ("TRR excluded", ~S.trr_in)]
rows += [("Early " + e[:4] + "–" + e[-2:], S.early.eq(e)) for e in ["2000-2006", "2000-2009", "2003-2009", "2010-2014"]]
rows += [("Late 2019–" + l[-2:], S.late.eq(l)) for l in ["2019-2025", "2019-2024"]]
for j, (lab, mk) in enumerate(rows):
    ax[3].plot(x, np.full(len(x), j), ".", color="#dddddd", ms=4); ax[3].plot(x[mk.values], np.full(int(mk.sum()), j), "o", color="k", ms=4.5)
ax[3].set_yticks(range(len(rows))); ax[3].set_yticklabels([r[0] for r in rows]); ax[3].invert_yaxis(); ax[3].set_xticks([])
for yy in (1.5, 5.5): ax[3].axhline(yy, color="#cccccc", lw=.6)
ax[3].yaxis.grid(False); ax[3].set_xlabel("Specifications (shaded = post-specified 2010–14 baseline)")
for a, t in zip(ax, "abcd"): a.text(-0.13, 1.02, f"({t})", transform=a.transAxes, fontsize=10, weight="bold")
fig.savefig("fig5_speccurve_v2.png", dpi=300, bbox_inches="tight"); fig.savefig("fig5_speccurve_v2.pdf", bbox_inches="tight")
print("저장: fig5_speccurve_v2.png, fig5_speccurve_v2.pdf | 사양", len(S), "| 기준 사양 위치", base)
