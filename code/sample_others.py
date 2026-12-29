import json, numpy as np, pandas as pd
ELEC = {88,125,45,120,39,12,54,115,55,85,148}; rng = np.random.default_rng(20261224)
F = pd.read_csv("analysis_data/final/F1_papers.csv", usecols=["pid","title","year","venue_short","topic150","doi_norm"])
F = F[F.venue_short.isin(["eTransp","GEIT","T-IV","RailEng"]) & F.year.between(2019, 2025)].dropna(subset=["topic150"]).copy()
F["k"] = F.topic150.astype(int); F["elec"] = F.k.isin(ELEC)
print(F.groupby("venue_short").elec.agg(["size","mean"]).round(2).rename(columns={"size":"n_2019_25","mean":"전기화영역비율"}).to_string())
S = pd.concat([g[g.elec].sample(min(10, int(g.elec.sum())), random_state=int(rng.integers(1e9))) for _, g in F.groupby("venue_short")])
S = S.sort_values(["venue_short","year"])[["venue_short","pid","doi_norm","year","k","title"]]
for c in ["transport_system_target","electrification_related","study_type","note"]:
    for cd in ("coder1","coder2"): S[f"{cd}_{c}"] = ""
S.to_csv("others_sample_for_coding.csv", index=False, encoding="utf-8-sig"); print(f"\n저장: others_sample_for_coding.csv ({len(S)}편)")
