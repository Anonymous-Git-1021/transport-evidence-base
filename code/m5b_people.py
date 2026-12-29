import numpy as np, pandas as pd
src = open("domains.py", encoding="utf-8").read(); exec(src[src.index("DOM = {"):src.index("EXCL")])
t2d = {t: d for d, ts in DOM.items() for t in ts}; doms = sorted(DOM)
F = pd.read_csv("analysis_data/final/F2_author_paper.csv", usecols=["name_norm","year","venue_short","topic150","w"]).dropna()
F = F[F.year.between(2000, 2025) & ~F.topic150.astype(int).isin([18, 49])].copy()
F["dom"] = F.topic150.astype(int).map(t2d); F = F.dropna(subset=["dom"])
pd.set_option("display.width", 220); pd.set_option("display.float_format", lambda x: f"{x:.2f}")
P0, P1 = (2010, 2014), (2020, 2024)
common = sorted(set(F[F.year.between(2000, 2006)].venue_short) & set(F[F.year.between(2019, 2025)].venue_short))
print(f"공통 저널 {len(common)}개")

def decomp(G, label):
    M = [G[G.year.between(*p)].pivot_table(index="name_norm", columns="dom", values="w", aggfunc="sum", fill_value=0).reindex(columns=doms, fill_value=0) for p in (P0, P1)]
    idx = M[0].index.union(M[1].index); M0, M1 = M[0].reindex(idx, fill_value=0), M[1].reindex(idx, fill_value=0)
    m0, m1 = M0.sum(axis=1).values, M1.sum(axis=1).values; t0, t1 = m0/m0.sum(), m1/m1.sum()
    C, N, X = (m0 > 0)&(m1 > 0), (m1 > 0)&(m0 == 0), (m0 > 0)&(m1 == 0)
    inv = lambda v: np.divide(1.0, v, out=np.zeros_like(v), where=v > 0)
    s0, s1 = M0.values*inv(m0)[:, None], M1.values*inv(m1)[:, None]
    S0, S1 = M0.values.sum(axis=0)/m0.sum(), M1.values.sum(axis=0)/m1.sum(); Sb = (S0+S1)/2
    tb, dt = (t0+t1)/2, t1-t0
    R = pd.DataFrame({"delta": S1-S0,
        "continuing_within": (s1-s0).T @ (tb*C), "continuing_reweight": ((s0+s1)/2).T @ (dt*C) - Sb*(dt*C).sum(),
        "entry": s1.T @ (t1*N) - Sb*(t1*N).sum(), "exit": -(s0.T @ (t0*X) - Sb*(t0*X).sum())}, index=doms)*100
    R["check"] = R.delta - R[["continuing_within","continuing_reweight","entry","exit"]].sum(axis=1)
    print(f"\n[{label} | 저자 P0 {int((m0>0).sum()):,} → P1 {int((m1>0).sum()):,} | 지속 {int(C.sum()):,}, 진입 {int(N.sum()):,}, 이탈 {int(X.sum()):,}] %p")
    print(R.round(2).to_string()); a = R.drop(columns=["delta","check"]).abs().sum(); print("절댓값 합 비중:", (a/a.sum()).round(2).to_dict())
    return R
R_all = decomp(F, "전체 저널"); R_com = decomp(F[F.venue_short.isin(common)], f"공통 {len(common)}개 저널")
R_all.to_csv("m5b_all.csv", encoding="utf-8-sig"); R_com.to_csv("m5b_common.csv", encoding="utf-8-sig")

# 코호트(코퍼스 내 첫 등장 연도), 공통 저널 한정 vs 전체
for label, G in (("전체 저널", F), ("공통 저널", F[F.venue_short.isin(common)])):
    first = G.groupby("name_norm").year.min(); G = G.assign(cohort=pd.cut(G.name_norm.map(first), [1999, 2006, 2012, 2018, 2025], labels=["≤2006","2007-12","2013-18","2019-25"]))
    L = G[G.year.between(2019, 2025)]; ms = L.groupby("cohort", observed=True).w.sum()
    C = L.groupby(["cohort","dom"], observed=True).w.sum().unstack(fill_value=0); C = C.div(C.sum(axis=1), axis=0)*100; tot = L.groupby("dom").w.sum()/L.w.sum()*100
    print(f"\n[{label}] 후기 창 코호트 질량 %:", (ms/ms.sum()*100).round(1).to_dict()); print("영역 특화도(코호트−전체, %p)"); print((C-tot).T.round(1).to_string())