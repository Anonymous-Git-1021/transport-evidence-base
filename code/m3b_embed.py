import json, numpy as np, pandas as pd
from pathlib import Path
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
D = Path("transport-atlas-data"); rng = np.random.default_rng(20261220)
idx = json.load(open(D/"paper_index.json", encoding="utf-8")); keys = {str(k).lower(): v for k, v in idx["doi_to_idx"].items()}
raw = np.fromfile(D/"paper_emb.bin", dtype=np.uint8).reshape(-1, 772)
Q = raw[:, :768].view(np.int8).astype(np.float32); E = Q/np.maximum(np.linalg.norm(Q, axis=1), 1e-9)[:, None]
F1 = pd.read_csv("analysis_data/final/F1_papers.csv", usecols=["doi_norm","venue_short","year"]).dropna()
F1 = F1[F1.year.between(2000, 2025)].copy()
F1["i"] = F1.doi_norm.astype(str).str.lower().str.replace(r"^https?://(dx\.)?doi\.org/", "", regex=True).str.strip().map(keys)
F1 = F1.dropna(subset=["i"]).copy(); F1["i"] = F1.i.astype(int)
mu = E[F1.i.values].mean(0); Z = E - mu; Z /= np.maximum(np.linalg.norm(Z, axis=1), 1e-9)[:, None]   # 공통 성분 제거 후 단위화
cs = lambda a, b: 1 - a @ b/(np.linalg.norm(a)*np.linalg.norm(b))
W = [(2000, 2006), (2007, 2012), (2013, 2018), (2019, 2025)]
A0, A1 = F1[F1.year.between(*W[0])], F1[F1.year.between(*W[-1])]
cen = lambda A: {v: Z[g.i.values].mean(0) for v, g in A.groupby("venue_short")}
n0, n1 = A0.venue_short.value_counts(), A1.venue_short.value_counts(); c0, c1 = cen(A0), cen(A1)
pd.set_option("display.width", 200); pd.set_option("display.float_format", lambda x: f"{x:.3f}")

# (1) 저널 자기 이동 vs 무작위 분할 잡음 하한
rows = []
for v in c0:
    if v in c1 and n0[v] >= 100 and n1[v] >= 100:
        pool = F1[F1.venue_short.isin([v]) & (F1.year.between(*W[0]) | F1.year.between(*W[-1]))].i.values
        fl = []
        for _ in range(30):
            p = rng.permutation(pool); fl.append(cs(Z[p[:n0[v]]].mean(0), Z[p[n0[v]:n0[v]+n1[v]]].mean(0)))
        rows.append(dict(venue=v, n0=n0[v], n1=n1[v], drift=cs(c0[v], c1[v]), floor=np.mean(fl), ratio=cs(c0[v], c1[v])/np.mean(fl)))
Dr = pd.DataFrame(rows).sort_values("ratio", ascending=False); print("[저널 자기 이동 / 잡음 하한 (중심화 임베딩)]"); print(Dr.to_string(index=False))
Dr.to_csv("m3b_drift.csv", index=False, encoding="utf-8-sig")

# (2) 후기 저널 군집 (평균 연결, 5개)
big = [v for v in c1 if n1[v] >= 150]
M = np.array([[cs(c1[a], c1[b]) for b in big] for a in big]); np.fill_diagonal(M, 0)
cl = fcluster(linkage(squareform(M, checks=False), "average"), 5, "maxclust")
groups = {k: [v for v, c in zip(big, cl) if c == k] for k in sorted(set(cl))}
print("\n[후기 저널 군집(k=5)]")
for k, vs in groups.items(): print(k, "|", ", ".join(f"{v}({n1[v]})" for v in vs))
cc = {k: np.mean([c1[v] for v in vs], axis=0) for k, vs in groups.items()}
allc = F1.groupby("venue_short").apply(lambda g: Z[g.i.values].mean(0), include_groups=False)
asg = {v: min(cc, key=lambda k: cs(allc[v], cc[k])) for v in allc.index}
F1["cl"] = F1.venue_short.map(asg)
Sh = F1.groupby([pd.cut(F1.year, [1999]+[w[1] for w in W], labels=[f"{a}-{b}" for a, b in W]), "cl"], observed=True).size().unstack(fill_value=0)
Sh = Sh.div(Sh.sum(1), axis=0)*100; print("\n[군집별 논문 질량 비중 %]"); print(Sh.round(1).to_string())
print("\n[군집 배정(전체 저널)]", {k: sorted(v for v, c in asg.items() if c == k) for k in cc})
# (3) 중심화 후 TRR–T-ITS, TR-A–T-ITS 거리 (초기 T-ITS 표본 작음 주의)
for a, b in [("TRR", "T-ITS"), ("TR-A", "T-ITS"), ("TRR", "TR-A")]:
    if all(x in c0 and x in c1 for x in (a, b)): print(f"{a}–{b} 거리: 초기 {cs(c0[a], c0[b]):.3f} → 후기 {cs(c1[a], c1[b]):.3f} (초기 n: {n0[a]}, {n0[b]})")