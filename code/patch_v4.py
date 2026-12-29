s = open("speccurve_v3.py", encoding="utf-8").read()
R = [('"hspace": 0.38', '"hspace": 0.2'),
     ('label="Infrastructure, total change < 2 pp (not interpreted)"', 'label="Infrastructure, <2 pp (not interpreted)"'),
     ('ax[1].legend(frameon=False, fontsize=7, ncol=2, loc="lower center", bbox_to_anchor=(.5, 1.02), columnspacing=1.2, handletextpad=.3)',
      'ax[1].legend(frameon=False, fontsize=7, ncol=1, loc="lower left", bbox_to_anchor=(0.0, 0.0), handletextpad=.3, labelspacing=.35)'),
     ('fig5_speccurve_v3', 'fig5_speccurve_v4')]
for a, b in R:
    print(("적용 " if a in s else "누락 ") + a[:50]); s = s.replace(a, b)
open("speccurve_v4.py", "w", encoding="utf-8").write(s)
