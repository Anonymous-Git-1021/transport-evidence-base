import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# values from Table S20
plt.rcParams.update({"font.size": 9, "pdf.fonttype": 42})
comp = ["Venue", "Within", "Between", "Entry", "Exit"]
units = ["Author", "Author × journal group", "Author × journal"]
V = [[0, .207, .098, .456, .239], [.074, .174, .079, .417, .256], [.431, .102, .015, .259, .194]]
lo = [0, .045, .006, .259, .180]
hi = [.461, .225, .116, .490, .346]
colors = ["#35618f", "#d08c2e", "#5a9a6e"]

fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
x = np.arange(len(comp))
for i, u in enumerate(units):
    ax[0].bar(x + (i - 1) * 0.27, V[i], 0.27, color=colors[i], label=u)
    ax[1].scatter(x, V[i], color=colors[i], zorder=3, s=28)
ax[1].bar(x, np.subtract(hi, lo), 0.45, bottom=lo, color="#d9d9d9")
for a in ax:
    a.set(xticks=x, xticklabels=comp, ylim=(0, 0.68))
    a.spines[["top", "right"]].set_visible(False)
ax[0].set(ylabel="Share of total squared component magnitude, π", title="(a) By unit")
ax[0].yaxis.label.set_size(7.5)
ax[1].set_title("(b) Range across 36 specifications")
ax[0].legend(frameon=False, fontsize=7.5, loc="upper center")
fig.tight_layout()
fig.savefig("figures/fig6.png", dpi=600)
fig.savefig("figures/fig6.pdf")
