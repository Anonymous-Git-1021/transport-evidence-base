import numpy as np, pandas as pd
src = open("domains.py", encoding="utf-8").read(); exec(src[src.index("DOM = {"):src.index("EXCL")])
t2d = {t: d for d, ts in DOM.items() for t in ts}; doms = sorted(DOM)
F = pd.read_csv("analysis_data/final/F1_papers.csv", usecols=["year", "venue_short", "topic150"]).dropna()
F = F[F.year.between(2000, 2025) & ~F.topic150.astype(int).isin([18, 49])].copy()
F["dom"] = F.topic150.astype(int).map(t2d)
sh = lambda A: A.dom.value_counts(normalize=True).reindex(doms).fillna(0)
pd.set_option("display.width", 200); pd.set_option("display.float_format", lambda v: f"{v:.2f}")
W = {"early": (2000, 2006), "late": (2019, 2025)}
rows = []
for lab, (a, b) in W.items():
    A = F[F.year.between(a, b)]
    for v, g in A.groupby("venue_short"):
        if len(g) >= 100:
            s = sh(g); rows.append(dict(period=lab, venue=v, n=len(g), hhi=(s**2).sum(), top_share=s.max()))
H = pd.DataFrame(rows)
print("[저널별 영역 집중도 HHI (12개 영역; 균등이면 0.08)]")
print(H.pivot(index="venue", columns="period", values=["n", "hhi", "top_share"]).round(2).to_string())
wj = lambda x, y: np.minimum(x, y).sum()/np.maximum(x, y).sum()
L = F[F.year.between(*W["late"])]; print("\n[후기 창 가중 Jaccard 유사도]")
for a, b in [("TR-A", "TranspPol"), ("TR-A", "TBS"), ("TR-A", "T-ITS"), ("TRR", "T-ITS"), ("TR-C", "T-ITS"), ("AAP", "TR-F")]:
    ga, gb = L[L.venue_short == a], L[L.venue_short == b]
    if len(ga) > 50 and len(gb) > 50: print(f"{a}–{b}: {wj(sh(ga).values, sh(gb).values):.2f}")
T = F[F.venue_short == "TR-A"]; t0, t1 = sh(T[T.year.between(*W["early"])])*100, sh(T[T.year.between(*W["late"])])*100
X = pd.DataFrame({"TRA_early": t0, "TRA_late": t1}); X["delta_pp"] = X.TRA_late-X.TRA_early
print(f"\n[TR-A 단독 영역 구성 %, 논문 {len(T[T.year.between(*W['early'])]):,} → {len(T[T.year.between(*W['late'])]):,}]"); print(X.sort_values("delta_pp").to_string())
