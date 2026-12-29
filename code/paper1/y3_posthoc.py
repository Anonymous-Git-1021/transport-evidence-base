# -*- coding: utf-8 -*-
# Y3. 남은 사후 분석(계획 밖): B1 꺾임점 격자, B2 중국·미국 제외 표본, B3 표준화 비율 구간, B4 하락 분해, B5 RCA의 T-TE 제외·기간 반복
# 사용: python3 y3_posthoc.py quick | python3 y3_posthoc.py
import sys, json, hashlib, warnings, subprocess, itertools
from pathlib import Path
import numpy as np, pandas as pd
from scipy.special import expit
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 120)

QUICK = "quick" in sys.argv[1:]
COMMIT = True
B = 30 if QUICK else 200
ND = 50 if QUICK else 300

ROOT = Path.home() / "Research/project"
DATA, S0, S1, S2, S3, S7, S8 = ROOT/"analysis_data/final", ROOT/"paper1/00_S0", ROOT/"paper1/01_S1", ROOT/"paper1/02_S2", ROOT/"paper1/03_S3", ROOT/"paper1/07_S7", ROOT/"paper1/08_S8"
Y = ROOT/"paper1/10_Y_advanced"; SENS = ROOT/"paper1/11_Y_sens"; OUT = ROOT/"paper1/12_Y_sens2"; OUT.mkdir(parents=True, exist_ok=True)
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
tf = lambda s: s.astype(str).str.strip().str.lower().isin(["1", "1.0", "true", "t", "yes"])
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)
def show(df, n=None, idx=False): print((df if n is None else df.head(n)).round(3).to_string(index=idx))

SPEC = dict(version=1, seed=2026,
    status="사후 분석(계획 밖, Y-0·Y2 결과 열람 뒤 설계). Y-0 31e78a1de3d0, Y2 2b7e40cd42db, S7 2a7a1091d7b4, S8 v2 9f59a75d7c63 불변.",
    parts=["B1 꺾임점 2017-2022 격자(전체, 중국 논문 삭제 표본), 로그우도·OR",
           "B2 표본 변형 8종(전체, CN 삭제, CN 소속 제거, US 삭제, US 소속 제거, CN+US 삭제, CN+US 소속 제거, CN 참여만)별 구간 선형·구간선형·연도 범주 표준화",
           "B3 표준화 비율의 구간(계수 공분산 모의 추출 300회, 표준화는 표본 15000행 부분 표집), 2025-2020 차이",
           "B4 하락 분해: 연도만/+팀 규모/+저널/+둘 사양별 2020->2025 변화, 중국 참여 논문 비중과 국제공저율, 저널별 원자료 변화",
           "B5 RCA 반복: 기간 P1519·P2025 x T-TE 포함·제외, 질량 하한 30, B=200"],
    break_years=[2017, 2018, 2019, 2020, 2021, 2022], draw_years=[2007, 2019, 2020, 2022, 2025], nd=300, B=200, rca_floor=30, rca_periods=["P1519", "P2025"],
    decision_rules=["B2: CN 삭제 표본에서 2020-2025 선형 OR 구간이 1 미만 쪽에서 1을 배제하면 '하락은 중국 논문 급증만으로 설명되지 않음', 구간이 1을 포함하면 '중국 의존 가능성'",
                    "B1: 꺾임점 2019, 2020, 2021 모두에서 사후 OR 구간 상한 < 1이면 '2020년 전후 하락' 서술이 꺾임점 선택에 견고",
                    "B3: 2025-2020 표준화 비율 차이의 95% 구간이 0을 배제하면 하락 문장에 구간 병기, 포함하면 '하락 방향, 불확실'",
                    "B5: P2025에서 T-TE 제외 후에도 질량>=30, 하한>1, 비유한<5%, A·B를 만족하는 칸만 본문 사용, P1519와 P2025 모두 만족하면 '지속 특화'"],
    interpretation="사후 민감도이며 탐색적. 논문 독립 가정, 소속 국가는 국적이 아님. 중국 논문 삭제는 정의상 다른 국가와의 공저 논문도 삭제함.")

# ---------- 검증과 사후 명세 동결 ----------
pl = json.loads((Y/"Y_0_PLAN.json").read_text(encoding="utf-8")); assert pl["sha256"] == spec_hash(pl), "Y-0 해시 불일치"
y2 = json.loads((SENS/"Y2_POSTHOC_SPEC.json").read_text(encoding="utf-8")); assert y2["sha256"] == spec_hash(y2), "Y2 해시 불일치"
P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
assert P7["sha256"] == spec_hash(P7) and P8["sha256"] == spec_hash(P8), "S7/S8 해시 불일치"
h3 = spec_hash(SPEC); p3 = OUT/"Y3_POSTHOC_SPEC.json"
print(f"검증 통과 Y-0 {pl['sha256'][:12]} | Y2 {y2['sha256'][:12]} | S7 {P7['sha256'][:12]} | S8v2 {P8['sha256'][:12]} | 사후 명세 {h3[:12]} | QUICK={QUICK} B={B} ND={ND}")
if not QUICK:
    if p3.exists():
        if json.loads(p3.read_text(encoding="utf-8"))["sha256"] != h3: raise SystemExit("사후 명세가 동결된 값과 다릅니다(변경 금지)")
    else:
        p3.write_text(json.dumps(dict(SPEC, created=now(), sha256=h3, refs={"Y0": pl["sha256"], "Y2": y2["sha256"], "S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8"); print("사후 명세 동결 파일 기록:", p3.name)

rng = np.random.default_rng(SPEC["seed"]); saved = {}
def save(name, df, idx=False): df.to_csv(OUT/f"s3_{name}{'_QUICK' if QUICK else ''}.csv", index=idx, encoding="utf-8-sig"); saved[name] = len(df)

# ---------- 데이터(y2_sensitivity.py와 동일 규칙) ----------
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

import statsmodels.formula.api as smf
from patsy import build_design_matrices
d0 = PM[(PM.nc_main >= 1) & (PM.n_auth >= 2)].copy(); d0["venue"] = d0.venue.astype(str)
d0["y"] = (d0.nc_main >= 2).astype(int); d0["yr"] = d0.year - 2007; d0["logn"] = np.log(d0.n_auth)
d0["yr_pre"] = np.minimum(d0.yr, 13); d0["yr_post"] = np.maximum(d0.yr - 13, 0)   # 꺾임 2020 (B1 외 기본)
cnset = set(PC[PC.c == "CN"].pid)

def fit(formula, dd):
    g = pd.factorize(dd.venue)[0]
    try: return smf.logit(formula, data=dd).fit(disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": g}), dd
    except Exception as e:
        keep = dd.venue.map(dd.venue.value_counts()) >= 50; d2 = dd[keep]; g2 = pd.factorize(d2.venue)[0]
        print("  [재적합: 소규모 저널(<50편) 제외]", str(e)[:60])
        return smf.logit(formula, data=d2).fit(disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": g2}), d2
def adj_year(m, dd, years_point, years_draw, nd):
    di = m.model.data.design_info; b = m.params.values; pt, dr = {}, {}
    mat = lambda data: np.asarray(build_design_matrices([di], data)[0], dtype=float)
    for yv in years_point:
        if yv in set(dd.year): pt[yv] = float(expit(mat(dd.assign(year=yv)) @ b).mean())
    if nd:
        Bd = rng.multivariate_normal(b, np.asarray(m.cov_params()), size=nd, check_valid="ignore"); sub = dd.sample(min(15000, len(dd)), random_state=1)
        for yv in years_draw:
            if yv in set(dd.year): dr[yv] = expit(mat(sub.assign(year=yv)) @ Bd.T).mean(0)
    return pt, dr
def sample_variants():
    out = {"전체": d0}
    for nm, ex in [("CN", ["CN"]), ("US", ["US"]), ("CN+US", ["CN", "US"])]:
        bad = set(PC[PC.c.isin(ex)].pid); out[f"{nm} 논문 삭제"] = d0[~d0.index.isin(bad)]
        nc2 = PC[~PC.c.isin(ex)].groupby("pid").c.nunique(); dd = d0.loc[d0.index.intersection(nc2.index)].copy(); dd["y"] = (nc2.reindex(dd.index) >= 2).astype(int); out[f"{nm} 소속 제거"] = dd
    out["CN 참여 논문만"] = d0[d0.index.isin(cnset)]
    return out
SAMPLES = sample_variants()
for k, v in SAMPLES.items(): print(f"  표본 {k}: n={len(v):,}, 국제공저율 {v.y.mean():.3f}")
DY = SPEC["draw_years"]; ALLY = list(range(2007, 2026))

# =============== B1 꺾임점 격자 ===============
sec("B1. 꺾임점 2017~2022 격자 (구간선형, 저널 FE, 저널 군집 SE)")
rows = []
for sn in ["전체", "CN 논문 삭제"]:
    dd = SAMPLES[sn].copy()
    try: mc, _ = fit("y ~ C(year) + logn + C(venue)", dd); llf_cat = mc.llf
    except Exception as e: llf_cat = np.nan; print("연도 범주 실패", str(e)[:80])
    for by in SPEC["break_years"]:
        k = by - 2007; dd["yr_pre"] = np.minimum(dd.yr, k); dd["yr_post"] = np.maximum(dd.yr - k, 0)
        try:
            m, _ = fit("y ~ yr_pre + yr_post + logn + C(venue)", dd); ci = m.conf_int()
            rows.append(dict(sample=sn, break_year=by, OR_pre=np.exp(m.params["yr_pre"]), pre_lo=np.exp(ci.loc["yr_pre", 0]), pre_hi=np.exp(ci.loc["yr_pre", 1]),
                             OR_post=np.exp(m.params["yr_post"]), post_lo=np.exp(ci.loc["yr_post", 0]), post_hi=np.exp(ci.loc["yr_post", 1]), p_post=m.pvalues["yr_post"], llf=m.llf, aic=m.aic, llf_yearcat=llf_cat))
        except Exception as e: print("격자 실패", sn, by, str(e)[:80])
G1 = pd.DataFrame(rows); G1["dllf_vs_best"] = G1.groupby("sample").llf.transform(lambda s: s - s.max()); save("break_grid", G1); show(G1)
print("\n판정: 꺾임점 2019·2020·2021 모두 사후 OR 구간 상한 < 1이면 하락 서술이 꺾임점 선택에 견고. dllf=0이 최적 꺾임점.")

# =============== B2 표본 변형 + B3 표준화 구간 ===============
sec("B2·B3. 표본 변형별 구간 선형, 표준화 비율과 2025-2020 차이의 구간")
rm, ra, rd = [], [], []
for sn, dd in SAMPLES.items():
    print(f"\n-- 표본: {sn} (n={len(dd):,})")
    for mname, sub, f_, terms in [("선형 2007-2019", dd[dd.year <= 2019], "y ~ yr + logn + C(venue)", ["yr"]), ("선형 2020-2025", dd[dd.year >= 2020], "y ~ yr + logn + C(venue)", ["yr"]),
                                  ("구간선형(2020)", dd, "y ~ yr_pre + yr_post + logn + C(venue)", ["yr_pre", "yr_post"])]:
        try:
            m, _ = fit(f_, sub); ci = m.conf_int()
            for t in terms: rm.append(dict(sample=sn, model=mname, term=t, n=len(sub), OR=np.exp(m.params[t]), lo=np.exp(ci.loc[t, 0]), hi=np.exp(ci.loc[t, 1]), p=m.pvalues[t]))
        except Exception as e: print("  모형 실패", mname, str(e)[:80])
    try:
        m, du = fit("y ~ C(year) + logn + C(venue)", dd); pt, dr = adj_year(m, du, ALLY, DY, ND)
        for yv, v in pt.items(): ra.append(dict(sample=sn, year=yv, adj_share=v, raw_share=du[du.year == yv].y.mean(), lo=np.percentile(dr[yv], 2.5) if yv in dr else np.nan, hi=np.percentile(dr[yv], 97.5) if yv in dr else np.nan))
        for a_, b_ in [(2025, 2020), (2025, 2019), (2020, 2007), (2022, 2020)]:
            if a_ in dr and b_ in dr:
                dif = dr[a_] - dr[b_]; rd.append(dict(sample=sn, contrast=f"{a_}-{b_}", point=pt[a_]-pt[b_], lo=np.percentile(dif, 2.5), hi=np.percentile(dif, 97.5), excludes0=bool(np.percentile(dif, 2.5) > 0 or np.percentile(dif, 97.5) < 0)))
    except Exception as e: print("  연도 범주 실패", str(e)[:100])
M2 = pd.DataFrame(rm); save("sample_models", M2); A2 = pd.DataFrame(ra); save("sample_adjusted_share", A2); D2 = pd.DataFrame(rd); save("sample_adjusted_diffs", D2)
print("\n[표본별 구간 선형 OR/년]"); show(M2)
print("\n[표준화 비율 대비: 점추정과 95% 구간(모의 추출)]"); show(D2)
x = A2[A2.year.isin([2007, 2013, 2019, 2020, 2022, 2025])].pivot(index="sample", columns="year", values="adj_share"); print("\n[표준화 비율(선택 연도)]\n", x.round(3).to_string())
print("\n판정: CN 논문 삭제 표본의 2020-2025 선형 OR 구간이 1 미만에서 1을 배제하면 하락은 중국 논문 급증만으로 설명되지 않음. 차이 구간이 0을 배제하면 구간 병기.")

# =============== B4 하락 분해 ===============
sec("B4. 2020 이후 하락의 분해: 팀 규모·저널·중국 참여 논문 비중")
rows = []
for nm, f_ in [("연도만", "y ~ C(year)"), ("+팀 규모", "y ~ C(year) + logn"), ("+저널", "y ~ C(year) + C(venue)"), ("+저널+팀 규모", "y ~ C(year) + logn + C(venue)")]:
    try:
        m, du = fit(f_, d0); pt, dr = adj_year(m, du, [2019, 2020, 2025], [2020, 2025], ND if nm == "+저널+팀 규모" else 0)
        r = dict(spec=nm, adj2019=pt[2019], adj2020=pt[2020], adj2025=pt[2025], diff_2025_2020=pt[2025]-pt[2020])
        if dr: dif = dr[2025]-dr[2020]; r.update(lo=np.percentile(dif, 2.5), hi=np.percentile(dif, 97.5))
        rows.append(r)
    except Exception as e: print("사양 실패", nm, str(e)[:80])
D4 = pd.DataFrame(rows); save("decline_decomp_specs", D4); print("[사양별 표준화 비율과 2025-2020 변화]\n", D4.round(4).to_string(index=False))
yy = d0.groupby("year").agg(n=("y", "size"), raw=("y", "mean"), mean_logn=("logn", "mean"), mean_n_auth=("n_auth", "mean"), share_n5plus=("n_auth", lambda s: (s >= 5).mean()))
d0c = d0.assign(cn=d0.index.isin(cnset)); cn_y = d0c.groupby("year").apply(lambda g: pd.Series(dict(share_cn_papers=g.cn.mean(), intl_rate_cn_papers=g[g.cn].y.mean(), intl_rate_noncn_papers=g[~g.cn].y.mean(), n_noncn=int((~g.cn).sum()))))
Y4 = yy.join(cn_y); save("yearly_composition", Y4, True); print("\n[연도별 구성: 팀 규모, 중국 참여 논문 비중, 중국 참여/비참여 논문의 국제공저율]\n", Y4.round(3).T.to_string())
v20 = d0[d0.year == 2020].groupby("venue").y.agg(n20="size", r20="mean"); v25 = d0[d0.year == 2025].groupby("venue").y.agg(n25="size", r25="mean"); VV = v20.join(v25, how="inner"); VV = VV[(VV.n20 >= 200) & (VV.n25 >= 200)].copy(); VV["diff"] = VV.r25 - VV.r20
save("venue_change_2020_2025", VV.sort_values("diff"), True); print(f"\n[저널별 원자료 국제공저율 2020->2025 (양년 200편 이상 {len(VV)}개), 하락 저널 {(VV['diff'] < 0).sum()}개]\n", VV.sort_values("diff").round(3).to_string())
vs = d0[d0.year.isin([2020, 2025])].groupby(["year", "venue"]).size().unstack(0).fillna(0); vs = vs/vs.sum(); vs["change"] = vs[2025]-vs[2020]
print("\n[저널 구성 변화 상위(논문 비중 변화, %p)]\n", (vs.sort_values("change")[["change"]].iloc[list(range(4)) + list(range(-4, 0))]*100).round(2).T.to_string())

# =============== B5 RCA: T-TE 제외, 기간 반복 ===============
sec("B5. 저널 보정 RCA: T-TE 포함/제외 x 기간(P1519, P2025), 질량 >= 30")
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
        pt_ = np.asarray(Xw[idx].sum(0)).ravel()+1; pt_ = pt_/pt_.sum(); KW[t] = ", ".join(voc[np.argsort(-(pt_*np.log(pt_/pall)))[:4]])
except Exception as e: print("키워드 생성 실패:", str(e)[:80])
tmap = dict(zip(tp.pid, tp.ti)); Mt0 = Mk.assign(ti=Mk.pid.map(tmap)).dropna(subset=["ti"]); Mt0["ti"] = Mt0.ti.astype(int)
fci = [CI[c] for c in FOC if c in CI]; FL = SPEC["rca_floor"]
def adj_rca(a, ci_, Msum):
    ac = a[ci_]; tc = ac.sum()
    if tc <= 0: return None
    with np.errstate(divide="ignore", invalid="ignore"):
        obs = ac.sum(0)/tc; Mjt = Msum-ac; Mj = Mjt.sum(1); d = Mj > 0; s = np.divide(Mjt, Mj[:, None], out=np.zeros_like(Mjt), where=d[:, None])
        ww = (ac.sum(1)/tc)*d; exp = (ww[:, None]*s).sum(0)/ww.sum() if ww.sum() > 0 else np.full(K, np.nan); overall = Msum.sum(0)/Msum.sum()
        return obs/exp, obs/overall, ac.sum(0), obs, exp
def rca_run(per, excl):
    Mt = Mt0[(Mt0.per == per) & ((Mt0.venue_short != "T-TE") if excl else True)]
    code = pd.Index(upid).get_indexer(Mt.pid); f = (Mt.country.map(CI).values*J + Mt.venue_short.map(VI).values)*K + Mt.ti.values; w = Mt.w.values
    arr = lambda v: np.bincount(f, weights=w*v[code], minlength=Cn*J*K).reshape(Cn, J, K)
    a0 = arr(np.ones(nP)); Ms0 = a0.sum(0); res = {ci_: adj_rca(a0, ci_, Ms0) for ci_ in fci}; boot = []
    for _ in range(B):
        ar = arr(rng.poisson(1.0, nP).astype(float)); Ms = ar.sum(0); out = []
        for ci_ in fci: r = adj_rca(ar, ci_, Ms); out.append(r[0] if r is not None else np.full(K, np.nan))
        boot.append(np.array(out))
    bt = np.array(boot); nf = (~np.isfinite(bt)).mean(0); btn = np.where(np.isfinite(bt), bt, np.nan); lo, hi = np.nanpercentile(btn, 2.5, axis=0), np.nanpercentile(btn, 97.5, axis=0); pg1 = (btn > 1).mean(0); rows = []
    for ii, ci_ in enumerate(fci):
        r = res[ci_]
        if r is None: continue
        for t in range(K): rows.append(dict(per=per, excl_TTE=excl, country=countries[ci_], topic=int(tops[t]), grade=GR.get(int(tops[t]), "?"), mass=r[2][t], adj_rca=r[0][t], lo=lo[ii, t], hi=hi[ii, t], nonfinite=nf[ii, t], p_gt1=pg1[ii, t], raw_rca=r[1][t], kw=KW.get(t, "")))
    return pd.DataFrame(rows)
RC = pd.concat([rca_run(p, e) for p in SPEC["rca_periods"] for e in (False, True)], ignore_index=True)
RC["robust"] = (RC.mass >= FL) & (RC.lo > 1) & (RC.nonfinite < 0.05) & RC.grade.isin(["A", "B"]); save("rca_tte_period_table", RC)
cells = lambda per, e: set(map(tuple, RC[(RC.per == per) & (RC.excl_TTE == e) & RC.robust][["country", "topic"]].values))
rows = []
for per in SPEC["rca_periods"]:
    full, ex = cells(per, False), cells(per, True)
    for c in FOC: rows.append(dict(per=per, country=c, robust_full=sum(k[0] == c for k in full), robust_exTTE=sum(k[0] == c for k in ex), lost_when_TTE_excluded=sum(k[0] == c for k in full - ex), gained=sum(k[0] == c for k in ex - full)))
SM = pd.DataFrame(rows); save("rca_tte_summary", SM); print("[질량>=30 robust 칸 수: T-TE 포함 / 제외 / 제외 시 사라짐 / 새로 생김]"); print(SM.pivot(index="country", columns="per", values=["robust_full", "robust_exTTE", "lost_when_TTE_excluded", "gained"]).to_string())
full, ex = cells("P2025", False), cells("P2025", True); lost = RC[(RC.per == "P2025") & (~RC.excl_TTE)].set_index(["country", "topic"]).loc[sorted(full - ex)].reset_index() if full - ex else pd.DataFrame()
print("\n[P2025: T-TE 제외 시 사라지는 칸]"); print(lost[["country", "topic", "grade", "mass", "adj_rca", "lo", "kw"]].round(2).to_string(index=False) if len(lost) else "없음")
print("\n[주의 토픽 T88·T45·T125·T20: 국가별 P2025 보정 RCA, T-TE 포함 -> 제외 (질량, 하한)]")
for t in (88, 45, 125, 20):
    for c in FOC:
        a_ = RC[(RC.per == "P2025") & (~RC.excl_TTE) & (RC.country == c) & (RC.topic == t)]; b_ = RC[(RC.per == "P2025") & RC.excl_TTE & (RC.country == c) & (RC.topic == t)]
        if len(a_) and len(b_) and (a_.robust.iloc[0] or b_.robust.iloc[0] or (a_.mass.iloc[0] >= FL and a_.adj_rca.iloc[0] > 1.5)):
            print(f"  T{t} {c}: 포함 {a_.adj_rca.iloc[0]:.2f}[{a_.lo.iloc[0]:.2f}] 질량 {a_.mass.iloc[0]:.0f} robust={a_.robust.iloc[0]} | 제외 {b_.adj_rca.iloc[0]:.2f}[{b_.lo.iloc[0]:.2f}] 질량 {b_.mass.iloc[0]:.0f} robust={b_.robust.iloc[0]}")
pers = cells("P1519", True) & cells("P2025", True); PS = RC[(RC.per == "P2025") & RC.excl_TTE].set_index(["country", "topic"]); rows = []
for c in FOC:
    ks = sorted([k for k in pers if k[0] == c], key=lambda k: -PS.loc[k, "adj_rca"])
    print(f"\n<{c}> P1519와 P2025 모두 robust(T-TE 제외) {len(ks)}칸"); [print(f"  T{k[1]}({PS.loc[k, 'grade']}) P2025 adjRCA {PS.loc[k, 'adj_rca']:.2f}[{PS.loc[k, 'lo']:.2f}] 질량 {PS.loc[k, 'mass']:.0f} | {PS.loc[k, 'kw']}") for k in ks[:6]]
    rows += [dict(country=c, topic=k[1], p2025_adj_rca=PS.loc[k, "adj_rca"], p2025_lo=PS.loc[k, "lo"], mass=PS.loc[k, "mass"], kw=PS.loc[k, "kw"]) for k in ks]
save("rca_persistent_cells", pd.DataFrame(rows))
print("\n판정: P2025에서 T-TE 제외 후에도 robust인 칸만 본문 사용, P1519·P2025 모두 robust이면 '지속 특화'. 크기 비교는 하지 않음.")

# ---------- 기록 ----------
meta = dict(at=now(), quick=QUICK, B=B, nd=ND, posthoc_sha=h3, y0=pl["sha256"], y2=y2["sha256"], s7=P7["sha256"], s8v2=P8["sha256"], tables=saved, outputs={f.name: sha_f(f) for f in sorted(OUT.glob("s3_*.csv"))})
(OUT/f"Y3_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
if not QUICK:
    with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f:
        f.write(f"- {now()} | Y3 사후 분석 5종(꺾임점 격자, 중국·미국 제외 표본, 표준화 비율 구간, 하락 분해, RCA T-TE 제외·기간 반복), 명세 해시 {h3[:12]}, B={B}, ND={ND}. Y-0·Y2 결과 열람 뒤 설계한 계획 밖 분석 | 12_Y_sens2 | 한계 보완\n")
    if COMMIT:
        t = f"Y-sens2-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
        if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
        else:
            print("add", git("add", "--", "paper1/12_Y_sens2", "paper1/y3_posthoc.py", "paper1/10_Y_advanced/CHANGELOG_Y.md").returncode)
            r = git("commit", "-m", "Y3 post-hoc (break grid, CN/US exclusion, adjusted CI, decline decomposition, RCA ex-T-TE)"); print("commit", r.returncode, (r.stdout + r.stderr)[:120])
            r = git("tag", "-a", t, "-m", "Y3 post-hoc"); print("tag", r.returncode, r.stderr.strip())
print("\n저장:", saved)
