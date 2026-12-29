import numpy as np, pandas as pd
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
src = open("m3b_embed.py", encoding="utf-8").read()
exec(src[:src.index("# (1)")])      # Z, F1, cs, W, A0, A1, c0, c1, n0, n1 재사용
B = 60
def boot_c(A, v):
    ii = A[A.venue_short == v].i.values
    return [Z[rng.choice(ii, len(ii))].mean(0) for _ in range(B)]
print("[저널 쌍 거리: 초기 → 후기, 부트스트랩 95% 구간의 변화량]")
for a, b in [("TRR","T-ITS"), ("TR-A","T-ITS"), ("TRR","TR-A"), ("TRR","TR-C"), ("TR-A","TranspPol")]:
    if all(x in c0 and x in c1 for x in (a, b)):
        e = np.array([cs(x, y) for x, y in zip(boot_c(A0, a), boot_c(A0, b))])
        l = np.array([cs(x, y) for x, y in zip(boot_c(A1, a), boot_c(A1, b))])
        d = l - e; lo, hi = np.percentile(d, [2.5, 97.5])
        print(f"{a}–{b}: {e.mean():.3f} → {l.mean():.3f} | 변화 {d.mean():+.3f} [{lo:+.3f}, {hi:+.3f}] | 0 배제 {lo > 0 or hi < 0} | 초기 n {n0[a]}, {n0[b]}")

big = [v for v in c1 if n1[v] >= 150]
M = np.array([[cs(c1[a], c1[b]) for b in big] for a in big]); np.fill_diagonal(M, 0)
Lk = linkage(squareform(M, checks=False), "average")
allc = F1.groupby("venue_short").apply(lambda g: Z[g.i.values].mean(0), include_groups=False)
bins = [1999] + [w[1] for w in W]; labs = [f"{a}-{b}" for a, b in W]
for k in (4, 5, 6, 7):
    cl = dict(zip(big, fcluster(Lk, k, "maxclust")))
    cc = {c: np.mean([c1[v] for v in big if cl[v] == c], axis=0) for c in set(cl.values())}
    asg = {v: cl.get(v, min(cc, key=lambda c: cs(allc[v], cc[c]))) for v in allc.index}
    print(f"\n=== k={k} ===")
    for c in sorted(cc): print(c, "|", ", ".join(sorted(v for v in asg if asg[v] == c)))
    G = F1.assign(cl=F1.venue_short.map(asg))
    Sh = G.groupby([pd.cut(G.year, bins, labels=labs), "cl"], observed=True).size().unstack(fill_value=0)
    print((Sh.div(Sh.sum(axis=1), axis=0)*100).round(1).to_string())