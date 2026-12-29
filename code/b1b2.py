import numpy as np, pandas as pd, scipy.sparse as sp, time
from pathlib import Path
FIN = Path("./analysis_data/final")
P0, P1 = (2010, 2014), (2020, 2024)
B = 300; NPERM = 2000; NREP = 5
COMPS = ["within", "between", "entry", "exit"]
rng = np.random.default_rng(1234)

F2 = pd.read_csv(FIN / "F2_author_paper.csv", usecols=["pid","name_norm","year","venue_short","topic150","w"])
d = F2.dropna(subset=["name_norm","topic150","venue_short"]).copy()
d["a"] = pd.factorize(d.name_norm)[0]; d["p"] = pd.factorize(d.pid)[0]; d["k"] = d.topic150.astype(int)
nA, nP, K = d.a.max()+1, d.p.max()+1, int(d.k.max())+1
s = d[d.year.between(*P0) | d.year.between(*P1)]
sa, sp_, sk, sy, sw = s.a.values, s.p.values, s.k.values, s.year.values, s.w.values

def mats(wv):
    out = []
    for (y0, y1) in (P0, P1):
        m = (sy >= y0) & (sy <= y1)
        out.append(sp.csr_matrix((wv[m], (sa[m], sk[m])), shape=(nA, K)))
    return out

def shares(X0, X1):
    m0, m1 = X0.sum(1).A1, X1.sum(1).A1; M0, M1 = m0.sum(), m1.sum()
    C, N, X = (m0>0)&(m1>0), (m1>0)&(m0==0), (m0>0)&(m1==0)
    t0, t1 = m0/M0, m1/M1; tb, dt = (t0+t1)/2, t1-t0
    inv = lambda m: np.divide(1.0, m, out=np.zeros_like(m), where=m>0)
    S0n, S1n = sp.diags(inv(m0)) @ X0, sp.diags(inv(m1)) @ X1
    S0, S1 = X0.sum(0).A1/M0, X1.sum(0).A1/M1; Sb = (S0+S1)/2; dS = S1-S0
    r = {"within": (S1n-S0n).T @ (tb*C),
         "between": ((S0n+S1n)/2).T @ (dt*C) - Sb*(dt*C).sum(),
         "entry": S1n.T @ (t1*N) - Sb*(t1*N).sum(),
         "exit": -(S0n.T @ (t0*X) - Sb*(t0*X).sum())}
    den = dS @ dS
    return {c: r[c] @ dS / den for c in COMPS}

def boot(unit):
    res = []
    for _ in range(B):
        mult = rng.poisson(1.0, nA if unit == "author" else nP)
        wv = sw * (mult[sa] if unit == "author" else mult[sp_])
        X0, X1 = mats(wv)
        if X0.sum() == 0 or X1.sum() == 0: continue
        res.append(shares(X0, X1))
    return pd.DataFrame(res)

t0 = time.time()
pt = shares(*mats(sw))
print("=== B1: 저자 단위 vs 논문 단위 부트스트랩 (B=%d) ===" % B)
ba, bp = boot("author"), boot("paper")
rows = []
for c in COMPS:
    qa, qp = ba[c].quantile([.025,.975]).values, bp[c].quantile([.025,.975]).values
    rows.append(dict(성분=c, 점추정=pt[c], 저자_lo=qa[0], 저자_hi=qa[1], 논문_lo=qp[0], 논문_hi=qp[1],
                     폭비_논문대저자=(qp[1]-qp[0])/(qa[1]-qa[0]), 논문부트_편향=bp[c].mean()-pt[c]))
T = pd.DataFrame(rows); pd.set_option("display.width", 220); pd.set_option("display.float_format", lambda x: f"{x:.4f}")
print(T.to_string(index=False))
print("※ 논문 단위는 1편뿐인 저자가 창에서 사라져 편향이 생깁니다(편향 열). 구간 위치보다 '폭 비'를 보고하세요.")
T.to_csv("B1_cluster_boot.csv", index=False, encoding="utf-8-sig")

print("\n=== B2: 지속 저자 초과 이동, 순열 %d회 x %d반복 ===" % (NPERM, NREP))
X0, X1 = mats(sw); m0, m1 = X0.sum(1).A1, X1.sum(1).A1
cont = np.where((m0>0)&(m1>0))[0]; A0, A1 = X0[cont].tocsr(), X1[cont].tocsr(); n = len(cont)
def jsdiv(P, Q):
    P = P/P.sum(0, keepdims=True); Q = Q/Q.sum(0, keepdims=True); M = (P+Q)/2
    k = lambda a, b: np.where(a>0, a*np.log(np.where(a>0, a, 1)/np.where(b>0, b, 1)), 0).sum(0)
    return .5*k(P, M) + .5*k(Q, M)
obs = jsdiv(A0.sum(0).A1[:, None], A1.sum(0).A1[:, None])[0]
print(f"지속 저자 {n:,} | 관측 JS(발산) {obs:.5f}, sqrt {np.sqrt(obs):.5f}")
ex_div, ex_dist = [], []
for rep in range(NREP):
    Z = (rng.random((n, NPERM)) < 0.5).astype(float)
    S0 = A0.T @ (1-Z) + A1.T @ Z; S1 = A0.T @ Z + A1.T @ (1-Z)
    nl = jsdiv(S0, S1)
    ex_div.append(obs - nl.mean()); ex_dist.append(np.sqrt(obs) - np.sqrt(nl).mean())
    print(f"반복 {rep+1}: 초과(발산) {ex_div[-1]:.5f} | 초과(거리=sqrt) {ex_dist[-1]:.5f} | 귀무 평균 {nl.mean():.5f}")
print(f"\n초과(발산) 평균 {np.mean(ex_div):.5f}, 반복 간 SD {np.std(ex_div, ddof=1):.6f}")
print(f"초과(거리) 평균 {np.mean(ex_dist):.5f}, 반복 간 SD {np.std(ex_dist, ddof=1):.6f}")
print(f"완료 {time.time()-t0:.0f}s")
