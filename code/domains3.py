import pandas as pd, numpy as np
src = open("domains2.py", encoding="utf-8").read()
exec(src[:src.index("# TRR 내부 변화")])      # 영역 정의, split3, R(12개 영역 분해)까지 실행
fx = pd.read_csv("analysis_data/final/F1_papers.csv", usecols=["pid","doi_norm"])
S = pd.read_csv("analysis_data/paper_semantic_features.csv", usecols=["doi","topic_k40"])
norm = lambda s: s.astype(str).str.lower().str.replace(r"^https?://(dx\.)?doi\.org/", "", regex=True).str.strip()
fx["d"], S["d"] = norm(fx.doi_norm), norm(S.doi)
S = S.dropna(subset=["topic_k40"]).drop_duplicates("d")
G = F1.merge(fx[["pid","d"]].drop_duplicates("pid"), on="pid", how="left").merge(S[["d","topic_k40"]], on="d", how="inner")
G["k40"] = G.topic_k40.astype(int).astype(str)
print(f"병합 논문 {len(G):,} / {len(F1):,}")
R2, *_ = split3(G, "k40"); cols = ["within","reweight_common","new_journal_entry","exit"]
a, b = R[cols].abs().sum(), R2[cols].abs().sum()
print("절댓값 합 비중(12개 영역):", (a/a.sum()).round(2).to_dict())
print("절댓값 합 비중(k=40 토픽):", (b/b.sum()).round(2).to_dict())
