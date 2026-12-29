import numpy as np, pandas as pd, scipy.sparse as sp, time
from pathlib import Path
import statsmodels.api as sm
FIN = Path("./analysis_data/final")
P0, P1 = (2010, 2014), (2020, 2024)
B = 300; TOL = 0.03
COMPS = ["within", "between", "entry", "exit"]
rng = np.random.default_rng(777)
t0 = time.time()

# ---- 1. 결측 모형 (논문 단위, 창 내 in_sample) ----
F1 = pd.read_csv(FIN / "F1_papers.csv", usecols=["pid", "year", "venue_short", "topic150", "in_sample"])
F1["pid"] = F1.pid.astype(str)
F1 = F1[F1.year.between(2000, 2025) & F1.in_sample.astype(str).str.lower().isin(["true", "1"])].copy()
F1["has"] = F1.topic150.notna().astype(int)
pal = pd.read_csv(FIN.parent / "paper_author_long.csv", usecols=["pid", "name_norm"], low_memory=False).dropna().drop_duplicates()
pal["pid"] = pal.pid.astype(str)
na = pal.groupby("pid").name_norm.size().rename("n_auth")
npp = pal.groupby("name_norm").pid.nunique().rename("n_pap")
first = pal.drop_duplicates("pid").merge(npp, on="name_norm").set_index("pid").n_pap.rename("n_first")
F1 = F1.merge(na, on="pid", how="left").merge(first, on="pid", how="left")
F1["n_auth"] = F1.n_auth.fillna(1); F1["n_first"] = F1.n_first.fillna(1)
X = pd.get_dummies(F1[["venue_short"]], drop_first=True).astype(float)
X["year"] = (F1.year - 2012.5) / 7.5
X["la"] = np.log(F1.n_auth); X["solo"] = (F1.n_auth == 1).astype(float); X["lf"] = np.log(F1.n_first)
m = sm.GLM(F1.has, sm.add_constant(X), family=sm.families.Binomial()).fit(maxiter=100)
F1["p"] = m.predict(sm.add_constant(X))
print(f"결측 모형 논문 {len(F1):,} | 보유율 {F1.has.mean():.3f} | p̂ 평균 {F1.p.mean():.3f}")
h = F1[F1.has == 1].copy()
h["w_ipw"] = 1 / h.p
h["w_ipw"] /= h.w_ipw.mean()
lo, hi = h.w_ipw.quantile([.01, .99])
h["w_trim"] = h.w_ipw.clip(lo, hi); h["w_trim"] /= h.w_trim.mean()
q = h.w_ipw.quantile([.01, .5, .9, .99, 1]).round(3).to_dict()
ess = lambda w: w.sum() ** 2 / (w ** 2).sum() / len(w)
print("가중치 분위수:", q)
print(f"유효표본비(ESS/n): IPW {ess(h.w_ipw):.3f} | 절단 {ess(h.w_trim):.3f}")
print(f"positivity: p̂<0.05 비율 {(F1.p < .05).mean():.4f}, p̂<0.10 비율 {(F1.p < .10).mean():.4f}")

# ---- 2. 4항 분해 ----
F2 = pd.read_csv(FIN / "F2_author_paper.csv", usecols=["pid", "name_norm", "year", "topic150", "w"])
F2["pid"] = F2.pid.astype(str)
F2 = F2.dropna(subset=["name_norm", "topic150"]).merge(h[["pid", "w_ipw", "w_trim"]], on="pid", how="inner")
F2["a"] = pd.factorize(F2.name_norm)[0]; F2["k"] = F2.topic150.astype(int)
nA, K = F2.a.max() + 1, int(F2.k.max()) + 1
s = F2[F2.year.between(*P0) | F2.year.between(*P1)]
sa, sk, sy = s.a.values, s.k.values, s.year.values

def mats(wv):
    return [sp.csr_matrix((wv[(sy >= y0) & (sy <= y1)], (sa[(sy >= y0) & (sy <= y1)], sk[(sy >= y0) & (sy <= y1)])), shape=(nA, K)) for (y0, y1) in (P0, P1)]

def shares(X0, X1):
    m0, m1 = X0.sum(1).A1, X1.sum(1).A1; M0, M1 = m0.sum(), m1.sum()
    C, N, Xx = (m0 > 0) & (m1 > 0), (m1 > 0) & (m0 == 0), (m0 > 0) & (m1 == 0)
    t0_, t1_ = m0 / M0, m1 / M1; tb, dt = (t0_ + t1_) / 2, t1_ - t0_
    inv = lambda v: np.divide(1.0, v, out=np.zeros_like(v), where=v > 0)
    S0n, S1n = sp.diags(inv(m0)) @ X0, sp.diags(inv(m1)) @ X1
    S0, S1 = X0.sum(0).A1 / M0, X1.sum(0).A1 / M1; Sb = (S0 + S1) / 2; dS = S1 - S0
    r = {"within": (S1n - S0n).T @ (tb * C), "between": ((S0n + S1n) / 2).T @ (dt * C) - Sb * (dt * C).sum(),
         "entry": S1n.T @ (t1_ * N) - Sb * (t1_ * N).sum(), "exit": -(S0n.T @ (t0_ * Xx) - Sb * (t0_ * Xx).sum())}
    den = dS @ dS
    return {c: r[c] @ dS / den for c in COMPS}

base_w = {"비가중": s.w.values, "IPW": (s.w * s.w_ipw).values, "IPW(절단)": (s.w * s.w_trim).values}
pt = {k: shares(*mats(v)) for k, v in base_w.items()}
CI = {}
for k, v in base_w.items():
    res = []
    for _ in range(B):
        mult = rng.poisson(1.0, nA)[sa]
        X0, X1 = mats(v * mult)
        if X0.sum() == 0 or X1.sum() == 0: continue
        res.append(shares(X0, X1))
    bt = pd.DataFrame(res); CI[k] = {c: bt[c].quantile([.025, .975]).values for c in COMPS}

rows = []
for c in COMPS:
    r = {"성분": c}
    for k in base_w:
        r[k] = pt[k][c]; r[k + "_lo"], r[k + "_hi"] = CI[k][c]
    r["차이(IPW-비가중)"] = pt["IPW"][c] - pt["비가중"][c]
    r["차이(절단-비가중)"] = pt["IPW(절단)"][c] - pt["비가중"][c]
    ov = lambda a, b: max(CI[a][c][0], CI[b][c][0]) <= min(CI[a][c][1], CI[b][c][1])
    r["구간겹침"] = ov("비가중", "IPW") and ov("비가중", "IPW(절단)")
    rows.append(r)
T = pd.DataFrame(rows)
pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda x: f"{x:.4f}")
print(); print(T[["성분", "비가중", "IPW", "IPW(절단)", "차이(IPW-비가중)", "차이(절단-비가중)", "구간겹침"]].to_string(index=False))
rk = lambda k: tuple(sorted(COMPS, key=lambda c: -pt[k][c]))
ok_diff = (T["차이(IPW-비가중)"].abs() < TOL).all() and (T["차이(절단-비가중)"].abs() < TOL).all()
ok_rank = rk("비가중") == rk("IPW") == rk("IPW(절단)")
print(f"\n성분 순위(비가중): {rk('비가중')} | IPW: {rk('IPW')} | 절단: {rk('IPW(절단)')}")
print(f"사전 기준 판정: |차이|<{TOL} {ok_diff} | 구간겹침 {T.구간겹침.all()} | 순위유지 {ok_rank} -> {'유지' if ok_diff and T.구간겹침.all() and ok_rank else '일부 불충족: 해당 성분을 본문에 명시'}")
T.to_csv("ipw_b1.csv", index=False, encoding="utf-8-sig")
print(f"완료 {time.time()-t0:.0f}s")