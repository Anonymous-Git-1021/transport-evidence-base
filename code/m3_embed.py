import json, numpy as np, pandas as pd
from pathlib import Path
D = Path("transport-atlas-data")
idx = json.load(open(D/"paper_index.json", encoding="utf-8")); d2i = idx["doi_to_idx"]
print("doi_to_idx 예:", list(d2i.items())[:2]); print("papers[0]:", str(idx["papers"][0])[:200])
raw = np.fromfile(D/"paper_emb.bin", dtype=np.uint8).reshape(-1, 772)
Q = raw[:, :768].view(np.int8).astype(np.float32)
tail = np.ascontiguousarray(raw[:, 768:]).view(np.float32).ravel()
nrm = np.linalg.norm(Q, axis=1)
print(f"행 {len(raw):,} | int8 노름 중앙값 {np.median(nrm):.1f} | 끝 4바이트(float32) 범위 {np.nanmin(tail):.4g}~{np.nanmax(tail):.4g}, 중앙값 {np.nanmedian(tail):.4g}")
E = Q / np.maximum(nrm, 1e-9)[:, None]                      # 방향만 사용(코사인)

F1 = pd.read_csv("analysis_data/final/F1_papers.csv", usecols=["doi_norm","venue_short","year"]).dropna()
F1 = F1[F1.year.between(2000, 2025)]
norm = lambda s: s.astype(str).str.lower().str.replace(r"^https?://(dx\.)?doi\.org/", "", regex=True).str.strip()
F1["d"] = norm(F1.doi_norm); keys = {str(k).lower(): v for k, v in d2i.items()}
F1["i"] = F1.d.map(keys)
print(f"임베딩 매칭 {F1.i.notna().sum():,} / {len(F1):,} ({F1.i.notna().mean()*100:.1f}%)")
F1 = F1.dropna(subset=["i"]); F1["i"] = F1.i.astype(int)
W0, W1 = (2000, 2006), (2019, 2025)
A0, A1 = F1[F1.year.between(*W0)], F1[F1.year.between(*W1)]
print(f"초기 {len(A0):,}편, 후기 {len(A1):,}편 (임베딩 보유)")

def cents(A):
    c, n, br = {}, {}, {}
    for v, g in A.groupby("venue_short"):
        X = E[g.i.values]; m = X.mean(0); c[v] = m; n[v] = len(g)
        mu = m/np.linalg.norm(m); br[v] = 1 - (X @ mu).mean()
    return c, n, br
c0, n0, b0 = cents(A0); c1, n1, b1 = cents(A1)
T0 = {v: n/len(A0) for v, n in n0.items()}; T1 = {v: n/len(A1) for v, n in n1.items()}
cs = lambda a, b: 1 - a @ b / (np.linalg.norm(a)*np.linalg.norm(b))

# (1) 분야 전체 중심점 이동의 정확한 3항 분해
C0 = sum(T0[v]*c0[v] for v in c0); C1 = sum(T1[v]*c1[v] for v in c1); Cb = (C0+C1)/2; dC = C1-C0
com, new, gone = set(c0)&set(c1), set(c1)-set(c0), set(c0)-set(c1)
within = sum((T0[v]+T1[v])/2*(c1[v]-c0[v]) for v in com)
rew = sum((T1[v]-T0[v])*((c0[v]+c1[v])/2-Cb) for v in com)
ent = sum(T1[v]*(c1[v]-Cb) for v in new) if new else 0*dC
ext = -sum(T0[v]*(c0[v]-Cb) for v in gone) if gone else 0*dC
den = dC @ dC
print(f"\n[분야 중심점 이동] 코사인 거리 {cs(C0, C1):.4f} | 분해 오차 {np.linalg.norm(dC-(within+rew+ent+ext)):.1e}")
print("  제곱 이동 비중:", {k: round(float(x @ dC/den), 3) for k, x in [("저널 내부", within), ("기존 저널 재배분", rew), ("신규 진입", ent), ("이탈", ext)]})
# 반사실: 저널 비중을 초기로 고정했을 때의 이동
Ccf = sum(T0[v]*c1[v] for v in com)/sum(T0[v] for v in com)
print(f"  반사실(초기 저널 비중 고정, 공통 저널) 이동 거리 {cs(C0, Ccf):.4f}")

# (2) 저널 위치, 폭, 자기 이동
rows = [dict(venue=v, n0=n0.get(v, 0), n1=n1.get(v, 0), breadth0=b0.get(v, np.nan), breadth1=b1.get(v, np.nan),
             self_drift=cs(c0[v], c1[v]) if v in com and n0[v] >= 100 and n1[v] >= 100 else np.nan,
             d_to_field1=cs(c1[v], C1) if v in c1 else np.nan) for v in sorted(set(c0)|set(c1))]
J = pd.DataFrame(rows); J.to_csv("m3_journals.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 200); pd.set_option("display.float_format", lambda x: f"{x:.3f}")
print("\n[저널별 폭·자기이동·후기 분야 중심과의 거리 (후기 150편 이상)]"); print(J[J.n1 >= 150].sort_values("d_to_field1").to_string(index=False))

# (3) 후기 저널 간 거리: 핵심 저널
big = [v for v in c1 if n1[v] >= 150]
M = pd.DataFrame([[cs(c1[a], c1[b]) for b in big] for a in big], index=big, columns=big); M.to_csv("m3_dist_late.csv", encoding="utf-8-sig")
for v in ["TRR", "T-ITS", "TR-A"]:
    if v in M.index: print(f"\n[{v}와 가까운 저널 5개]", M[v].drop(v).nsmallest(5).round(3).to_dict(), "| 먼 저널 3개", M[v].drop(v).nlargest(3).round(3).to_dict())
b0 = [v for v in c0 if n0[v] >= 100 and v in c1 and n1[v] >= 100]
if "TRR" in b0 and "T-ITS" in b0:
    print(f"\nTRR–T-ITS 거리: 초기 {cs(c0['TRR'], c0['T-ITS']):.3f} → 후기 {cs(c1['TRR'], c1['T-ITS']):.3f}")
# 2차원 투영(그림용)
V = [v for v in big]; X = np.array([c1[v]/np.linalg.norm(c1[v]) for v in V]); X = X - X.mean(0)
U, S_, Vt = np.linalg.svd(X, full_matrices=False); P = U[:, :2]*S_[:2]
pd.DataFrame({"venue": V, "pc1": P[:, 0], "pc2": P[:, 1], "n1": [n1[v] for v in V]}).to_csv("m3_pca_late.csv", index=False, encoding="utf-8-sig")
print("\n저장: m3_journals.csv, m3_dist_late.csv, m3_pca_late.csv")