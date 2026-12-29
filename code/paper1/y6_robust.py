# -*- coding: utf-8 -*-
# Y6. 사후 민감도(계획 밖): Y5의 커버리지 편향 점검(위험군 이름 처리, 커버리지 기준)과 D4 연간 편수 통제
# 사용: python3 y6_robust.py quick | python3 y6_robust.py
import sys, json, hashlib, warnings, subprocess
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)

QUICK = "quick" in sys.argv[1:]
COMMIT = True

ROOT = Path.home() / "Research/project"
DATA, S0, S1, S2, S7, S8 = ROOT/"analysis_data/final", ROOT/"paper1/00_S0", ROOT/"paper1/01_S1", ROOT/"paper1/02_S2", ROOT/"paper1/07_S7", ROOT/"paper1/08_S8"
PAL = ROOT/"analysis_data/paper_author_long.csv"
Y = ROOT/"paper1/10_Y_advanced"; SENS = ROOT/"paper1/11_Y_sens"; SENS2 = ROOT/"paper1/12_Y_sens2"; SENS3 = ROOT/"paper1/13_Y_sens3"; SENS4 = ROOT/"paper1/14_Y_sens4"; OUT = ROOT/"paper1/15_Y_sens5"; OUT.mkdir(parents=True, exist_ok=True)
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
tf = lambda s: s.astype(str).str.strip().str.lower().isin(["1", "1.0", "true", "t", "yes"])
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)

SPEC = dict(version=1, seed=2026, B=200,
    status="사후 분석(계획 밖, Y5 결과 열람 뒤 설계). Y-0·Y2·Y3·Y4·Y5, S7, S8 v2 불변.",
    novelty_def="Y5와 동일: 첫 등장 연도 >= 논문 연도 - new_lag 이면 신규, <= 논문 연도 - est_gap 이면 기존. 이름 매칭 실패는 항상 제외, 위험군 이름은 변형별로 처리.",
    new_lag=2, est_gap=3, intl_window=5, team_bins=[2, 3, 4, 6], main_pair=[2020, 2025],
    year_pairs=[[2015, 2020], [2020, 2025], [2022, 2025]], show_years=[2015, 2020, 2022, 2025],
    variants={"base": {"exclude": ["ambiguous", "heavy"], "min_cover": 0.5},
              "keep_heavy": {"exclude": ["ambiguous"], "min_cover": 0.5},
              "keep_ambiguous": {"exclude": ["heavy"], "min_cover": 0.5},
              "keep_all": {"exclude": [], "min_cover": 0.5},
              "base_cover80": {"exclude": ["ambiguous", "heavy"], "min_cover": 0.8},
              "keep_all_cover80": {"exclude": [], "min_cover": 0.8}},
    d4_variants=["base", "keep_all"], d4_years=[2015, 2018, 2020, 2022, 2025], d4_cap=3, d4_ref_year=2020,
    parts=["V 변형별 D1(전원 신규 팀 비중, 커버리지), D2(성장 배율), D3(층 내/구성 분해, Poisson 부트스트랩)",
           "D4c 저자-연도 논문 수(1,2,cap 이상) 층별 국내 단독 비율, 기준 연도 편수 분포로 직접 표준화, 저자 단위 Poisson 부트스트랩"],
    decision_rules=["V1: 모든 변형에서 D3 main_pair 층 내 항 구간 상한 < 0 이고 구성 항 구간 상한 >= 0 이면 'Y5 D3 결론은 위험군 처리와 커버리지 기준에 견고'",
                    "V2: 모든 변형에서 중국 단독 '기존 저자 포함' 팀 배율이 중국+기타, 중국+미국의 같은 팀 배율보다 크면 'D2 결론 견고'",
                    "V3: 모든 변형에서 중국 논문 전원 신규 팀 비중이 show_years 마지막 해에 첫 해보다 낮으면 '신규 팀 비중 감소는 견고'",
                    "V4: d4_variants 모두에서 국제공저 경험자의 국내 단독 비율이 모든 편수 층에서 기준 연도 대비 마지막 해에 높고 표준화 변화의 구간 하한이 0 초과이면 '편수 구성만으로 설명되지 않음'"],
    interpretation="서술적 민감도 분석이며 인과 아님. 위험군 이름을 포함하면 동명이인 병합으로 기존 저자가 과대 분류될 수 있어 keep_all은 신규 비중에 대해 경계(하한 쪽) 값으로 읽는다. D4c의 편수는 분석 표본(이름 사용 가능, 저자>=2, 국가 확인 논문) 안의 편수이며 개인의 전체 연구 산출이 아님.")
B = 30 if QUICK else SPEC["B"]

pl = json.loads((Y/"Y_0_PLAN.json").read_text(encoding="utf-8")); assert pl["sha256"] == spec_hash(pl), "Y-0 해시 불일치"
prev = {}
for k, p in {"Y2": SENS/"Y2_POSTHOC_SPEC.json", "Y3": SENS2/"Y3_POSTHOC_SPEC.json", "Y4": SENS3/"Y4_POSTHOC_SPEC.json", "Y5": SENS4/"Y5_POSTHOC_SPEC.json"}.items():
    prev[k] = json.loads(p.read_text(encoding="utf-8")); assert prev[k]["sha256"] == spec_hash(prev[k]), f"{k} 해시 불일치"
P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
assert P7["sha256"] == spec_hash(P7) and P8["sha256"] == spec_hash(P8), "S7/S8 해시 불일치"
h6 = spec_hash(SPEC); p6 = OUT/"Y6_POSTHOC_SPEC.json"
print("검증 통과 Y-0 %s | Y2 %s | Y3 %s | Y4 %s | Y5 %s | 사후 명세 %s | QUICK=%s B=%d" % (pl["sha256"][:12], prev["Y2"]["sha256"][:12], prev["Y3"]["sha256"][:12], prev["Y4"]["sha256"][:12], prev["Y5"]["sha256"][:12], h6[:12], QUICK, B))
if not QUICK:
    if p6.exists():
        if json.loads(p6.read_text(encoding="utf-8"))["sha256"] != h6: raise SystemExit("사후 명세가 동결된 값과 다릅니다(변경 금지)")
    else:
        p6.write_text(json.dumps(dict(SPEC, created=now(), sha256=h6, refs={"Y0": pl["sha256"], **{k: v["sha256"] for k, v in prev.items()}, "S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8"); print("사후 명세 동결 파일 기록:", p6.name)

saved = {}
def save(name, df, idx=False): df.to_csv(OUT/f"s6_{name}{'_QUICK' if QUICK else ''}.csv", index=idx, encoding="utf-8-sig"); saved[name] = len(df)

# ---------- 데이터(y5_newauthor.py와 동일 규칙) ----------
PER = {k: tuple(v) for k, v in P7["periods"].items()}; YP = {y: k for k, (a, b) in PER.items() for y in range(a, b+1)}
UNK = ["UNK", "ZZ_former"]
F1 = pd.read_csv(DATA/"F1_papers.csv", low_memory=False); F1["pid"] = F1.pid.astype(str)
exf = S0/"EXCLUDE_PIDS_FROZEN.csv"; log = pd.read_csv(S0/"FREEZE_LOG.csv"); assert sha_f(exf) == log[log.file == exf.name].iloc[-1].sha256, "EXCLUDE 해시 불일치"
F_all = F1[~F1.pid.isin(set(pd.read_csv(exf, dtype=str, encoding="utf-8-sig").pid))].copy(); F_all = F_all[F_all.year.notna()]; F_all["year"] = F_all.year.astype(int)
F = F_all[F_all.year >= 2007].copy()
A = pd.read_parquet(S1/"authorship_level.parquet") if (S1/"authorship_level.parquet").exists() else pd.read_csv(S1/"authorship_level.csv.gz")
A["pid"] = A.pid.astype(str); A["countries"] = A.countries.fillna(""); A["cs_main"] = A.countries
A = A.merge(F[["pid", "year", "venue_short"]], on="pid", how="inner"); A["per"] = A.year.map(YP); A = A.dropna(subset=["per"])
A["n_auth"] = A.groupby("pid")["rank"].transform("size")
PM = A.groupby("pid").agg(year=("year", "first"), venue=("venue_short", "first"), n_auth=("n_auth", "first"))
s_ = A[["pid", "cs_main"]].copy(); s_["c"] = s_["cs_main"].str.split("|"); s_ = s_.explode("c"); PC = s_[(s_.c != "") & ~s_.c.isin(UNK)][["pid", "c"]].drop_duplicates()
PM["nc"] = PC.groupby("pid").c.nunique().reindex(PM.index).fillna(0).astype(int)
d = PM[(PM.nc >= 1) & (PM.n_auth >= 2)].copy(); d["venue"] = d.venue.astype(str); d["y"] = (d.nc >= 2).astype(int)
cn = set(PC[PC.c == "CN"].pid); us = set(PC[PC.c == "US"].pid)
d["cn"] = d.index.isin(cn); d["us"] = d.index.isin(us)
d["type"] = np.where(~d["cn"], "비중국", np.where(d["nc"] == 1, "CN 단독", np.where(d["us"], "CN+US", "CN+기타")))
print(f"논문 {len(d):,} | 중국 참여 {int(d['cn'].sum()):,}")
pal = pd.read_csv(PAL, usecols=["pid", "author_pos", "name_norm"], dtype={"pid": str}).dropna().drop_duplicates(["pid", "author_pos"])
first = pal.merge(F_all[["pid", "year"]], on="pid").groupby("name_norm")["year"].min()
risk = pd.read_csv(DATA/"F2_risk_names.csv")
Au = A[A.pid.isin(d.index)][["pid", "rank", "cs_main"]].copy(); Au["author_pos"] = Au["rank"] + 1
Au = Au.merge(pal, on=["pid", "author_pos"], how="left"); print(f"이름 매칭 실패 {Au['name_norm'].isna().mean():.2%}")
Au = Au.join(d[["year", "y", "cn", "type"]], on="pid"); Au["first_year"] = Au["name_norm"].map(first)
Au["recent"] = Au["first_year"] >= Au["year"] - SPEC["new_lag"]; Au["est"] = Au["first_year"] <= Au["year"] - SPEC["est_gap"]
Au["cn_auth"] = Au["cs_main"].str.contains(r"(?:^|\|)CN(?:$|\|)", regex=True)
CNT = ["CN 단독", "CN+US", "CN+기타"]; TNS = ["기존 저자 포함", "전원 신규", "전체"]; SY = SPEC["show_years"]
K = len(SPEC["team_bins"]) + 1; S = 3 * K
print("위험군 이름 수: ambiguous", int(tf(risk["ambiguous"]).sum()), "| heavy", int(tf(risk["heavy"]).sum()), "| 합집합", int((tf(risk["ambiguous"]) | tf(risk["heavy"])).sum()))

def decomp(w, yr, yv, strat, y0, y1):
    out = []
    for t in (y0, y1):
        m = (yr == t); n = np.bincount(strat[m], weights=w[m], minlength=S); k = np.bincount(strat[m], weights=(w*yv)[m], minlength=S); out.append((n, k))
    (n0, k0), (n1, k1) = out; ok = (n0 > 0) & (n1 > 0)
    r0, r1 = k0[ok]/n0[ok], k1[ok]/n1[ok]; w0, w1 = n0[ok]/n0[ok].sum(), n1[ok]/n1[ok].sum()
    return (w1*r1).sum()-(w0*r0).sum(), (((w0+w1)/2)*(r1-r0)).sum(), (((r0+r1)/2)*(w1-w0)).sum()

def d4_table(U, name):
    ay = U.groupby(["name_norm", "year"]).agg(any_intl=("y", "max"), any_cn_paper=("cn", "max"), cn_auth=("cn_auth", "max"), n_pap=("pid", "nunique")).reset_index()
    ay["first_year"] = ay["name_norm"].map(first); ii = ay[ay["any_intl"] == 1][["name_norm", "year"]]
    rows, store = [], {}
    for t in SPEC["d4_years"]:
        prior = set(ii[(ii["year"] >= t-SPEC["intl_window"]) & (ii["year"] <= t-1)]["name_norm"])
        act = ay[(ay["year"] == t) & ay["any_cn_paper"].astype(bool) & ay["cn_auth"].astype(bool) & (ay["first_year"] <= t-SPEC["est_gap"])].copy()
        act["prior"] = act["name_norm"].isin(prior); act["pbin"] = np.minimum(act["n_pap"], SPEC["d4_cap"]).astype(int); act["dom"] = (act["any_intl"] == 0).astype(float)
        for (pr, pb), x in act.groupby(["prior", "pbin"]):
            rows.append(dict(variant=name, year=t, prior_intl=bool(pr), pbin=int(pb), n_authors=len(x), share_domestic_only=x["dom"].mean()))
        for pr in (True, False): store[(t, pr)] = act[act["prior"] == pr][["pbin", "dom"]]
    return pd.DataFrame(rows), store

def d4_boot(a0, a1, rng):
    cap = SPEC["d4_cap"]
    def share(a, w):
        n = np.bincount(a["pbin"].values, weights=w, minlength=cap+1); k = np.bincount(a["pbin"].values, weights=w*a["dom"].values, minlength=cap+1); return n, k
    n0, _ = share(a0, np.ones(len(a0))); ref = n0/n0.sum()
    def stat(w0, w1):
        n0, k0 = share(a0, w0); n1, k1 = share(a1, w1); ok = (n0 > 0) & (n1 > 0); wt = ref[ok]/ref[ok].sum()
        return (wt*(k1[ok]/n1[ok])).sum() - (wt*(k0[ok]/n0[ok])).sum()
    base = stat(np.ones(len(a0)), np.ones(len(a1)))
    bs = np.array([stat(rng.poisson(1.0, len(a0)).astype(float), rng.poisson(1.0, len(a1)).astype(float)) for _ in range(B)])
    return base, np.percentile(bs, 2.5), np.percentile(bs, 97.5)

def run(name, cfg):
    m = np.zeros(len(risk), bool)
    for c in cfg["exclude"]: m |= tf(risk[c]).values
    rk = set(risk["name_norm"][m])
    Au["usable"] = Au["name_norm"].notna() & ~Au["name_norm"].isin(rk); U = Au[Au["usable"]]
    dd = d.join(U.groupby("pid").agg(nu=("recent", "size"), nr=("recent", "sum"), n_est=("est", "sum")))
    dd[["nu", "nr", "n_est"]] = dd[["nu", "nr", "n_est"]].fillna(0)
    dd["cover"] = dd["nu"]/dd["n_auth"]; dd["sr"] = np.where(dd["nu"] > 0, dd["nr"]/np.maximum(dd["nu"], 1), np.nan)
    ds = dd[(dd["cover"] >= cfg["min_cover"]) & (dd["nu"] > 0)].copy()
    ds["all_new"] = (ds["nr"] == ds["nu"]); ds["has_est"] = (ds["n_est"] >= 1)
    g = ds.groupby(["year", "type"]).agg(n=("sr", "size"), mean_new_share=("sr", "mean"), share_all_new_team=("all_new", "mean")).reset_index()
    g = g.merge(dd.groupby(["year", "type"]).size().rename("n_all").reset_index(), on=["year", "type"]); g["retained"] = g["n"]/g["n_all"]; g.insert(0, "variant", name)
    dc = ds[ds["cn"]].copy(); dc["team_novelty"] = np.where(dc["has_est"], "기존 저자 포함", "전원 신규")
    pooled = pd.DataFrame({"n_all": dd[dd["cn"]].groupby("year").size(), "n": dc.groupby("year").size(), "all_new": dc.groupby("year")["all_new"].mean()}); pooled["retained"] = pooled["n"]/pooled["n_all"]
    rows = []
    for y0, y1 in SPEC["year_pairs"]:
        for t in CNT:
            for tn in TNS:
                s = dc[dc["type"] == t]
                if tn != "전체": s = s[s["team_novelty"] == tn]
                n0, n1 = int((s["year"] == y0).sum()), int((s["year"] == y1).sum())
                rows.append(dict(variant=name, pair=f"{y0}->{y1}", type=t, team=tn, n0=n0, n1=n1, ratio=n1/n0 if n0 else np.nan))
    R2 = pd.DataFrame(rows)
    sr_ = dc["sr"].values; nb = np.where(sr_ == 0, 0, np.where(sr_ < 0.5, 1, 2)); tb = np.digitize(dc["n_auth"].values, SPEC["team_bins"]); strat = nb*K + tb
    yr = dc["year"].values; yv = dc["y"].values.astype(float); rng = np.random.default_rng(SPEC["seed"]); rows = []
    for y0, y1 in SPEC["year_pairs"]:
        base = decomp(np.ones(len(dc)), yr, yv, strat, y0, y1); bs = np.array([decomp(rng.poisson(1.0, len(dc)).astype(float), yr, yv, strat, y0, y1) for _ in range(B)])
        r = dict(variant=name, pair=f"{y0}->{y1}", n0=int((yr == y0).sum()), n1=int((yr == y1).sum()))
        for i, nm in enumerate(["total", "within", "composition"]): r[nm], r[nm+"_lo"], r[nm+"_hi"] = base[i], np.percentile(bs[:, i], 2.5), np.percentile(bs[:, i], 97.5)
        rows.append(r)
    C3 = pd.DataFrame(rows)
    D4 = D4s = D4b = None
    if name in SPEC["d4_variants"]:
        D4, store = d4_table(U, name); rb = np.random.default_rng(SPEC["seed"]); t0, t1 = SPEC["d4_ref_year"], SPEC["d4_years"][-1]; rows = []
        for pr in (True, False):
            b, lo, hi = d4_boot(store[(t0, pr)], store[(t1, pr)], rb); rows.append(dict(variant=name, prior_intl=pr, ref_year=t0, last_year=t1, std_change=b, lo=lo, hi=hi))
        D4b = pd.DataFrame(rows)
    return dict(g=g, pooled=pooled, R2=R2, C3=C3, D4=D4, D4b=D4b)

sec("V. 변형별 D1~D3 재계산")
res = {name: run(name, cfg) for name, cfg in SPEC["variants"].items()}
G = pd.concat([r["g"] for r in res.values()]); R2 = pd.concat([r["R2"] for r in res.values()]); C3 = pd.concat([r["C3"] for r in res.values()])
save("d1_by_variant", G); save("d2_ratios_by_variant", R2); save("d3_decomp_by_variant", C3)
ya, yb = SPEC["main_pair"]; pk = f"{ya}->{yb}"; rows = []
for name, r in res.items():
    P = r["pooled"]; row = dict(variant=name, min_cover=SPEC["variants"][name]["min_cover"], n_cn_used_last=int(P.loc[SY[-1], "n"]), retained_cn_first=P.loc[SY[0], "retained"], retained_cn_last=P.loc[SY[-1], "retained"], allnew_cn_first=P.loc[SY[0], "all_new"], allnew_cn_main0=P.loc[ya, "all_new"], allnew_cn_last=P.loc[SY[-1], "all_new"])
    for t, k in zip(CNT, ["solo", "us", "oth"]): row["ratio_%s_est" % k] = float(r["R2"][(r["R2"]["pair"] == pk) & (r["R2"]["type"] == t) & (r["R2"]["team"] == "기존 저자 포함")]["ratio"].iloc[0])
    c = r["C3"][r["C3"]["pair"] == pk].iloc[0]
    for k in ["within", "within_lo", "within_hi", "composition", "composition_lo", "composition_hi"]: row["d3_"+k] = c[k]
    rows.append(row)
SUM = pd.DataFrame(rows); save("summary_by_variant", SUM)
print(f"[변형별 요약: 중국 논문 기준, D3는 {pk}]"); print(SUM.round(3).to_string(index=False))
for col in ["mean_new_share", "share_all_new_team", "retained"]:
    print(f"\n[{col}: 변형 x 유형, {SY}]"); print(G[G["year"].isin(SY)].pivot_table(index=["variant", "type"], columns="year", values=col).round(3).to_string())
print("\n[성장 배율 %s]" % pk); print(R2[R2["pair"] == pk].pivot_table(index=["variant", "type"], columns="team", values="ratio").round(2).to_string())
print("\n[D3 층 내/구성 전 기간]"); print(C3.round(4).to_string(index=False))

sec("D4c. 연간 편수 통제: 국제공저 경험자의 당해 연도 국내 단독 비율")
D4 = pd.concat([r["D4"] for r in res.values() if r["D4"] is not None]); D4b = pd.concat([r["D4b"] for r in res.values() if r["D4b"] is not None]); save("d4_by_papers", D4); save("d4_standardized_change", D4b)
print("[편수 층별 국내 단독 비율 / 저자 수]")
print(D4.pivot_table(index=["variant", "prior_intl", "pbin"], columns="year", values="share_domestic_only").round(3).to_string())
print(D4.pivot_table(index=["variant", "prior_intl", "pbin"], columns="year", values="n_authors").to_string())
print("\n[기준 연도 편수 분포로 표준화한 변화와 저자 단위 Poisson 구간]"); print(D4b.round(4).to_string(index=False))

sec("사전 규칙 판정(변형별 코드 계산)")
V1 = SUM.apply(lambda r: (r["d3_within_hi"] < 0) and (r["d3_composition_hi"] >= 0), axis=1)
V2 = SUM.apply(lambda r: r["ratio_solo_est"] > max(r["ratio_oth_est"], r["ratio_us_est"]), axis=1)
V3 = SUM.apply(lambda r: r["allnew_cn_last"] < r["allnew_cn_first"], axis=1)
print(pd.DataFrame({"variant": SUM["variant"], "V1_D3": V1.values, "V2_D2": V2.values, "V3_allnew_down": V3.values}).to_string(index=False))
t0, t1 = SPEC["d4_ref_year"], SPEC["d4_years"][-1]; v4 = {}
for name in SPEC["d4_variants"]:
    x = D4[(D4["variant"] == name) & (D4["prior_intl"])]; a = x[x["year"] == t0].set_index("pbin")["share_domestic_only"]; b = x[x["year"] == t1].set_index("pbin")["share_domestic_only"]
    idx = a.index.intersection(b.index); inc = bool(len(idx) > 0 and (b[idx] > a[idx]).all()); lo = float(D4b[(D4b["variant"] == name) & (D4b["prior_intl"])]["lo"].iloc[0]); v4[name] = inc and lo > 0
    print(f"V4 {name}: 모든 편수 층에서 증가={inc} (층 {list(idx)}), 표준화 변화 구간 하한={lo:.4f} -> {'충족' if v4[name] else '미충족'}")
print("\n종합: V1 모든 변형 %s | V2 모든 변형 %s | V3 모든 변형 %s | V4 모든 D4 변형 %s" % (bool(V1.all()), bool(V2.all()), bool(V3.all()), all(v4.values())))
print("주의: keep_all은 동명이인 병합으로 기존 저자가 과대 분류되는 경계 변형이므로, base와 방향이 같은지를 먼저 보고 크기는 비교하지 않는다.")

meta = dict(at=now(), quick=QUICK, B=B, posthoc_sha=h6, refs={"y0": pl["sha256"], **{k.lower(): v["sha256"] for k, v in prev.items()}, "s7": P7["sha256"], "s8v2": P8["sha256"]}, tables=saved, outputs={f.name: sha_f(f) for f in sorted(OUT.glob("s6_*.csv"))})
(OUT/f"Y6_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
if not QUICK:
    with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f:
        f.write(f"- {now()} | Y6 사후 민감도(위험군 이름 처리·커버리지 기준 변형 6종 D1~D3 재계산, D4 연간 편수 통제), 명세 해시 {h6[:12]}, B={B}. Y5 결과 열람 뒤 설계 | 15_Y_sens5 | 커버리지 편향 점검\n")
    if COMMIT:
        t = f"Y-sens5-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
        if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
        else:
            print("add", git("add", "--", "paper1/15_Y_sens5", "paper1/y6_robust.py", "paper1/10_Y_advanced/CHANGELOG_Y.md").returncode)
            r = git("commit", "-m", "Y6 post-hoc (coverage-bias sensitivity and D4 paper-count control)"); print("commit", r.returncode, (r.stdout + r.stderr)[:120])
            r = git("tag", "-a", t, "-m", "Y6 post-hoc"); print("tag", r.returncode, r.stderr.strip())
print("\n저장:", saved)
