import numpy as np, pandas as pd, time
from pathlib import Path
FIN = Path("./analysis_data/final")
TAUS = list(range(2005, 2022)); W = 5; B = 300
rng = np.random.default_rng(20261217); t0 = time.time()

F2 = pd.read_csv(FIN / "F2_author_paper.csv", usecols=["pid","name_norm","year","venue_short","topic150","w"])
F2 = F2.dropna(subset=["name_norm","venue_short","topic150"])
F2 = F2[F2.year.between(1995, 2025)].reset_index(drop=True)
a = pd.factorize(F2.name_norm)[0]; v = pd.factorize(F2.venue_short)[0]; k = F2.topic150.astype(int).values
nA, V, K = a.max()+1, v.max()+1, int(k.max())+1
idx = v*K + k; wv = F2.w.values; yr = F2.year.values
rows_y = {y: np.where(yr == y)[0] for y in range(1995, 2026)}
print(f"행 {len(F2):,} | 저자 {nA:,} | 저널 {V} | 토픽 {K}")

def year_arrays(w):
    return {y: np.bincount(idx[r], weights=w[r], minlength=V*K) for y, r in rows_y.items()}

def js(p, q):
    p = p/p.sum(); q = q/q.sum(); m = .5*(p+q)
    f = lambda x, y: np.sum(x[x > 0]*np.log(x[x > 0]/y[x > 0]))
    return .5*f(p, m) + .5*f(q, m)

def window(Y, y0, y1):
    return sum(Y[y] for y in range(y0, y1+1)).reshape(V, K)

def metrics(Y, tau):
    A0, A1 = window(Y, tau-W, tau-1), window(Y, tau, tau+W-1)
    m0, m1 = A0.sum(1), A1.sum(1); M0, M1 = m0.sum(), m1.sum()
    S0, S1 = A0.sum(0)/M0, A1.sum(0)/M1; Sb = (S0+S1)/2
    T0, T1 = m0/M0, m1/M1
    d = lambda A, m: np.divide(A, m[:, None], out=np.zeros_like(A), where=m[:, None] > 0)
    Sv0, Sv1 = d(A0, m0), d(A1, m1)
    both, only1, only0 = (m0 > 0)&(m1 > 0), (m1 > 0)&(m0 == 0), (m0 > 0)&(m1 == 0)
    # freeze: 저널 비중을 P0로 고정
    Scf = (T0[both, None]*Sv1[both]).sum(0) + (T0[only0, None]*Sv0[only0]).sum(0)
    Scf = Scf/Scf.sum()
    # subtract: venue 항(식 11)을 S1에서 제거
    ven = ((T1-T0)[both, None]*((Sv0[both]+Sv1[both])/2 - Sb)).sum(0) \
        + (T1[only1, None]*(Sv1[only1]-Sb)).sum(0) - (T0[only0, None]*(Sv0[only0]-Sb)).sum(0)
    Ssub = np.clip(S1-ven, 0, None); Ssub = Ssub/Ssub.sum()
    return dict(js=js(S0, S1), js_freeze=js(S0, Scf), js_sub=js(S0, Ssub), S0=S0, S1=S1, M0=M0, M1=M1, venue_l1=np.abs(ven).sum())

def floor(S0, S1, M0, M1, reps=40):
    pool = (S0*M0 + S1*M1)/(M0+M1); n0, n1 = int(round(M0)), int(round(M1))
    return float(np.mean([js(rng.multinomial(n0, pool).astype(float), rng.multinomial(n1, pool).astype(float)) for _ in range(reps)]))

Y0 = year_arrays(wv); rows = []
for tau in TAUS:
    m = metrics(Y0, tau); fl = floor(m["S0"], m["S1"], m["M0"], m["M1"])
    ex = lambda x: max(x-fl, 0)
    rows.append(dict(tau=tau, js=m["js"], floor=fl, red_freeze=1-m["js_freeze"]/m["js"], red_sub=1-m["js_sub"]/m["js"],
                     red_freeze_ex=1-ex(m["js_freeze"])/max(ex(m["js"]), 1e-12), red_sub_ex=1-ex(m["js_sub"])/max(ex(m["js"]), 1e-12),
                     venue_L1=m["venue_l1"]))
R = pd.DataFrame(rows).set_index("tau")
pd.set_option("display.width", 220); pd.set_option("display.float_format", lambda x: f"{x:.4f}")
print(); print(R.to_string())

# 부트스트랩: 저자 단위 Poisson 승수
bs = {"freeze": np.zeros((B, len(TAUS))), "sub": np.zeros((B, len(TAUS)))}
for b in range(B):
    mult = rng.poisson(1.0, nA).astype(float); Yb = year_arrays(wv*mult[a])
    for i, tau in enumerate(TAUS):
        m = metrics(Yb, tau); bs["freeze"][b, i] = 1-m["js_freeze"]/m["js"]; bs["sub"][b, i] = 1-m["js_sub"]/m["js"]
tt = np.array(TAUS); late, early = (tt >= 2019)&(tt <= 2020), (tt >= 2008)&(tt <= 2015)
print("\n=== 사전 규칙: D = 감소율(τ 2019-2021 평균) - 감소율(τ 2005-2015 평균) ===")
verdict = []
for nm, col in (("freeze", "red_freeze"), ("sub", "red_sub")):
    D = R[col].values[late].mean() - R[col].values[early].mean()
    Db = bs[nm][:, late].mean(1) - bs[nm][:, early].mean(1); lo, hi = np.percentile(Db, [2.5, 97.5])
    print(f"{nm:8s} D = {D:+.4f}  [{lo:+.4f}, {hi:+.4f}]  | 구간이 0 배제: {lo > 0 or hi < 0}")
    verdict.append((D, lo, hi))
sig = all((l > 0 or h < 0) for _, l, h in verdict) and np.sign(verdict[0][0]) == np.sign(verdict[1][0])
print("판정:", "venue 구성이 2020 부근 가속에 특이적으로 기여" if sig else "구분 불가(2020 특이적 venue 기여를 확인하지 못함)")
R.to_csv("c1_venue_cf.csv", encoding="utf-8-sig")
print(f"완료 {time.time()-t0:.0f}s")