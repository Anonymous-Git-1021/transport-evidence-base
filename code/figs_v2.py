import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
EN = {"A":"Electrification & energy","B":"EV charging & adoption","C":"Automated & connected","D":"AI sensing, comms & security",
      "E":"Data-driven prediction","F":"New mobility & accessibility","G":"Behavior, demand & policy","H":"Safety & driver",
      "I":"Traffic flow, signals & networks","J":"Freight, maritime, air & rail","K":"Infrastructure & materials","L":"Resilience, environment & pandemic"}
lab = lambda s: EN[s[0]]
cm = plt.get_cmap("tab20")

def stacked(ax, df, colors, labels):
    pos = np.zeros(len(df)); neg = np.zeros(len(df)); y = np.arange(len(df))
    for c, col, l in zip(df.columns, colors, labels):
        v = df[c].values; b = np.where(v >= 0, pos, neg)
        ax.barh(y, v, left=b, color=col, label=l, height=.7)
        pos += np.clip(v, 0, None); neg += np.clip(v, None, 0)
    ax.set_yticks(y); ax.set_yticklabels(df.index); ax.axvline(0, color="k", lw=.6); ax.invert_yaxis()
    return pos

# Figure 1
Y = pd.read_csv("dom_share_by_year.csv", index_col=0); Y.columns = [lab(c) for c in Y.columns]
fig, ax = plt.subplots(figsize=(7.2, 4.6))
for i, c in enumerate(Y.columns):
    ax.plot(Y.index, Y[c].rolling(3, center=True, min_periods=1).mean(), color=cm(i), lw=1.8, label=c)
ax.axvspan(2024.5, 2025.4, color="#eeeeee", zorder=0)
ax.text(2024.95, ax.get_ylim()[1]*.97, "partial\nyear", fontsize=6, ha="center", va="top")
ax.set_xlabel("Year"); ax.set_ylabel("Share of papers (%), 3-year mean")
ax.legend(fontsize=6.5, ncol=2, frameon=False, loc="upper center", bbox_to_anchor=(.5, -.15))
fig.tight_layout(); fig.savefig("fig1_domain_share.png", dpi=300); plt.close()

# Figure 2
raw = pd.read_csv("dom_decomp4.csv", index_col=0)
order = raw.delta_pp.sort_values(ascending=False).index
D = raw.loc[order, ["within","reweight_common","new_journal_entry"]]; D.index = [lab(i) for i in D.index]
tot = raw.loc[order, "delta_pp"].values
fig, ax = plt.subplots(figsize=(7.2, 4.2))
pos = stacked(ax, D, ["#2a6f97","#e9a03b","#8f2d56"], ["Within journals","Reweighting among existing journals","New-journal entry"])
for yy in range(len(D)): ax.text(max(pos[yy], 0) + .3, yy, f"{tot[yy]:+.1f}", va="center", fontsize=7)
ax.set_xlabel("Contribution to change in domain share (pp)\nNumbers at bar ends = total change")
ax.legend(frameon=False, fontsize=7, loc="upper left", bbox_to_anchor=(0.0, 0.62))
fig.tight_layout(); fig.savefig("fig2_pathways.png", dpi=300); plt.close()

# Figure 3
CL = {"General & engineering (incl. TRR)":["CACIE","IJTST","JTTE","RailEng","TRR"], "Safety & driver":["AAP","AMAR","TR-F"],
      "Policy & behavior":["ETRR","IJST","JPT","JTG","JUM","RTBM","TBS","TR-A","TR-D","TRIP","TranspPol","TranspRev"],
      "Operations & optimization":["TR-B","TR-E","TransSci"], "ITS & intelligent vehicles":["CommTR","ITS Mag","JICV","OJ-ITS","T-ITS","T-IV","TR-C"],
      "Electrification":["GEIT","T-TE","VT Mag","eTransp"]}
PAL = {"General & engineering (incl. TRR)":"#8c8c8c","Safety & driver":"#b9b9b9","Policy & behavior":"#4a90c2",
       "Operations & optimization":"#e9a03b","ITS & intelligent vehicles":"#8f2d56","Electrification":"#2a6f4f"}
v2c = {v: c for c, vs in CL.items() for v in vs}
F1 = pd.read_csv("analysis_data/final/F1_papers.csv", usecols=["venue_short","year"]).dropna(); F1 = F1[F1.year.between(2000, 2025)]
F1["cl"] = F1.venue_short.map(v2c); print("미배정 저널:", sorted(set(F1[F1.cl.isna()].venue_short)))
F1["per"] = pd.cut(F1.year, [1999,2006,2012,2018,2025], labels=["2000–06","2007–12","2013–18","2019–25"])
S = F1.dropna(subset=["cl"]).groupby(["per","cl"], observed=True).size().unstack(fill_value=0)
S = S.div(S.sum(axis=1), axis=0)*100; S = S[list(PAL)]
fig, ax = plt.subplots(figsize=(7.2, 3.6)); bot = np.zeros(len(S))
for c in S.columns:
    ax.bar(S.index.astype(str), S[c].values, bottom=bot, color=PAL[c], label=c, width=.65)
    for xx, (h, b0) in enumerate(zip(S[c].values, bot)):
        if h > 4: ax.text(xx, b0 + h/2, f"{h:.0f}", ha="center", va="center", fontsize=7, color="white")
    bot += S[c].values
ax.set_ylabel("Share of papers (%)"); ax.legend(fontsize=7, frameon=False, bbox_to_anchor=(1.01, 1), loc="upper left")
fig.tight_layout(); fig.savefig("fig3_journal_clusters.png", dpi=300); plt.close(); S.round(1).to_csv("fig3_data.csv")

# Figure 4
P = pd.read_csv("m5b_common.csv", index_col=0)[["continuing_within","continuing_reweight","entry","exit"]]
tot4 = pd.read_csv("m5b_common.csv", index_col=0).delta.values
P.index = [lab(i) for i in P.index]
spec_all = [4.3,.1,.9,2.8,-.2,-1.2,-2.2,-1.9,-1.1,-.8,-.4,-.2]; spec_com = [.5,.1,1.2,4.1,.2,-.8,-2.0,-1.5,-1.2,-.5,-.3,0]
fig, axs = plt.subplots(1, 2, figsize=(11, 5.0), sharey=True, gridspec_kw={"width_ratios": [1.5, 1]})
stacked(axs[0], P, ["#2a6f97","#9ecae1","#8f2d56","#d9a5b3"], ["Continuing authors: within","Continuing authors: reweighting","Entrants","Leavers"])
axs[0].plot(tot4, np.arange(12), "o", color="k", ms=4, label="Total change", zorder=5)
axs[0].set_xlabel("Contribution (pp), 16 common journals, 2010–14 → 2020–24")
axs[0].legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(.5, -.12), ncol=3)
axs[0].set_title("(a) Who changed the map", loc="left", fontsize=9)
y = np.arange(12)
axs[1].barh(y-.19, spec_all, .38, color="#bbbbbb", label="All journals"); axs[1].barh(y+.19, spec_com, .38, color="#8f2d56", label="Common 16 journals")
axs[1].axvline(0, color="k", lw=.6); axs[1].legend(frameon=False, fontsize=7, loc="lower right")
axs[1].set_xlabel("Cohort specialization (pp vs. all authors)"); axs[1].set_title("(b) What 2019–25 newcomers brought", loc="left", fontsize=9)
fig.tight_layout(); fig.savefig("fig4_people.png", dpi=300); plt.close()
print("저장 완료")
