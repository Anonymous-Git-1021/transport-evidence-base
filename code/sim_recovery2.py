import numpy as np, pandas as pd
src = open("sim_recovery.py", encoding="utf-8").read()
exec(src[:src.index("sc = {")])        # D, JC, JN, A, K, prof, T0c, Tn, MNEW, z, build, decomp, tilt 재사용
pd.set_option("display.width", 200); pd.set_option("display.float_format", lambda v: f"{v:.3f}")

def build_trr(kprof, t1share=0.13):
    T0 = np.r_[T0c, np.zeros(JN)]
    P = prof.copy(); P[0] = P[0]*np.exp(-kprof*u); P[0] /= P[0].sum()          # 저널 0을 K(인프라) 편중으로
    S0j = P.copy(); S0j[JC:] = T0c @ P[:JC]
    Tc1 = np.r_[t1share, T0c[1:]/T0c[1:].sum()*(1-MNEW-t1share)]
    return T0, np.r_[Tc1, Tn], S0j, S0j.copy()                               # 저널 내부 변화는 심지 않음

rows = []
for kp in [0.0, 1.0, 2.0, 3.0]:
    d, wi, re, en = decomp(*build_trr(kp)); a = np.abs(np.array([wi[K], re[K], en[K]]))
    rows.append(dict(k_profile=kp, delta_K=d[K], within_K=wi[K], reweight_K=re[K], entry_K=en[K], share_rew_K=a[1]/a.sum() if a.sum() > 1e-9 else np.nan, delta_A=d[A]))
print("[(a) TRR형 지배 저널의 질량만 64%→13%로 축소, 저널 내부 변화 없음: 영역 K(인프라) 경로 기여 %p]")
print(pd.DataFrame(rows).to_string(index=False))

print("\n[(b) 초기 수록 불완전성 확대: 영역 K와 A의 가짜 변화 %p (실제 변화 없음)]")
out = []
for ncov in [4, 8]:
    cov = 1 + np.argsort(-z[1:])[:ncov]                                      # build()가 읽는 전역 cov 교체
    for c in [0.6, 0.8, 0.95]:
        d, wi, re, en = decomp(*build(c=c)); out.append(dict(n_undercovered=ncov, undercount=c, delta_K=d[K], reweight_K=re[K], delta_A=d[A], reweight_A=re[A]))
print(pd.DataFrame(out).to_string(index=False))
