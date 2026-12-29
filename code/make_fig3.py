import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd

plt.rcParams.update({"font.size": 9, "pdf.fonttype": 42})
S = ["all", "fixed14", "within"]
names = ["All journals", "Fixed-14", "Within-journal"]
colors = ["#35618f", "#d08c2e", "#5a9a6e"]
T = "tables/changepoint/"
br = pd.read_csv(T + "S5/regime_breaks.csv")
bs = pd.read_csv(T + "Y12/s12_bootstrap_summary.csv").set_index("sample")
pw = pd.read_csv(T + "20_Y_sens10/s11_power_grid.csv")
br = br[br.c == 1.0].set_index("sample")

fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
for i, s in enumerate(S):
    years = json.loads(br.loc[s, "breaks"])
    ax[0].scatter(years, [i] * len(years), color=colors[i], s=45)
    for y in years:
        ax[0].text(y, i - 0.2, str(y), ha="center", fontsize=7.5)
    rec = {y: bs.loc[s, f"recall_{y}_pm1"] for y in years}
    for y, v in rec.items():
        x = y + (i - 1) * 0.8
        ax[1].bar(x, v, width=0.8, color=colors[i], label=names[i] if y == 2020 else None)
        ax[1].text(x, v + 0.02, f"{v:.3f}", ha="center", rotation=90, fontsize=7)
ax[0].set(yticks=range(3), yticklabels=names, ylim=(2.5, -0.6), xlim=(2004, 2024),
          title="(a) Change points (c = 1)")
ax[1].axhline(0.9, ls="--", lw=0.8, color="gray")
ax[1].set(ylim=(0, 1.3), xticks=[2008, 2009.8, 2011.2, 2015.4, 2020], ylabel="Recovery (±1 year)",
          title="(b) Bootstrap recovery (B = 200)")
ax[1].set_xticklabels([2008, 2009, 2012, 2015, 2020]); ax[1].tick_params(axis="x", labelsize=7.5)
ax[1].legend(frameon=False, fontsize=7, loc="upper left")

q = pw[(pw.baseline == "N2") & (pw.delta == 0.5)]
M = q.pivot(index="sample", columns="t_star", values="power").loc[S]
ax[2].imshow(M, cmap="Blues", vmin=0, vmax=1, aspect="auto")
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        v = M.iat[i, j]
        ax[2].text(j, i, f"{v:.3f}", ha="center", va="center", color="white" if v > 0.6 else "black")
        if v <= 0.09:
            ax[2].add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, fill=False, hatch="///", ec="gray", lw=0))
ax[2].set(xticks=range(M.shape[1]), xticklabels=M.columns, yticks=range(3), yticklabels=names,
          title="(c) Power, δ = 0.5 (N2)")
for a in ax[:2]:
    a.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/fig3.png", dpi=600)
fig.savefig("figures/fig3.pdf")
