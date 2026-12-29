s = open("speccurve_v2.py", encoding="utf-8").read()
R = [('"hspace": 0.55', '"hspace": 0.38'),
     ('ax[0].set_ylabel("Pathway share\\n(summed |contributions|)")', 'ax[0].set_ylabel("Pathway share")'),
     ('ax[1].plot(x, S.elec_new, "o"', 'ax[1].plot(x-.17, S.elec_new, "o"'),
     ('ax[1].plot(x, S.ai_rew, "s"', 'ax[1].plot(x+.17, S.ai_rew, "s"'),
     ('a.text(-0.13, 1.02', 'a.text(-0.15, 1.04'),
     ('fig5_speccurve_v2', 'fig5_speccurve_v3')]
for a, b in R:
    print(("적용 " if a in s else "누락 ") + a[:40]); s = s.replace(a, b)
open("speccurve_v3.py", "w", encoding="utf-8").write(s)
