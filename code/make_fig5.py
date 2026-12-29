import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 9, "pdf.fonttype": 42})
fig, ax = plt.subplots(1, 3, figsize=(10, 3.2))

ax[0].bar(["Electrification\n& energy"], [9.50], width=0.5, color="#35618f")
ax[0].text(0, 9.7, "+9.50 pp", ha="center")
ax[0].set(ylim=(0, 11), xlim=(-0.7, 0.7), ylabel="Share change (pp)", title="(a) Total change")

ax[1].bar(["New-journal\nentry"], [6.33], width=0.5, color="#35618f")
ax[1].bar(["New-journal\nentry"], [0.68], width=0.5, bottom=6.33, color="#b5b5b5")
ax[1].text(0, 3.1, "T-TE\n+6.33", ha="center", color="white")
ax[1].text(0.29, 6.67, "Other new\njournals +0.68", va="center", fontsize=7.5)
ax[1].text(0, 7.2, "+7.01 pp", ha="center")
ax[1].set(ylim=(0, 11), xlim=(-0.6, 0.9), title="(b) Entry term")

val, lo, hi = [36.7, 41.7], [24, 29], [49, 54]
err = [[v - l for v, l in zip(val, lo)], [h - v for v, h in zip(val, hi)]]
ax[2].bar(["Coder A", "Coder B"], val, width=0.55, color="#6f93b8", yerr=err, capsize=4)
for i, (v, h) in enumerate(zip(val, hi)):
    ax[2].text(i, h + 2, f"{v}%", ha="center")
ax[2].set(ylim=(0, 70), ylabel="Papers (%)", title="(c) LLM title-based check (n = 60)")

for a in ax:
    a.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/fig5.png", dpi=600)
fig.savefig("figures/fig5.pdf")
