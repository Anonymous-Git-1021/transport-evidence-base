import json, re, urllib.request, urllib.parse
from pathlib import Path
import numpy as np, pandas as pd
FIN = Path("analysis_data/final"); ELEC = {88,125,45,120,39,12,54,115,55,85,148}
def head(s): print(f"\n{'='*12} {s} {'='*12}")

head("1. 표본 수와 토픽 수")
F = pd.read_csv(FIN/"F1_papers.csv", usecols=["pid","title","year","venue_short","topic150","doi_norm"])
W = F[F.year.between(2000, 2025)]; T = W.dropna(subset=["topic150"]); V = T.dropna(subset=["venue_short"])
def show(name, d): print(f"{name:<28} 행 {len(d):>7,} | 고유 pid {d.pid.nunique():>7,} | 토픽 {d.topic150.nunique():>3}")
for n, d in [("F1 전체", F), ("2000-2025", W), ("+토픽 있음", T), ("+저널명 있음", V),
             ("+pid 중복 제거", V.drop_duplicates("pid")), ("+제목 있음", V.dropna(subset=["title"])),
             ("+DOI 있음", V.dropna(subset=["doi_norm"])), ("+토픽 18,49 제외", V[~V.topic150.isin([18,49])])]: show(n, d)
f2 = FIN/"F2_author_paper.csv"
if f2.exists():
    cols = pd.read_csv(f2, nrows=0).columns
    if {"pid","year","topic150"} <= set(cols):
        A = pd.read_csv(f2, usecols=["pid","year","topic150"]); show("F2 2000-2025 +토픽", A[A.year.between(2000,2025)].dropna(subset=["topic150"]))
c = T.topic150.astype(int).value_counts()
print("논문 5편 이하 토픽:", c[c <= 5].to_dict())

head("2. T-TE 층 크기와 비율")
try:
    D = F[(F.venue_short == "T-TE") & F.year.between(2019, 2025)].dropna(subset=["topic150","doi_norm"]).copy()
    D = D[D.topic150.astype(int).isin(ELEC)]
    idx = json.load(open("transport-atlas-data/paper_index.json", encoding="utf-8"))["doi_to_idx"]
    keys = {str(k).lower(): v for k, v in idx.items()}
    D["i"] = D.doi_norm.astype(str).str.lower().str.replace(r"^https?://(dx\.)?doi\.org/", "", regex=True).str.strip().map(keys)
    D = D.dropna(subset=["i"]); ii = D.i.astype(int).values
    raw = np.fromfile("transport-atlas-data/paper_emb.bin", dtype=np.uint8).reshape(-1, 772)
    Q = raw[ii, :768].view(np.int8).astype(np.float32); E = Q/np.maximum(np.linalg.norm(Q, axis=1), 1e-9)[:, None]
    m = E.mean(0); sim = pd.Series(E @ (m/np.linalg.norm(m)))
    L = ["하(중심에서 먼)", "중", "상(중심 근접)"]
    N = pd.qcut(sim.rank(method="first"), 3, labels=L).value_counts().reindex(L)
    print("모집단 층 크기:", N.to_dict(), "| 합계", int(N.sum()), "(기대 2,697)")
    S = pd.read_csv("tte_sample_for_coding.csv", dtype=str); n = S.stratum.value_counts().reindex(L)
    print("표본 층 크기:", n.to_dict())
    for x in "AB":
        y = pd.read_csv(f"coder{x}_out.csv", dtype=str).set_index("pid").transport_system_target
        lab = S.pid.map(y)
        if lab.isna().any(): print(f"코더 {x}: 미매칭 {int(lab.isna().sum())}편, 계산 생략"); continue
        p = lab.eq("예").groupby(S.stratum).mean().reindex(L); w = N/N.sum()
        est = (w*p).sum(); se = np.sqrt((w**2*(1-n/N)*p*(1-p)/(n-1)).sum())
        print(f"코더 {x}: 예 {est:.1%} | 95% 근사구간 {est-1.96*se:.1%} ~ {est+1.96*se:.1%}")
except Exception as e: print("계산 실패:", repr(e))

head("3. 창간 연도 근거 (Crossref)")
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "journal-year-check/1.0"})
    return json.load(urllib.request.urlopen(req, timeout=30))["message"]
for v in ["T-TE", "T-IV", "eTransp", "GEIT"]:
    g = F[(F.venue_short == v)].dropna(subset=["doi_norm"]).sort_values("year")
    if g.empty: print(v, "DOI 없음"); continue
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", str(g.doi_norm.iloc[0]))
    print(f"\n[{v}] 코퍼스 첫 관측 {int(g.year.min())}")
    try:
        r = get("https://api.crossref.org/works/" + urllib.parse.quote(doi)); issn = r["ISSN"][0]
        print(f"  저널명 {(r.get('container-title') or ['?'])[0]} | ISSN {issn}")
        items = get(f"https://api.crossref.org/journals/{issn}/works?filter=type:journal-article,from-pub-date:1900&sort=published&order=asc&rows=5")["items"]
        for it in items:
            yr = (it.get("published", {}).get("date-parts") or [["?"]])[0][0]
            print(f"  {yr} | vol {it.get('volume','-')} issue {it.get('issue','-')} | https://doi.org/{it['DOI']}")
    except Exception as e: print("  조회 실패:", repr(e))
