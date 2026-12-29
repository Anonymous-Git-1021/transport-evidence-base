import numpy as np, pandas as pd
src = open("domains.py", encoding="utf-8").read(); exec(src[src.index("DOM = {"):src.index("EXCL")])
t2d = {t: d for d, ts in DOM.items() for t in ts}; doms = sorted(DOM)
rng = np.random.default_rng(20261221)
F = pd.read_csv("analysis_data/final/F2_author_paper.csv", usecols=["name_norm","year","venue_short","topic150","w"]).dropna()
F = F[F.year.between(2000, 2025) & ~F.topic150.astype(int).isin([18, 49])].copy()
F["dom"] = F.topic150.astype(int).map(t2d); F = F.dropna(subset=["dom"])
pd.set_option("display.width", 220); pd.set_option("display.float_format", lambda x: f"{x:.2f}")
first = F.groupby("name_norm").year.min()
F["cohort"] = pd.cut(F.name_norm.map(first), [1999, 2006, 2012, 2018, 2025], labels=["≤2006", "2007-12", "2013-18", "2019-25"])

# (M6) 후기 창(2019-25) 코호트별 질량과 영역 구성
L = F[F.year.between(2019, 2025)]
mass = L.groupby("cohort", observed=True).w.sum(); print("[후기 창 코호트별 논문 질량 비중 %]"); print((mass/mass.sum()*100).round(1).to_string())
C = L.groupby(["cohort", "dom"], observed=True).w.sum().unstack(fill_value=0); Cs = C.div(C.sum(axis=1), axis=0)*100
Cs.loc["전체"] = L.groupby("dom").w.sum()/L.w.sum()*100
print("\n[후기 창 영역 구성 %, 코호트별]"); print(Cs.T.round(1).to_string())
print("\n[코호트의 영역 특화도 = 코호트 비중 − 전체 비중, %p]"); print((Cs.drop(index="전체") - Cs.loc["전체"]).T.round(1).to_string())

# (M5) 지속 저자의 영역 간 이동 (2005-12 대 2018-25, 각 창 논문 질량 합 ≥ 3)
def dominant(win):
    g = F[F.year.between(*win)].groupby(["name_norm", "dom"]).w.sum().unstack(fill_value=0)
    return g[g.sum(axis=1) >= 3].idxmax(axis=1), g.sum(axis=1)
d0, _ = dominant((2005, 2012)); d1, _ = dominant((2018, 2025))
com = d0.index.intersection(d1.index); a, b = d0[com], d1[com]
print(f"\n[지속 저자 {len(com):,}명: 주 영역 이동]")
T = pd.crosstab(a, b).reindex(index=doms, columns=doms, fill_value=0); P = T.div(T.sum(axis=1), axis=0)*100
print("행=초기 주 영역, 열=후기 주 영역 (행 비중 %)"); print(P.round(0).to_string())
stay = np.trace(T.values)/T.values.sum()
null = [np.mean(a.values == rng.permutation(b.values)) for _ in range(1000)]
print(f"\n유지 비율 {stay:.3f} | 귀무(후기 영역 재배열) 평균 {np.mean(null):.3f}, 95% 범위 [{np.percentile(null, 2.5):.3f}, {np.percentile(null, 97.5):.3f}]")
net = pd.DataFrame({"초기": T.sum(axis=1), "후기": T.sum(axis=0)}); net["순이동"] = net.후기 - net.초기; net["이탈률%"] = (1 - np.diag(T.values)/np.maximum(net.초기, 1))*100
print("\n[영역별 지속 저자 수(주 영역 기준)]"); print(net.round(0).to_string())
T.to_csv("m5_transition.csv", encoding="utf-8-sig"); Cs.to_csv("m6_cohort_domains.csv", encoding="utf-8-sig")