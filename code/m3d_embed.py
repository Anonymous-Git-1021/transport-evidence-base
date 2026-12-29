import numpy as np, pandas as pd
src = open("m3b_embed.py", encoding="utf-8").read()
exec(src[:src.index("# (1)")])          # Z, F1, cs, A0, A1, n0, n1, rng 재사용
B = 200
pool0 = {v: A0[A0.venue_short == v].i.values for v in n0.index}
pool1 = {v: A1[A1.venue_short == v].i.values for v in n1.index}
cen = lambda ii, m: Z[rng.choice(ii, m)].mean(0)       # 같은 크기 m, 복원추출
print("[표본 크기를 맞춘 저널 쌍 거리 변화 (두 시기 모두 초기 논문 수로 재표집)]")
rows = []
for a, b in [("TRR","T-ITS"), ("TR-A","T-ITS"), ("TRR","TR-A"), ("TRR","TR-C"), ("TR-A","TranspPol"), ("TR-C","T-ITS"), ("AAP","TR-F")]:
    if not all(x in pool0 and x in pool1 for x in (a, b)): continue
    ma, mb = len(pool0[a]), len(pool0[b])
    e = np.array([cs(cen(pool0[a], ma), cen(pool0[b], mb)) for _ in range(B)])
    l = np.array([cs(cen(pool1[a], ma), cen(pool1[b], mb)) for _ in range(B)])
    d = l - e; lo, hi = np.percentile(d, [2.5, 97.5])
    rows.append(dict(pair=f"{a}–{b}", n_a=ma, n_b=mb, early=e.mean(), late_matched=l.mean(), change=d.mean(), lo=lo, hi=hi, excl0=(lo > 0 or hi < 0)))
R = pd.DataFrame(rows); pd.set_option("display.width", 200); pd.set_option("display.float_format", lambda x: f"{x:.3f}")
print(R.to_string(index=False)); R.to_csv("m3d_matched.csv", index=False, encoding="utf-8-sig")