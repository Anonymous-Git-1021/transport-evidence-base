import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False})
g = pd.read_csv("sens_grid.csv").rename(columns={"p_reweight": "p_rew", "elec_new_share": "elec_new", "ai_rew_share": "ai_rew", "infra_rew_share": "infra_rew"})
h = pd.read_csv("sens_2010.csv")
keep = ["TRR", "early", "late", "n_common", "n_new", "p_within", "p_rew", "p_new", "elec_new", "ai_rew", "infra_rew", "infra_delta"]
S = pd.concat([g[keep], h[keep]]).drop_duplicates(["TRR", "early", "late"]).reset_index(drop=True)
S["trr_in"] = S.TRR.astype(str).str.contains("포함"); S["post"] = S.early.eq("2010-2014")
S = S.sort_values("infra_delta").reset_index(drop=True); x = np.arange(len(S))
print(f"사양 {len(S)}개 (사후 추가 {int(S.post.sum())}개)")
fig, ax = plt.subplots(4, 1, figsize=(7.4, 8.4), sharex=True, gridspec_kw={"height_ratios": [2.6, 2.6, 2.0, 3.0], "hspace": 0.12})
def shade(a):
    for i in x[S.post.values]: a.axvspan(i-.5, i+.5, color="#f0e6cf", zorder=0)
for a in ax: shade(a)
for c, col, l in [("p_within", "#2a6f97", "Within journals"), ("p_rew", "#e9a03b", "Reweighting"), ("p_new", "#8f2d56", "New-journal entry")]:
    ax[0].plot(x, S[c], "o-", ms=3.5, lw=1, color=col, label=l)
ax[0].set_ylabel("Pathway share\n(abs. contributions)"); ax[0].legend(frameon=False, fontsize=7, ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.25))
for c, col, l in [("elec_new", "#8f2d56", "Electrification: entry share"), ("ai_rew", "#e9a03b", "AI sensing: reweighting share"), ("infra_rew", "#7a7a7a", "Infrastructure: reweighting share")]:
    ax[1].plot(x, S[c], "s-", ms=3.5, lw=1, color=col, label=l)
ax[1].set_ylabel("Dominant-path share"); ax[1].set_ylim(0, 1); ax[1].legend(frameon=False, fontsize=7, ncol=1, loc="lower right")
ax[2].bar(x, S.infra_delta, color="#7a7a7a", width=.7); ax[2].axhline(0, color="k", lw=.6); ax[2].set_ylabel("Infrastructure\nchange (pp)")
for i, v in enumerate(S.infra_delta): ax[2].text(i, v-1.2 if v < -3 else v+.4, f"{v:.1f}", ha="center", fontsize=6)
rows = [("TRR included", S.trr_in), ("TRR excluded", ~S.trr_in)] + [(f"Early {e[:4]}–{e[-2:]}", S.early.eq(e)) for e in ["2000-2006", "2000-2009", "2003-2009", "2010-2014"]] + [(f"Late 2019–{l[-2:]}", S.late.eq(l)) for l in ["2019-2025", "2019-2024"]]
for k, (lab, m) in enumerate(rows):
    ax[3].plot(x, np.full(len(x), k), ".", color="#dddddd", ms=4); ax[3].plot(x[m.values], np.full(int(m.sum()), k), "o", color="k", ms=4)
ax[3].set_yticks(range(len(rows))); ax[3].set_yticklabels([r[0] for r in rows]); ax[3].invert_yaxis(); ax[3].set_xticks([]); ax[3].set_xlabel("Specifications sorted by infrastructure change (shaded = post-specified 2010–14 baseline)")
fig.savefig("fig5_speccurve.png", dpi=300, bbox_inches="tight"); S.to_csv("speccurve_table.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 220); pd.set_option("display.float_format", lambda v: f"{v:.2f}")
print(S[["TRR", "early", "late", "p_within", "p_rew", "p_new", "elec_new", "ai_rew", "infra_rew", "infra_delta"]].to_string(index=False))
print("\n범위:", {c: (round(S[c].min(), 2), round(S[c].max(), 2)) for c in ["p_within", "p_rew", "p_new", "elec_new", "ai_rew", "infra_rew", "infra_delta"]})
