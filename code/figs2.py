src = open("figs.py", encoding="utf-8").read()
# 그림 2: 범례 위치, 총변화 표기
src = src.replace('ax.legend(frameon=False, fontsize=7, loc="lower right")\nfig.tight_layout(); fig.savefig("fig2_pathways.png"',
 'ax.legend(frameon=False, fontsize=7, loc="upper left", bbox_to_anchor=(0.0, 0.62))\n'
 'tot = pd.read_csv("dom_decomp4.csv", index_col=0).delta_pp; tot.index = [lab(i) for i in tot.index]\n'
 'for yy, nm in enumerate(D.index): ax.text(max(D.loc[nm].clip(lower=0).sum(), 0) + .3, yy, f"{tot[nm]:+.1f}", va="center", fontsize=7)\n'
 'fig.tight_layout(); fig.savefig("fig2_pathways.png"')
# 그림 4: 범례를 축 밖으로, x라벨 단축, (b) y라벨 제거
src = src.replace('axs[0].legend(frameon=False, fontsize=7, loc="lower right")', 'axs[0].legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(.5, -.14), ncol=2)')
src = src.replace('"Specialization of 2019–25 first-appearance cohort (pp vs. all authors)"', '"Cohort specialization (pp vs. all authors)"')
src = src.replace('axs[1].set_yticks(y); axs[1].set_yticklabels(names)', 'axs[1].set_yticks(y); axs[1].set_yticklabels([])')
src = src.replace('axs[1].legend(frameon=False, fontsize=7)', 'axs[1].legend(frameon=False, fontsize=7, loc="lower right")')
src = src.replace('gridspec_kw={"width_ratios": [1.25, 1]}', 'gridspec_kw={"width_ratios": [1.5, 1]}, sharey=True')
# 그림 3: 의미 있는 색, 막대 내 %
src = src.replace('color=cm(2*i), label=c, width=.65); bot += S[c].values',
 'color=PAL[c], label=c, width=.65)\n    for xx, (h, b0) in enumerate(zip(S[c].values, bot)):\n        if h > 4: ax.text(xx, b0 + h/2, f"{h:.0f}", ha="center", va="center", fontsize=7, color="white")\n    bot += S[c].values')
src = src.replace('S = S[list(CL)]; fig, ax', 'PAL = {"General & engineering (incl. TRR)":"#8c8c8c","Safety & driver":"#b9b9b9","Policy & behavior":"#4a90c2","Operations & optimization":"#e9a03b","ITS & intelligent vehicles":"#8f2d56","Electrification":"#2a6f4f"}\nS = S[list(PAL)]; fig, ax')
# 그림 1: 2025 부분 연도 주석
src = src.replace('ax.set_xlabel("Year")', 'ax.axvspan(2024.5, 2025.4, color="#eeeeee", zorder=0); ax.text(2024.9, ax.get_ylim()[1]*.97, "partial\\nyear", fontsize=6, ha="center", va="top")\nax.set_xlabel("Year")', 1)
exec(compile(src, "figs_patched", "exec"))
