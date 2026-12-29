import re, numpy as np, pandas as pd
from pathlib import Path
src = open("domains.py", encoding="utf-8").read()
exec(src[src.index("DOM = {"):src.index("EXCL")])
FIN = Path("./analysis_data/final")
t2d = {t: d for d, ts in DOM.items() for t in ts}
F1 = pd.read_csv(FIN/"F1_papers.csv", usecols=["pid","title","year","venue_short","topic150"]).dropna(subset=["topic150","venue_short"])
F1 = F1[F1.year.between(2000, 2025)].copy(); F1["k"] = F1.topic150.astype(int)
F1 = F1[~F1.k.isin({18, 49})]; F1["dom"] = F1.k.map(t2d)
pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda x: f"{x:.2f}")
W0, W1 = (2000, 2006), (2019, 2025)

def split3(F, col):
    A0, A1 = F[F.year.between(*W0)], F[F.year.between(*W1)]
    cats = sorted(F[col].dropna().unique())
    sh = lambda A: A[col].value_counts(normalize=True).reindex(cats).fillna(0)
    V0, V1 = A0.venue_short.value_counts(), A1.venue_short.value_counts()
    T0, T1 = V0/len(A0), V1/len(A1)
    com, new, gone = V0.index.intersection(V1.index), V1.index.difference(V0.index), V0.index.difference(V1.index)
    S0, S1 = sh(A0), sh(A1); Sb = (S0+S1)/2
    sv = lambda A, v: sh(A[A.venue_short == v])
    within = sum(((T0[v]+T1[v])/2) * (sv(A1, v)-sv(A0, v)) for v in com)
    reweight = sum((T1[v]-T0[v]) * (((sv(A0, v)+sv(A1, v))/2) - Sb) for v in com)
    entry = sum(T1[v] * (sv(A1, v)-Sb) for v in new) if len(new) else 0*S0
    exit_ = -sum(T0[v] * (sv(A0, v)-Sb) for v in gone) if len(gone) else 0*S0
    R = pd.DataFrame({"delta_pp": (S1-S0)*100, "within": within*100, "reweight_common": reweight*100, "new_journal_entry": entry*100, "exit": exit_*100})
    R["check"] = R.delta_pp - R[["within","reweight_common","new_journal_entry","exit"]].sum(1)
    return R, len(com), len(new), len(gone)

R, nc, nn, ng = split3(F1, "dom")
print(f"[영역 4항 분해 %p | 공통 {nc}, 신규 {nn}, 이탈 {ng}개 저널]"); print(R.to_string())
R.to_csv("dom_decomp4.csv", encoding="utf-8-sig")
print("\n신규 저널:", sorted(set(F1[F1.year.between(*W1)].venue_short)-set(F1[F1.year.between(*W0)].venue_short)))

# TRR 내부 변화 (TRR만 따로)
T = F1[F1.venue_short == "TRR"]
t0, t1 = T[T.year.between(*W0)].dom.value_counts(normalize=True)*100, T[T.year.between(*W1)].dom.value_counts(normalize=True)*100
X = pd.DataFrame({"TRR_early": t0, "TRR_late": t1}).fillna(0); X["delta"] = X.TRR_late-X.TRR_early
print(f"\n[TRR 내부 영역 구성 %, 논문 {len(T[T.year.between(*W0)]):,} → {len(T[T.year.between(*W1)]):,}]"); print(X.to_string())

# 팬데믹: 제목 어휘 기반
pat = re.compile(r"covid|pandemic|sars-cov|coronavirus|lockdown", re.I)
F1["cv"] = F1.title.fillna("").str.contains(pat)
print("\n[제목 어휘 팬데믹 비중 %, 연도]"); print((F1.groupby("year").cv.mean()*100).loc[2018:2025].to_string())
c = F1[F1.cv & F1.year.between(2020, 2025)]
print(f"\n팬데믹 어휘 논문 {len(c):,}편 | 토픽 71에 속한 비율 {(c.k==71).mean()*100:.1f}%")
print("[팬데믹 어휘 논문이 속한 영역 %]"); print((c.dom.value_counts(normalize=True)*100).to_string())
g = F1[F1.year.between(2020, 2025)].groupby("venue_short").cv.agg(["size","mean"]); g = g[g["size"] >= 300]
print("\n[저널별 팬데믹 어휘 비중 %, 2020-25]"); print((g.assign(mean=g["mean"]*100)).sort_values("mean", ascending=False).round(2).head(10).to_string())
jy = F1.groupby(["venue_short","year"]).cv.agg(["size","mean"]).reset_index(); jy = jy[(jy["size"] >= 50) & (jy.year >= 2020)]
first = jy[jy["mean"] >= 0.01].groupby("venue_short").year.min().sort_values()
print("\n[저널별 팬데믹 어휘 1% 최초 초과 연도(연 50편 이상 저널)]"); print(first.to_string())

# 영역 체계 견고성: topic_k40 대안 분할로 같은 4항 분해
try:
    S = pd.read_csv("analysis_data/paper_semantic_features.csv", usecols=["pid","topic_k40"]).drop_duplicates("pid")
    F1["pid"] = F1.pid.astype(str); S["pid"] = S.pid.astype(str)
    G = F1.merge(S, on="pid", how="inner").dropna(subset=["topic_k40"])
    G["k40"] = G.topic_k40.astype(int).astype(str)
    R2, *_ = split3(G, "k40"); tot = R2[["within","reweight_common","new_journal_entry","exit"]].abs().sum()
    R1tot = R[["within","reweight_common","new_journal_entry","exit"]].abs().sum()
    print(f"\n[견고성] 병합 논문 {len(G):,}")
    print("절댓값 합 비중(12개 영역):", (R1tot/R1tot.sum()).round(2).to_dict())
    print("절댓값 합 비중(k=40 토픽):", (tot/tot.sum()).round(2).to_dict())
except Exception as e:
    print("견고성 점검 실패:", e)