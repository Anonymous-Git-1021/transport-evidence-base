import numpy as np, pandas as pd
PHI = 4.19; FLOOR = 0.02   # 본문 φ̂(전체 표본), 효과 크기 하한(%p/년)
M = pd.read_csv("m2m4_topics.csv"); L = pd.read_csv("m1_topic_labels.csv")
hw = (M.hi - M.lo) / 2 * np.sqrt(PHI)
M["lo_adj"], M["hi_adj"] = M.slope_pp_per_yr - hw, M.slope_pp_per_yr + hw
M["유형_보정"] = np.where((M.lo_adj > 0) & (M.slope_pp_per_yr > FLOOR), "상승",
                 np.where((M.hi_adj < 0) & (M.slope_pp_per_yr < -FLOOR), "하락", "안정/불확실"))
print("보정 후 유형:", M.유형_보정.value_counts().to_dict())
D = L[["topic", "n", "keywords", "top_venues", "median_year"]].merge(
    M[["topic", "slope_pp_per_yr", "between_frac", "유형_보정"]], on="topic")
D["kw6"] = D.keywords.str.split(", ").str[:6].str.join(", ")
D = D.sort_values("slope_pp_per_yr", ascending=False)
D.to_csv("m2_topics_adj.csv", index=False, encoding="utf-8-sig")
for _, r in D.iterrows():
    bf = "" if pd.isna(r.between_frac) else f"{r.between_frac:.2f}"
    print(f"{r.topic}|{r.n}|{r.median_year}|{r.slope_pp_per_yr:+.3f}|{bf}|{r.유형_보정}|{r.top_venues}|{r.kw6}")