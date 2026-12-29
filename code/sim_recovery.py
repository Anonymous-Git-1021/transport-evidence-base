import numpy as np, pandas as pd, time
rng = np.random.default_rng(20261225); t0 = time.time()
D, JC, JN = 12, 16, 18; J = JC+JN; A, K = 0, 10
W_, R_, N_, C_ = 0.6, 0.5, 1.0, 0.6          # 심는 강도 (실행 전 고정)
N0, N1, MNEW, B = 10000, 45000, 0.26, 300
g = np.array([.01, .01, .02, .02, .03, .03, .20, .18, .15, .07, .25, .03]); g /= g.sum()
prof = np.vstack([rng.dirichlet(g*40) for _ in range(J)])
T0c = np.r_[0.64, rng.dirichlet(np.ones(JC-1)*2)*0.36]; Tn = rng.dirichlet(np.ones(JN)*2)*MNEW
S0f = T0c @ prof[:JC]
u = np.zeros(D); u[A], u[K] = 1, -1
z = prof[:JC, A]-prof[:JC, K]; z = (z-z.mean())/z.std(); cov = 1+np.argsort(-z[1:])[:4]
tilt = lambda P, s: P*np.exp(s*u)/(P*np.exp(s*u)).sum(1, keepdims=True)

def build(w=0., r=0., n=0., c=0.):
    T0 = np.r_[T0c, np.zeros(JN)]; S0j = prof.copy(); S0j[JC:] = S0f
    Tc1 = T0c*np.exp(r*z); Tc1 = Tc1/Tc1.sum()*(1-MNEW); T1 = np.r_[Tc1, Tn]
    S1j = S0j.copy(); S1j[:JC] = tilt(S0j[:JC], w); S1j[JC:] = tilt(S0j[JC:], n)
    if c > 0: T0 = T0.copy(); T0[cov] *= (1-c); T0 /= T0.sum()
    return T0, T1, S0j, S1j

def decomp(T0, T1, S0j, S1j):
    com, new = (T0 > 0) & (T1 > 0), (T0 == 0) & (T1 > 0)
    S0, S1 = T0@S0j, T1@S1j; Sb = (S0+S1)/2
    wi = ((T0+T1)/2)[com] @ (S1j-S0j)[com]; re = (T1-T0)[com] @ (((S0j+S1j)/2)[com]-Sb); en = T1[new] @ (S1j[new]-Sb)
    assert np.allclose(S1-S0, wi+re+en, atol=1e-9)
    return (S1-S0)*100, wi*100, re*100, en*100

def draw(T, Sj, N):
    cnt = rng.multinomial(N, T/T.sum()); S = np.zeros_like(Sj)
    for v in np.where(cnt > 0)[0]: S[v] = rng.multinomial(cnt[v], Sj[v]/Sj[v].sum())/cnt[v]
    return cnt/N, S

sc = {"null": {}, "W_within": dict(w=W_), "R_reweight": dict(r=R_), "N_entry": dict(n=N_), "C_coverage": dict(c=C_), "WRN_all": dict(w=W_, r=R_, n=N_)}
pd.set_option("display.width", 220); pd.set_option("display.float_format", lambda v: f"{v:.3f}")

# (1) 기댓값(표본 잡음 없음): 영역 A 기여와 전체 영역 경로 비중
rows = []
for nm, kw in sc.items():
    d, wi, re, en = decomp(*build(**kw)); a = np.array([np.abs(wi).sum(), np.abs(re).sum(), np.abs(en).sum()]); a = a/a.sum() if a.sum() > 1e-12 else a*np.nan
    rows.append(dict(scenario=nm, delta_A=d[A], within_A=wi[A], reweight_A=re[A], entry_A=en[A], delta_K=d[K], share_within=a[0], share_rew=a[1], share_entry=a[2]))
E = pd.DataFrame(rows); print("[(1) 기댓값 교차 반응 행렬: 영역 A(상승 표적) 기여 %p, 전체 영역 경로 비중]"); print(E.to_string(index=False))
s = E.set_index("scenario"); print("\n가산성 점검(A 영역): W+R+N 단독 합 vs 동시 심기")
for c in ["within_A", "reweight_A", "entry_A"]: print(f"  {c}: 단독 합 {s.loc[['W_within','R_reweight','N_entry'], c].sum():+.3f} | 동시 {s.loc['WRN_all', c]:+.3f}")

# (2) 표본 잡음 포함 재현
print(f"\n[(2) 표본 잡음 포함, B={B}, 초기 N={N0:,}, 후기 N={N1:,}] 영역 A 기여 %p: 평균 [95% 구간]")
res = []
for nm, kw in sc.items():
    P = build(**kw); o = []
    for _ in range(B):
        t0o, s0 = draw(P[0], P[2], N0); t1o, s1 = draw(P[1], P[3], N1); d, wi, re, en = decomp(t0o, t1o, s0, s1); o.append([wi[A], re[A], en[A]])
    o = np.array(o); lo, hi = np.percentile(o, [2.5, 97.5], axis=0); m = o.mean(0)
    print(f"{nm:<11}", " | ".join(f"{k} {m[i]:+.2f} [{lo[i]:+.2f},{hi[i]:+.2f}]" for i, k in enumerate(["wit", "rew", "ent"])))
    res.append(dict(scenario=nm, wit=m[0], wit_lo=lo[0], wit_hi=hi[0], rew=m[1], rew_lo=lo[1], rew_hi=hi[1], ent=m[2], ent_lo=lo[2], ent_hi=hi[2]))
pd.DataFrame(res).to_csv("sim_recovery_sampled.csv", index=False, encoding="utf-8-sig")

# (3) 용량-반응: 표적 구성요소가 절댓값 합에서 차지하는 비중(영역 A)
print("\n[(3) 용량-반응: 강도 배율별 표적 구성요소 비중(영역 A, 기댓값)]")
tg = {"w": ("W_within", 0), "r": ("R_reweight", 1), "n": ("N_entry", 2), "c": ("C_coverage", 1)}; base = dict(w=W_, r=R_, n=N_, c=C_); out = []
for k, (nm, idx) in tg.items():
    for f in [0.25, 0.5, 1.0, 1.5]:
        d, wi, re, en = decomp(*build(**{k: base[k]*f})); v = np.array([wi[A], re[A], en[A]]); out.append(dict(mechanism=nm, dose=f, target_pp=v[idx], target_share=abs(v[idx])/np.abs(v).sum()))
Dr = pd.DataFrame(out); print(Dr.to_string(index=False)); Dr.to_csv("sim_recovery_dose.csv", index=False, encoding="utf-8-sig"); E.to_csv("sim_recovery_expected.csv", index=False, encoding="utf-8-sig")
print(f"\n완료 {time.time()-t0:.0f}s | 저장: sim_recovery_expected.csv, sim_recovery_sampled.csv, sim_recovery_dose.csv")
