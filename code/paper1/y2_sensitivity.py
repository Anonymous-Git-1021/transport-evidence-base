# -*- coding: utf-8 -*-
# Y2. 사후 민감도 3종(계획 밖): A1 연도 범주 로짓, A2 Louvain 시드 반복·임계값 민감도, A3 RCA 질량 하한 민감도
# 사용: python3 y2_sensitivity.py quick | python3 y2_sensitivity.py
import sys, json, hashlib, warnings, subprocess, itertools
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 120)

QUICK = "quick" in sys.argv[1:]
COMMIT = True
B = 30 if QUICK else 200
NSEED = 20 if QUICK else 100

ROOT = Path.home() / "Research/project"
DATA, S0, S1, S2, S3, S7, S8 = ROOT/"analysis_data/final", ROOT/"paper1/00_S0", ROOT/"paper1/01_S1", ROOT/"paper1/02_S2", ROOT/"paper1/03_S3", ROOT/"paper1/07_S7", ROOT/"paper1/08_S8"
Y = ROOT/"paper1/10_Y_advanced"; SENS = ROOT/"paper1/11_Y_sens"; SENS.mkdir(parents=True, exist_ok=True)
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
tf = lambda s: s.astype(str).str.strip().str.lower().isin(["1", "1.0", "true", "t", "yes"])
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)
def show(df, n=None, idx=False): print((df if n is None else df.head(n)).round(3).to_string(index=idx))

SPEC = dict(version=1, seed=2026,
    status="사후 민감도(계획 밖, Y-0 동결 이후 결과 열람 뒤 설계). Y-0 해시 31e78a1de3d0, S7 2a7a1091d7b4, S8 v2 9f59a75d7c63 불변.",
    parts=["A1 연도 범주 로짓(저널 FE, 저널 군집 SE), 표준화 연도 비율, 2007-2019/2020-2025 선형, 2020 꺾임 구간선형, LPM 대조",
           "A2 Louvain 시드 반복(ARI, 동시배정, 합의 커뮤니티, greedy 대조), 노드·간선 임계값별 매개 중심성",
           "A3 RCA 질량 하한 10/20/30/50, 상위 6 토픽 Jaccard, 극단값 건수, 비유한 비율, 저널 구성 특화 건수"],
    floors=[10, 20, 30, 50], n_seeds=100, B=200, break_year=2020,
    louvain_thresholds=dict(node_min=[30, 50], edge_min=[3, 5, 10]),
    decision_rules=["A1: 2007-2019 선형 OR 구간이 1을 배제하고 2020-2025 선형 OR 구간이 1을 포함하면 '2020년 이후 정체' 서술 허용",
                    "A2: Louvain 쌍별 ARI 평균 < 0.7이면 커뮤니티 구성 해석 금지, 합의 커뮤니티도 부록 한정",
                    "A3: 질량 >= 30, 95% 하한 > 1, 비유한 부트스트랩 비율 < 5%인 칸만 본문 사용"],
    interpretation="사후 민감도이며 탐색적. 논문 독립 가정, 소속 국가는 국적이 아님.")

# ---------- 검증과 사후 명세 동결 ----------
pl = json.loads((Y/"Y_0_PLAN.json").read_text(encoding="utf-8"))
assert pl["sha256"] == spec_hash(pl), "Y-0 계획 해시 불일치"
P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
assert P7["sha256"] == spec_hash(P7) and P8["sha256"] == spec_hash(P8), "S7/S8 동결 해시 불일치"
h2 = spec_hash(SPEC); p2 = SENS/"Y2_POSTHOC_SPEC.json"
print(f"검증 통과 Y-0 {pl['sha256'][:12]} | S7 {P7['sha256'][:12]} | S8v2 {P8['sha256'][:12]} | 사후 명세 {h2[:12]} | QUICK={QUICK} B={B} NSEED={NSEED}")
if not QUICK:
    if p2.exists():
        if json.loads(p2.read_text(encoding="utf-8"))["sha256"] != h2: raise SystemExit("사후 명세가 이미 동결된 값과 다릅니다(변경 금지)")
    else:
        p2.write_text(json.dumps(dict(SPEC, created=now(), sha256=h2, refs={"Y0": pl["sha256"], "S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8")
        print("사후 명세 동결 파일 기록:", p2.name)

rng = np.random.default_rng(SPEC["seed"]); saved = {}
def save(name, df, idx=False): df.to_csv(SENS/f"s_{name}{'_QUICK' if QUICK else ''}.csv", index=idx, encoding="utf-8-sig"); saved[name] = len(df)

# ---------- 데이터(y_advanced_analysis.py와 동일 규칙) ----------
PER = {k: tuple(v) for k, v in P7["periods"].items()}; PK = list(PER); YP = {y: k for k, (a, b) in PER.items() for y in range(a, b+1)}; PI = {k: i for i, k in enumerate(PK)}
UNK = ["UNK", "ZZ_former"]; FOC = ["US", "CN", "GB", "CA", "AU", "DE", "NL", "IT", "HK", "KR", "IN", "SG"]
F1 = pd.read_csv(DATA/"F1_papers.csv", low_memory=False); F1["pid"] = F1.pid.astype(str)
exf = S0/"EXCLUDE_PIDS_FROZEN.csv"; log = pd.read_csv(S0/"FREEZE_LOG.csv"); assert sha_f(exf) == log[log.file == exf.name].iloc[-1].sha256, "EXCLUDE 해시 불일치"
F_all = F1[~F1.pid.isin(set(pd.read_csv(exf, dtype=str, encoding="utf-8-sig").pid))].copy(); F_all = F_all[F_all.year.notna()]; F_all["year"] = F_all.year.astype(int)
F = F_all[F_all.year >= 2007].copy()
pm = S2/"country_mass_long.parquet"; M0 = pd.read_parquet(pm) if pm.exists() else pd.read_csv(S2/"country_mass_long.csv.gz", dtype={"pid": str}); M0["pid"] = M0.pid.astype(str)
sp_ = P7["main"]; Mk = M0[(M0.scheme == sp_["scheme"]) & (M0.variant == "main") & (M0.year >= 2007)].copy(); Mk["per"] = Mk.year.map(YP); Mk = Mk[~Mk.country.isin(UNK)].dropna(subset=["per"]).reset_index(drop=True)
venues = sorted(Mk.venue_short.unique()); J = len(venues); VI = {v: i for i, v in enumerate(venues)}
countries = sorted(Mk.country.unique()); Cn = len(countries); CI = {c: i for i, c in enumerate(countries)}
A = pd.read_parquet(S1/"authorship_level.parquet") if (S1/"authorship_level.parquet").exists() else pd.read_csv(S1/"authorship_level.csv.gz")
A["pid"] = A.pid.astype(str); A["countries"] = A.countries.fillna(""); A["cs_main"] = A.countries
A = A.merge(F[["pid", "year", "venue_short"]], on="pid", how="inner"); A["per"] = A.year.map(YP); A = A.dropna(subset=["per"])
A["n_auth"] = A.groupby("pid")["rank"].transform("size"); A["u_main"] = (A.cs_main == "").astype(int)
PM = A.groupby("pid").agg(year=("year", "first"), venue=("venue_short", "first"), per=("per", "first"), n_auth=("n_auth", "first"), unk_main=("u_main", "sum"))
s_ = A[["pid", "cs_main"]].copy(); s_["c"] = s_["cs_main"].str.split("|"); s_ = s_.explode("c"); PC = s_[(s_.c != "") & ~s_.c.isin(UNK)][["pid", "c"]].drop_duplicates()
PM["nc_main"] = PC.groupby("pid").c.nunique().reindex(PM.index).fillna(0).astype(int)
print(f"논문 {len(PM):,} | 국가 {Cn} | 저널 {J}")

# =============== A1 연도 범주 로짓 ===============
sec("A1. 국제공저 로짓: 연도 범주 효과, 구간 선형, 2020 꺾임 (저널 고정효과, 저널 군집 SE)")
import statsmodels.formula.api as smf
d0 = PM[(PM.nc_main >= 1) & (PM.n_auth >= 2)].copy(); d0["venue"] = d0.venue.astype(str)
d0["y"] = (d0.nc_main >= 2).astype(int); d0["yr"] = d0.year - 2007; d0["logn"] = np.log(d0.n_auth)
BK = SPEC["break_year"] - 2007; d0["yr_pre"] = np.minimum(d0.yr, BK); d0["yr_post"] = np.maximum(d0.yr - BK, 0)
def fit(formula, dd, kind="logit"):
    g = pd.factorize(dd.venue)[0]
    if kind == "logit": return smf.logit(formula, data=dd).fit(disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": g})
    return smf.ols(formula, data=dd).fit(cov_type="cluster", cov_kwds={"groups": g})
rows, ydum, adj = [], [], []
for sname, dd in [("전체", d0), ("소속 완전", d0[d0.unk_main == 0])]:
    try:
        m = fit("y ~ C(year) + logn + C(venue)", dd); pn = list(m.params.index); names = [n for n in pn if n.startswith("C(year)")]; ci = m.conf_int()
        R = np.zeros((len(names), len(pn)))
        for i, n in enumerate(names): R[i, pn.index(n)] = 1
        pw = float(m.wald_test(R, scalar=True).pvalue)
        for n in names:
            yv = int(n.split("T.")[1].rstrip("]")); ydum.append(dict(sample=sname, year=yv, OR_vs_2007=np.exp(m.params[n]), lo=np.exp(ci.loc[n, 0]), hi=np.exp(ci.loc[n, 1]), p=m.pvalues[n]))
        rows.append(dict(sample=sname, model="연도 범주(공동 Wald)", term="C(year) 전체", n=len(dd), est=np.nan, lo=np.nan, hi=np.nan, p=pw, scale="Wald p"))
        for yv in sorted(dd.year.unique()):
            adj.append(dict(sample=sname, year=int(yv), adj_share=float(m.predict(dd.assign(year=yv)).mean()), raw_share=dd[dd.year == yv].y.mean()))
    except Exception as e: print("연도 범주 모형 실패", sname, str(e)[:120])
    specs = [("선형 2007-2019", dd[dd.year <= 2019], "y ~ yr + logn + C(venue)", ["yr"], "logit"),
             ("선형 2020-2025", dd[dd.year >= 2020], "y ~ yr + logn + C(venue)", ["yr"], "logit"),
             (f"구간선형(꺾임 {SPEC['break_year']})", dd, "y ~ yr_pre + yr_post + logn + C(venue)", ["yr_pre", "yr_post"], "logit"),
             ("선형 전체(LPM 대조)", dd, "y ~ yr + logn + C(venue)", ["yr"], "ols")]
    for mname, sub, f_, terms, kind in specs:
        try:
            m = fit(f_, sub, kind); ci = m.conf_int()
            for t in terms:
                if kind == "logit": est, lo, hi, sc = np.exp(m.params[t]), np.exp(ci.loc[t, 0]), np.exp(ci.loc[t, 1]), "OR/년"
                else: est, lo, hi, sc = m.params[t], ci.loc[t, 0], ci.loc[t, 1], "확률/년"
                rows.append(dict(sample=sname, model=mname, term=t, n=len(sub), est=est, lo=lo, hi=hi, p=m.pvalues[t], scale=sc))
        except Exception as e: print("모형 실패", sname, mname, str(e)[:120])
T1 = pd.DataFrame(rows); save("year_logit_models", T1); print(T1.round(4).to_string(index=False))
save("year_logit_year_dummies", pd.DataFrame(ydum)); AD = pd.DataFrame(adj); save("year_adjusted_share", AD)
if len(AD):
    x = AD[AD["sample"] == "전체"].set_index("year")[["raw_share", "adj_share"]].T; print("\n[연도별 국제공저율: 원자료 / 저널·팀 규모 표준화(전체 표본)]\n", x.round(3).to_string())
    x = pd.DataFrame(ydum); x = x[x["sample"] == "전체"].set_index("year")[["OR_vs_2007", "lo", "hi"]]; print("\n[연도 범주 OR (2007 기준, 전체 표본)]\n", x.round(3).T.to_string())
print("\n판정 규칙: 2007-2019 선형 OR 구간이 1을 배제하고 2020-2025 구간이 1을 포함하면 '2020년 이후 정체' 서술 허용.")

# =============== A2 Louvain 시드 반복 ===============
sec("A2. 국가 공저 네트워크: Louvain 시드 반복, 합의 커뮤니티, 임계값 민감도")
import networkx as nx
from sklearn.metrics import adjusted_rand_score as ari
pcm = PC.merge(PM[["per", "nc_main"]], left_on="pid", right_index=True)
nn = pcm.groupby(["per", "c"]).size().rename("n_c").reset_index()
multi = set(PM.index[PM.nc_main >= 2]); rws = []
for pid, s in PC[PC.pid.isin(multi)].sort_values(["pid", "c"]).groupby("pid").c:
    for a_, b_ in itertools.combinations(s.tolist(), 2): rws.append((pid, a_, b_))
PD = pd.DataFrame(rws, columns=["pid", "a", "b"]); PD["per"] = PD.pid.map(PM["per"])
pairc = PD.groupby(["per", "a", "b"]).size().rename("n_ab").reset_index()
def build(pp, node_min=30, edge_min=3):
    nodes = set(nn[(nn.per == pp) & (nn.n_c >= node_min)].c); x = pairc[(pairc.per == pp) & (pairc.n_ab >= edge_min)]; x = x[x.a.isin(nodes) & x.b.isin(nodes)]
    G = nx.Graph(); G.add_weighted_edges_from(zip(x.a, x.b, x.n_ab)); return G
FP = [("US", "CN"), ("US", "CA"), ("CN", "HK"), ("CN", "SG"), ("CN", "AU"), ("US", "GB"), ("GB", "NL"), ("DE", "FR"), ("KR", "JP"), ("IN", "KR")]
summ, coas, cons = [], [], []
for pp in PK:
    G = build(pp); nodes = sorted(G.nodes()); N = len(nodes); ix = {n: i for i, n in enumerate(nodes)}; st = dict(G.degree(weight="weight"))
    labs, mods, ncs, parts = [], [], [], []
    for sd in range(NSEED):
        part = nx.community.louvain_communities(G, weight="weight", seed=sd); lab = {n: i for i, cs in enumerate(part) for n in cs}
        labs.append([lab[n] for n in nodes]); mods.append(nx.community.modularity(G, part, weight="weight")); ncs.append(len(part)); parts.append(part)
    L = np.array(labs); mods = np.array(mods); C = (L[:, :, None] == L[:, None, :]).mean(0)
    aris = [ari(L[i], L[j]) for i, j in itertools.combinations(range(NSEED), 2)]
    D = 1 - C; np.fill_diagonal(D, 0); cl = fcluster(linkage(squareform(D, checks=False), "average"), 0.5, "distance")
    gp = list(nx.community.greedy_modularity_communities(G, weight="weight")); gl = {n: i for i, cs in enumerate(gp) for n in cs}; gv = [gl[n] for n in nodes]
    bi = int(np.argmax(mods))
    summ.append(dict(per=pp, nodes=N, edges=G.number_of_edges(), mod_mean=mods.mean(), mod_sd=mods.std(), mod_min=mods.min(), mod_max=mods.max(), ncomm_modal=Counter(ncs).most_common(1)[0][0],
                     ncomm_dist=str(dict(sorted(Counter(ncs).items()))), ari_mean=np.mean(aris), ari_min=np.min(aris), ari_p10=np.percentile(aris, 10), consensus_k=len(set(cl)),
                     greedy_mod=nx.community.modularity(G, gp, weight="weight"), greedy_k=len(gp), ari_greedy_vs_consensus=ari(gv, cl)))
    for a_, b_ in FP:
        if a_ in ix and b_ in ix: coas.append(dict(per=pp, a=a_, b=b_, coassign=C[ix[a_], ix[b_]]))
    for k in sorted(set(cl)):
        mem = [n for n, c_ in zip(nodes, cl) if c_ == k]; idx = [ix[n] for n in mem]
        within = C[np.ix_(idx, idx)][np.triu_indices(len(idx), 1)].mean() if len(idx) > 1 else np.nan
        cons.append(dict(per=pp, comm=k, size=len(mem), mean_coassign_within=within, top_members=" ".join(sorted(mem, key=lambda n: -st[n])[:10])))
    print(f"[{pp}] 최대 모듈성 시드의 커뮤니티 수 {ncs[bi]}")
S2_ = pd.DataFrame(summ); save("louvain_seed_summary", S2_); print("\n[Louvain 시드 반복 요약]\n", S2_.round(3).to_string(index=False))
CA_ = pd.DataFrame(coas); save("louvain_coassign_pairs", CA_); print("\n[주요 쌍의 동시배정 빈도(1=항상 같은 커뮤니티)]\n", CA_.pivot(index=["a", "b"], columns="per", values="coassign")[PK].round(2).to_string())
CO_ = pd.DataFrame(cons); save("louvain_consensus", CO_); print("\n[합의 커뮤니티(1-동시배정 평균 연결, 거리 0.5)]\n", CO_.round(3).to_string(index=False))
print("\n판정 규칙: ARI 평균 < 0.7이면 커뮤니티 구성 해석 금지, 합의 커뮤니티도 부록 한정.")
rws = []
for nm in SPEC["louvain_thresholds"]["node_min"]:
    for em in SPEC["louvain_thresholds"]["edge_min"]:
        for pp in PK:
            G = build(pp, nm, em)
            if G.number_of_nodes() < 5 or "US" not in G or "CN" not in G: continue
            H = G.copy()
            for u, v, d in H.edges(data=True): d["inv"] = 1/d["weight"]
            bt = nx.betweenness_centrality(H, weight="inv"); st = dict(G.degree(weight="weight")); tot = sum(st.values())
            rws.append(dict(per=pp, node_min=nm, edge_min=em, nodes=G.number_of_nodes(), edges=G.number_of_edges(), US_betw=bt["US"], CN_betw=bt["CN"], hub_by_betw="US" if bt["US"] > bt["CN"] else "CN",
                            US_str_share=st["US"]/tot, CN_str_share=st["CN"]/tot, hub_by_strength="US" if st["US"] > st["CN"] else "CN"))
TH = pd.DataFrame(rws); save("network_threshold_sensitivity", TH); print("\n[노드·간선 임계값별 US/CN 매개 중심성과 강도 몫]\n", TH.round(3).to_string(index=False))
x = TH.groupby("per").agg(n_cfg=("hub_by_betw", "size"), betw_hub_CN=("hub_by_betw", lambda s: (s == "CN").mean()), str_hub_CN=("hub_by_strength", lambda s: (s == "CN").mean()))
print("\n[구성 6개 중 중국이 허브인 비율]\n", x.round(2).to_string())

# =============== A3 RCA 질량 하한 민감도 ===============
sec("A3. 저널 보정 RCA: 질량 하한 10/20/30/50 민감도, 극단값, 비유한 비율")
pidc, upid = pd.factorize(Mk.pid); nP = len(upid)
g7 = pd.read_csv(S3/"L7_topic_grade.csv"); tops = np.array(sorted(g7.topic.astype(int))); tix = {t: i for i, t in enumerate(tops)}; K = len(tops)
gc = [c for c in g7.columns if "grade" in c.lower()]; GR = dict(zip(g7.topic.astype(int), g7[gc[0]])) if gc else {}
tp = F[tf(F.has_topic) & F.topic150.notna()][["pid", "title", "topic150"]].reset_index(drop=True); tp["ti"] = tp.topic150.astype(int).map(tix); tp = tp.dropna(subset=["ti"]); tp["ti"] = tp.ti.astype(int)
KW = {}
try:
    from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS
    sw = list(ENGLISH_STOP_WORDS | {"based", "using", "analysis", "study", "approach", "model", "models", "method", "methods", "case", "new", "effects", "impact", "evidence", "data"})
    cv = CountVectorizer(stop_words=sw, min_df=5, max_features=20000, token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z\-]{2,}\b"); Xw = cv.fit_transform(tp.title.fillna("")); voc = np.array(cv.get_feature_names_out())
    pall = np.asarray(Xw.sum(0)).ravel()+1; pall = pall/pall.sum()
    for t, idx in tp.reset_index(drop=True).groupby("ti").indices.items():
        pt = np.asarray(Xw[idx].sum(0)).ravel()+1; pt = pt/pt.sum(); KW[t] = ", ".join(voc[np.argsort(-(pt*np.log(pt/pall)))[:4]])
except Exception as e: print("키워드 생성 실패:", str(e)[:80])
tmap = dict(zip(tp.pid, tp.ti)); Mt = Mk.assign(ti=Mk.pid.map(tmap)).dropna(subset=["ti"]); Mt["ti"] = Mt.ti.astype(int)
tcode = pd.Index(upid).get_indexer(Mt.pid); sel = (Mt.per == "P2025").values
f25 = (Mt.country.map(CI).values[sel]*J + Mt.venue_short.map(VI).values[sel])*K + Mt.ti.values[sel]; w25 = Mt.w.values[sel]; c25 = tcode[sel]
def arr25(v): return np.bincount(f25, weights=w25*v[c25], minlength=Cn*J*K).reshape(Cn, J, K)
def adj_rca(a, ci_, Msum):
    ac = a[ci_]; tc = ac.sum()
    if tc <= 0: return None
    with np.errstate(divide="ignore", invalid="ignore"):
        obs = ac.sum(0)/tc; Mjt = Msum-ac; Mj = Mjt.sum(1); d = Mj > 0; s = np.divide(Mjt, Mj[:, None], out=np.zeros_like(Mjt), where=d[:, None])
        ww = (ac.sum(1)/tc)*d; exp = (ww[:, None]*s).sum(0)/ww.sum() if ww.sum() > 0 else np.full(K, np.nan); overall = Msum.sum(0)/Msum.sum()
        return obs/exp, obs/overall, ac.sum(0), obs, exp
fci = [CI[c] for c in FOC if c in CI]
a0 = arr25(np.ones(nP)); Ms0 = a0.sum(0); res = {ci_: adj_rca(a0, ci_, Ms0) for ci_ in fci}; boot = []
for _ in range(B):
    ar = arr25(rng.poisson(1.0, nP).astype(float)); Ms = ar.sum(0); out = []
    for ci_ in fci:
        r = adj_rca(ar, ci_, Ms); out.append(r[0] if r is not None else np.full(K, np.nan))
    boot.append(np.array(out))
bt = np.array(boot); nf = (~np.isfinite(bt)).mean(0); btn = np.where(np.isfinite(bt), bt, np.nan)
lo, hi = np.nanpercentile(btn, 2.5, axis=0), np.nanpercentile(btn, 97.5, axis=0); pg1 = (btn > 1).mean(0)
rws = []
for ii, ci_ in enumerate(fci):
    r = res[ci_]
    if r is None: continue
    for t in range(K):
        rws.append(dict(country=countries[ci_], topic=int(tops[t]), grade=GR.get(int(tops[t]), "?"), mass=r[2][t], obs_share=r[3][t], exp_share_journal=r[4][t], adj_rca=r[0][t], lo=lo[ii, t], hi=hi[ii, t],
                        nonfinite=nf[ii, t], p_gt1=pg1[ii, t], raw_rca=r[1][t], kw=KW.get(t, "")))
TR = pd.DataFrame(rws); TR["robust30"] = (TR.mass >= 30) & (TR.lo > 1) & (TR.nonfinite < 0.05) & TR.grade.isin(["A", "B"]); save("rca_floor_table_P2025", TR)
ab = TR.grade.isin(["A", "B"]); base = TR[(TR.mass >= 10) & ab & (TR.lo > 1)]
top6 = lambda df, c: set(df[df.country == c].sort_values("adj_rca", ascending=False).head(6).topic)
rws = []
for fl in SPEC["floors"]:
    cur = TR[(TR.mass >= fl) & ab & (TR.lo > 1)]
    for c in FOC:
        s10, s_f = top6(base, c), top6(cur, c); n10, nf_ = (base.country == c).sum(), (cur.country == c).sum()
        rws.append(dict(floor=fl, country=c, n_sig=nf_, n_sig_floor10=n10, retained=nf_/n10 if n10 else np.nan, top6_jaccard_vs10=len(s10 & s_f)/max(len(s10 | s_f), 1)))
FS = pd.DataFrame(rws); save("rca_floor_summary", FS)
print("[하한별 유의 칸 수(A·B, 95% 하한>1), 하한10 대비 유지 비율, 상위 6 Jaccard]")
print(FS.pivot(index="country", columns="floor", values="n_sig").to_string()); print(FS.pivot(index="country", columns="floor", values="top6_jaccard_vs10").round(2).to_string())
rws = []
for fl in SPEC["floors"]:
    cur = TR[(TR.mass >= fl) & ab & (TR.lo > 1)]; allc = TR[TR.mass >= fl]
    rws.append(dict(floor=fl, sig_cells=len(cur), extreme_cells=int(((cur.adj_rca > 20) | cur.hi.isna() | (cur.nonfinite > 0.05)).sum()), nonfinite_gt5pct=int((cur.nonfinite > 0.05).sum()),
                    journal_composition_specialization=int(((allc.raw_rca > 1.5) & (allc.lo <= 1)).sum())))
EX = pd.DataFrame(rws); save("rca_floor_extremes", EX); print("\n[하한별 극단값·저널 구성 특화 건수(하한 10의 원 결과는 95건이었음, 시드 차이로 소폭 달라질 수 있음)]\n", EX.to_string(index=False))
for c in FOC:
    x = TR[(TR.country == c) & TR.robust30].sort_values("adj_rca", ascending=False).head(6)
    print(f"\n<{c}> 질량>=30, 하한>1, 비유한<5%, A·B (상위 6)")
    for r in x.itertuples(): print(f"  T{r.topic}({r.grade}) adjRCA {r.adj_rca:.2f}[{r.lo:.2f},{r.hi:.2f}] raw {r.raw_rca:.2f} 질량 {r.mass:.0f} P(>1) {r.p_gt1:.2f} | {r.kw}")
print("\n판정 규칙: 질량>=30, 하한>1, 비유한<5%인 칸만 본문 사용. 크기 비교는 하지 않음.")

# ---------- 기록 ----------
meta = dict(at=now(), quick=QUICK, B=B, n_seeds=NSEED, posthoc_sha=h2, y0=pl["sha256"], s7=P7["sha256"], s8v2=P8["sha256"], tables=saved, outputs={f.name: sha_f(f) for f in sorted(SENS.glob("s_*.csv"))})
(SENS/f"Y2_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
if not QUICK:
    with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f:
        f.write(f"- {now()} | Y2 사후 민감도 3종(연도 범주 로짓, Louvain 시드 {NSEED}회, RCA 질량 하한 10/20/30/50), 명세 해시 {h2[:12]}, B={B}. Y-0 계획 밖의 사후 분석, 결과 열람 뒤 설계 | 11_Y_sens | 한계 3건 보완\n")
    if COMMIT:
        t = f"Y-sens-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
        if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
        else:
            print("add", git("add", "--", "paper1/11_Y_sens", "paper1/y2_sensitivity.py", "paper1/10_Y_advanced/CHANGELOG_Y.md").returncode)
            r = git("commit", "-m", "Y2 post-hoc sensitivity (year-category logit, Louvain seeds, RCA floor)"); print("commit", r.returncode, (r.stdout + r.stderr)[:120])
            r = git("tag", "-a", t, "-m", "Y2 post-hoc sensitivity"); print("tag", r.returncode, r.stderr.strip())
print("\n저장:", saved)
