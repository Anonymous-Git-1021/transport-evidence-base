import numpy as np, pandas as pd
from pathlib import Path
FIN = Path("./analysis_data/final")
DOM = {
 "A 전기화·에너지 기술":[88,125,45,120,39,12,54,115,55,85,148],
 "B EV 충전·도입":[50,1,44,118],
 "C 자율·커넥티드":[66,133,77,37,131,17,21,57,122,68,112,91,51],
 "D AI 센싱·통신·보안":[29,15,139,127,149,5,99,20,58,38,53,130,28,105,113],
 "E 데이터 기반 예측":[69,22,9,42,7,110],
 "F 신모빌리티·접근성":[123,33,48,8,4,129,36,76,144],
 "G 행태·수요·정책":[47,75,87,100,143,101,73,94,59,97,27,140,3,0,92,16,116,23],
 "H 안전·운전자":[30,52,11,145,35,138,64,63,117,132,86,83,40,108,135,61,67,78,2],
 "I 교통류·신호·네트워크":[107,10,137,104,119,13,141,46,90,56,147],
 "J 물류·해운·항공·철도":[79,95,81,98,121,41,124,62,65,111,74,128,70,80],
 "K 인프라·재료·토목":[84,106,26,31,43,136,14,6,96,60,146,93,102,103,109,89,32,126,25,72,24],
 "L 회복탄력성·환경·팬데믹":[134,82,34,19,114,142,71]}
EXCL = {18, 49}
t2d = {t: d for d, ts in DOM.items() for t in ts}
F1 = pd.read_csv(FIN/"F1_papers.csv", usecols=["pid","year","venue_short","topic150"]).dropna(subset=["topic150","venue_short"])
F1 = F1[F1.year.between(2000, 2025)].copy(); F1["k"] = F1.topic150.astype(int)
F1 = F1[~F1.k.isin(EXCL)]; F1["dom"] = F1.k.map(t2d)
print("미배정 토픽:", sorted(set(F1.k[F1.dom.isna()])))
F1 = F1.dropna(subset=["dom"])
pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda x: f"{x:.3f}")

# (1) 영역 점유율 시계열
Y = F1.groupby(["year","dom"]).size().unstack(fill_value=0); Y = Y.div(Y.sum(1), axis=0)*100
Y.to_csv("dom_share_by_year.csv", encoding="utf-8-sig")
print("\n[영역 점유율 %, 5개 연도]"); print(Y.loc[[2000,2006,2012,2019,2025]].T.round(1).to_string())

# (2) 영역 수준 분해: 2000-06 vs 2019-25
W0, W1 = (2000, 2006), (2019, 2025)
A0, A1 = F1[F1.year.between(*W0)], F1[F1.year.between(*W1)]
doms = sorted(DOM)
sh = lambda A, vs=None: (A if vs is None else A[A.venue_short.isin(vs)]).dom.value_counts(normalize=True).reindex(doms).fillna(0)
V0, V1 = A0.venue_short.value_counts(), A1.venue_short.value_counts()
com = V0.index.intersection(V1.index)
S0, S1 = sh(A0), sh(A1)
Sc0, Sc1 = sh(A0, com), sh(A1, com)
T0, T1 = V0/len(A0), V1/len(A1); Tb = (T0.reindex(com)+T1.reindex(com))/2
within = sum(Tb[v]*(sh(A1[A1.venue_short==v]) - sh(A0[A0.venue_short==v])) for v in com)
R = pd.DataFrame({"early":S0*100, "late":S1*100, "delta_pp":(S1-S0)*100,
                  "within_common_pp":within*100, "between_incl_entry_pp":(S1-S0-within)*100,
                  "fixed16_delta_pp":(Sc1-Sc0)*100})
R["between_frac"] = R.between_incl_entry_pp/R.delta_pp
print(f"\n[영역 분해 | 공통 저널 {len(com)}개 | pp]"); print(R.round(2).to_string())
print("\n두 창 합 합계 검산(0이어야 함):", round(R.delta_pp.sum(),6), round(R.within_common_pp.sum()+R.between_incl_entry_pp.sum(),6))
R.to_csv("dom_decomp.csv", encoding="utf-8-sig")

# (3) 저널 질량 변화 상위
J = pd.DataFrame({"early":T0, "late":T1}).fillna(0)*100; J["delta"] = J.late-J.early
print("\n[저널 질량 비중 변화 상위/하위 %p]"); print(pd.concat([J.nlargest(8,"delta"), J.nsmallest(5,"delta")]).round(2).to_string())

# (4) 영역 x 저널(후기 창) 상위 저널 구성
L = A1.groupby(["dom","venue_short"]).size().unstack(fill_value=0)
print("\n[후기 창 영역별 주요 저널 3개]")
for d in doms: print(d, "|", ", ".join(f"{v} {c/L.loc[d].sum()*100:.0f}%" for v,c in L.loc[d].nlargest(3).items()))

# (5) 팬데믹 토픽 71: 연도·저널별
P = F1[F1.year.between(2017, 2025)].assign(c=lambda x: (x.k==71))
print("\n[토픽 71 점유율 %, 연도]"); print((P.groupby("year").c.mean()*100).round(2).to_string())
g = P[P.year>=2020].groupby("venue_short").c.agg(["size","sum","mean"]); g = g[g["size"]>=300].sort_values("mean", ascending=False)
print("\n[2020-25 토픽 71 점유율 %, 저널(논문 300편 이상)]"); print((g.assign(mean=g["mean"]*100)).round(2).head(12).to_string())
fy = P[P.c].groupby("venue_short").year.agg(lambda s: s.min()); 
print("\n[저널별 토픽 71 최초 등장 연도(2017 이후)]"); print(fy.sort_values().head(12).to_string())