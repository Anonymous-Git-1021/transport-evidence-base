import numpy as np, pandas as pd, scipy.sparse as sp, time
from pathlib import Path
FIN = Path("./analysis_data/final")
PW = ((2020, 2022), (2023, 2025))
NPERM, NREP = 2000, 3
rng = np.random.default_rng(4321)

F7 = pd.read_csv(FIN / "F7_oa_author_ids.csv")
F1 = pd.read_csv(FIN / "F1_papers.csv", usecols=["pid", "year", "topic150"]).dropna(subset=["topic150"])
RISK = set(pd.read_csv(FIN / "F2_risk_names.csv").name_norm)
base = F7.merge(F1, on="pid")
base["k"] = base.topic150.astype(int)
K = int(F1.topic150.max()) + 1

def jsdiv(P, Q):
    P = P / P.sum(0, keepdims=True); Q = Q / Q.sum(0, keepdims=True); M = (P + Q) / 2
    f = lambda a, b: np.where(a > 0, a * np.log(np.where(a > 0, a, 1) / np.where(b > 0, b, 1)), 0).sum(0)
    return .5 * f(P, M) + .5 * f(Q, M)

def excess(d, key):
    d = d.dropna(subset=[key]).drop_duplicates(["pid", key]).copy()
    d["w"] = 1.0 / d.groupby("pid")[key].transform("size")
    d = d[d.year.between(PW[0][0], PW[1][1])]
    a = pd.factorize(d[key])[0]; nA = a.max() + 1
    X = []
    for (y0, y1) in PW:
        m = d.year.between(y0, y1).values
        X.append(sp.csr_matrix((d.w.values[m], (a[m], d.k.values[m])), shape=(nA, K)))
    m0, m1 = X[0].sum(1).A1, X[1].sum(1).A1
    cont = np.where((m0 > 0) & (m1 > 0))[0]
    A0, A1 = X[0][cont].tocsr(), X[1][cont].tocsr(); n = len(cont)
    obs = jsdiv(A0.sum(0).A1[:, None], A1.sum(0).A1[:, None])[0]
    ex, nm = [], []
    for _ in range(NREP):
        Z = (rng.random((n, NPERM)) < 0.5).astype(np.float32)
        S0 = A0.T @ (1 - Z) + A1.T @ Z; S1 = A0.T @ Z + A1.T @ (1 - Z)
        nl = jsdiv(S0, S1); ex.append(obs - nl.mean()); nm.append(nl.mean())
    return dict(지속저자=n, 관측=obs, 귀무평균=np.mean(nm), 초과=np.mean(ex), 반복SD=np.std(ex, ddof=1))

t0 = time.time()
V = {"ID(OpenAlex)": ("oa_id", base),
     "이름(위험군 제외)": ("name_norm", base[~base.name_norm.isin(RISK)]),
     "이름(제외 없음)": ("name_norm", base)}
rows = []
for nm, (key, d) in V.items():
    r = excess(d, key); r["식별"] = nm; rows.append(r); print(nm, "완료", f"{time.time()-t0:.0f}s")
T = pd.DataFrame(rows)[["식별", "지속저자", "관측", "귀무평균", "초과", "반복SD"]]
pd.set_option("display.width", 200); pd.set_option("display.float_format", lambda x: f"{x:.5f}")
print(); print(T.to_string(index=False))
e = T.set_index("식별").초과
print(f"\nID / 이름(위험군 제외) 초과 이동 비: {e['ID(OpenAlex)'] / e['이름(위험군 제외)']:.3f}")
print(f"이름(제외 없음) / 이름(위험군 제외) 초과 이동 비: {e['이름(제외 없음)'] / e['이름(위험군 제외)']:.3f}")
T.to_csv("id_ratio.csv", index=False, encoding="utf-8-sig")