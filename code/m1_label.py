import numpy as np, pandas as pd, re
from pathlib import Path
from sklearn.feature_extraction.text import CountVectorizer
FIN = Path("./analysis_data/final")
F1 = pd.read_csv(FIN / "F1_papers.csv", usecols=["pid","title","venue_short","year","cited_by_count","topic150"])
F1 = F1.dropna(subset=["topic150","title"]); F1 = F1[F1.year.between(2000, 2025)].copy()
F1["k"] = F1.topic150.astype(int)

# 교통 코퍼스 전반에 흔한 단어는 변별력이 낮으므로 제외
STOP = {"transportation","transport","traffic","study","analysis","based","using","approach","model","models","method","methods",
        "system","systems","case","new","novel","data","effect","effects","impact","evaluation","review","research"}
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
stop = list(ENGLISH_STOP_WORDS | STOP)
clean = lambda s: re.sub(r"[^a-z0-9\- ]", " ", s.lower())

docs = F1.groupby("k").title.apply(lambda s: " ".join(clean(t) for t in s))
cv = CountVectorizer(ngram_range=(1, 2), stop_words=stop, min_df=3, token_pattern=r"(?u)\b[a-z][a-z0-9\-]+\b")
X = cv.fit_transform(docs.values).astype(float).toarray()
vocab = np.array(cv.get_feature_names_out())
tf = X / X.sum(1, keepdims=True)
A = X.sum() / len(docs)                       # 클래스당 평균 단어 수
idf = np.log(1 + A / X.sum(0))                # c-TF-IDF
W = tf * idf

rows = []
for i, k in enumerate(docs.index):
    kw = ", ".join(vocab[np.argsort(-W[i])[:12]])
    g = F1[F1.k == k]
    top = g.nlargest(5, "cited_by_count")
    rows.append(dict(topic=k, n=len(g), keywords=kw,
                     top_venues=", ".join(g.venue_short.value_counts().head(3).index),
                     median_year=int(g.year.median()),
                     example_titles=" || ".join(t[:90] for t in top.title)))
L = pd.DataFrame(rows)
try:
    M = pd.read_csv("m2m4_topics.csv"); L = L.merge(M[["topic","share_early","share_late","delta","between_frac","slope_pp_per_yr","lo","hi","유형"]], on="topic", how="left")
except FileNotFoundError:
    print("m2m4_topics.csv 없음: M2·M4를 먼저 실행하세요")
L.to_csv("m1_topic_labels.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 110)
sel = L.reindex(L.slope_pp_per_yr.abs().sort_values(ascending=False).index).head(20) if "slope_pp_per_yr" in L else L.head(20)
for _, r in sel.iterrows():
    print(f"[토픽 {r.topic}] n={r.n} 중앙연도={r.median_year} 저널={r.top_venues}")
    print("  키워드:", r.keywords); print("  대표 제목:", r.example_titles.split(" || ")[0])
print("\n저장: m1_topic_labels.csv (149개 전체)")