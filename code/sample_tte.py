import json, numpy as np, pandas as pd
from pathlib import Path
rng = np.random.default_rng(20261223)
ELEC = {88,125,45,120,39,12,54,115,55,85,148}
F = pd.read_csv("analysis_data/final/F1_papers.csv", usecols=["pid","title","year","venue_short","topic150","doi_norm","cited_by_count"])
F = F[(F.venue_short == "T-TE") & F.year.between(2019, 2025)].dropna(subset=["topic150", "doi_norm"]).copy()
F["k"] = F.topic150.astype(int); T = F[F.k.isin(ELEC)].copy()
print(f"T-TE 2019-25 {len(F):,}편 | 전기화 영역 {len(T):,}편 ({len(T)/len(F)*100:.0f}%)")
print("T-TE 2019-25 토픽 상위:", F.k.value_counts().head(8).to_dict())
idx = json.load(open("transport-atlas-data/paper_index.json", encoding="utf-8"))["doi_to_idx"]; keys = {str(k).lower(): v for k, v in idx.items()}
raw = np.fromfile("transport-atlas-data/paper_emb.bin", dtype=np.uint8).reshape(-1, 772)
Q = raw[:, :768].view(np.int8).astype(np.float32); E = Q/np.maximum(np.linalg.norm(Q, axis=1), 1e-9)[:, None]
T["i"] = T.doi_norm.astype(str).str.lower().str.replace(r"^https?://(dx\.)?doi\.org/", "", regex=True).str.strip().map(keys)
T = T.dropna(subset=["i"]).copy(); T["i"] = T.i.astype(int)
c = E[T.i.values].mean(0); c /= np.linalg.norm(c); T["sim"] = E[T.i.values] @ c
T["stratum"] = pd.qcut(T.sim.rank(method="first"), 3, labels=["하(중심에서 먼)", "중", "상(중심 근접)"])
print(f"임베딩 보유 {len(T):,}편 | 근접도 층 경계:", T.groupby("stratum", observed=True).sim.agg(["min", "max"]).round(3).to_dict("index"))
S = pd.concat([g.sample(min(20, len(g)), random_state=int(rng.integers(1e9))) for _, g in T.groupby("stratum", observed=True)])
S = S.sort_values(["stratum", "year"])[["stratum","pid","doi_norm","year","k","sim","title"]]
for col in ["transport_system_target", "electrification_related", "study_type", "note"]:
    for cd in ("coder1", "coder2"): S[f"{cd}_{col}"] = ""
S.to_csv("tte_sample_for_coding.csv", index=False, encoding="utf-8-sig")
print(f"\n저장: tte_sample_for_coding.csv ({len(S)}편)")
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 95)
print(S.groupby("stratum", observed=True).head(4)[["stratum","year","k","title"]].to_string(index=False))
