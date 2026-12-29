# -*- coding: utf-8 -*-
# Y10. 사후 보완(계획 밖): P1 롤링 5년 창, P2 절대량, P3 저널 클러스터 부트스트랩, P4 신규 정의 곡선, P5 수치 불일치 분해
# 사용: python3 y10_priority.py quick | python3 y10_priority.py
import sys, json, hashlib, warnings, subprocess
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
QUICK = "quick" in sys.argv[1:]; COMMIT = True
ROOT = Path.home() / "Research/project"
DATA, S0, S1, S2, S7, S8 = ROOT/"analysis_data/final", ROOT/"paper1/00_S0", ROOT/"paper1/01_S1", ROOT/"paper1/02_S2", ROOT/"paper1/07_S7", ROOT/"paper1/08_S8"
PAL = ROOT/"analysis_data/paper_author_long.csv"; Y = ROOT/"paper1/10_Y_advanced"
PREV = {"Y2": "11_Y_sens/Y2", "Y3": "12_Y_sens2/Y3", "Y4": "13_Y_sens3/Y4", "Y5": "14_Y_sens4/Y5", "Y6": "15_Y_sens5/Y6", "Y7": "16_Y_sens6/Y7", "Y8": "17_Y_sens7/Y8", "Y9": "18_Y_sens8/Y9"}
OUT = ROOT/"paper1/19_Y_sens9"; OUT.mkdir(parents=True, exist_ok=True)
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
tf = lambda s: s.astype(str).str.strip().str.lower().isin(["1", "1.0", "true", "t", "yes"])
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)

SPEC = dict(version=1, seed=2026, B=200,
    status="사후 보완(계획 밖, Y9 결과 열람 뒤 설계). Y-0, Y2~Y9, S7, S8 v2 불변.",
    sample="Y8·Y9와 동일(논문 75,739편, 중국 단독 11,353편). 저널은 venue_short.",
    windows="롤링 5년 창, 종료 연도 2011~2025", new_lag=2, est_gaps=[1, 2, 3, 4, 5, 6], min_cover=0.5, main_pair=[2020, 2025],
    author_exclude=["ambiguous", "heavy"],
    parts=["P1 롤링 5년 창 국가 몫(US, CN, 상위5, HHI)과 신규 저자 슬롯 비중",
           "P2 국가별 질량·편수 절대량 시계열(전체, 고정 14개 저널)",
           "P3 저널 단위 클러스터 부트스트랩(저널 복원추출): 국가 몫 변화, 중국 단독 배율, 중국 논문 국제공저율 변화",
           "P4 기존 저자 정의(첫 등장 후 g년, g=1..6) 곡선: 중국 단독 배율과 증가분 기여",
           "P5 중국 단독 637/2610 대 587/2472 차이의 원인별 분해와 상·하한 비율"],
    decision_rules=["W1: 롤링 창 종료 2025의 CN 몫이 종료 2020보다 크고 US 몫이 작으면 '6년 창과 무관하게 선두 교체 방향 유지'",
                    "C1: 저널 클러스터 부트스트랩에서 CN 몫 변화와 US 몫 변화의 구간이 0을 배제하면 '저널 구성 불확실성을 반영해도 방향 유지'",
                    "D1: g=1..6 모두에서 기존 저자 포함 팀의 증가분 기여가 0.5 초과이면 '기존 저자 우세는 정의 임계에 견고'",
                    "R1: 상·하한 두 경우 모두 기존 저자 포함 팀 증가분 기여가 0.5 초과이면 '86% 서술은 미분류 처리에 견고'"],
    interpretation="서술적 분해이며 인과 아님. 저널 클러스터 부트스트랩은 저널 구성 불확실성만 반영하고 저자 단위 의존은 반영하지 않음. 첫 등장은 34개 저널 코퍼스 기준.")
B = 30 if QUICK else SPEC["B"]

pl = json.loads((Y/"Y_0_PLAN.json").read_text(encoding="utf-8")); assert pl["sha256"] == spec_hash(pl), "Y-0 해시 불일치"
prev = {}
for k, p in PREV.items():
    f = ROOT/"paper1"/f"{p}_POSTHOC_SPEC.json"; prev[k] = json.loads(f.read_text(encoding="utf-8")); assert prev[k]["sha256"] == spec_hash(prev[k]), f"{k} 해시 불일치"
P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
assert P7["sha256"] == spec_hash(P7) and P8["sha256"] == spec_hash(P8), "S7/S8 해시 불일치"
h10 = spec_hash(SPEC); p10 = OUT/"Y10_POSTHOC_SPEC.json"
print("검증 통과 Y-0 %s | %s | 사후 명세 %s | QUICK=%s B=%d" % (pl["sha256"][:12], " ".join(f"{k} {v['sha256'][:8]}" for k, v in prev.items()), h10[:12], QUICK, B))
if not QUICK:
    if p10.exists():
        if json.loads(p10.read_text(encoding="utf-8"))["sha256"] != h10: raise SystemExit("사후 명세가 동결된 값과 다릅니다(변경 금지)")
    else:
        p10.write_text(json.dumps(dict(SPEC, created=now(), sha256=h10, refs={"Y0": pl["sha256"], **{k: v["sha256"] for k, v in prev.items()}, "S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8"); print("사후 명세 동결 파일 기록:", p10.name)
rng = np.random.default_rng(SPEC["seed"]); saved = {}
def save(name, df, idx=False): df.to_csv(OUT/f"s10_{name}{'_QUICK' if QUICK else ''}.csv", index=idx, encoding="utf-8-sig"); saved[name] = len(df)

# ---------- 데이터 ----------
PER = {k: tuple(v) for k, v in P7["periods"].items()}; PK = list(PER); YP = {y: k for k, (a, b) in PER.items() for y in range(a, b+1)}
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
cn = set(PC[PC.c == "CN"].pid); d["cn"] = d.index.isin(cn); d["type"] = np.where(~d["cn"], "비중국", np.where(d["nc"] == 1, "CN 단독", "CN 공저"))
assert len(d) == 75739 and int((d["type"] == "CN 단독").sum()) == 11353, "표본이 Y8/Y9와 다릅니다"
print(f"논문 {len(d):,} | CN 단독 {int((d['type']=='CN 단독').sum()):,}")
pm_ = S2/"country_mass_long.parquet"; M0 = pd.read_parquet(pm_) if pm_.exists() else pd.read_csv(S2/"country_mass_long.csv.gz", dtype={"pid": str}); M0["pid"] = M0.pid.astype(str)
sp_ = P7["main"]; Mk = M0[(M0.scheme == sp_["scheme"]) & (M0.variant == "main") & (M0.year >= 2007)].copy(); Mk = Mk[~Mk.country.isin(UNK)].copy(); Mk["per"] = Mk.year.map(YP)
Mk = Mk.merge(F[["pid", "fixed_venue"]], on="pid", how="left"); Mk["fx"] = tf(Mk.fixed_venue.fillna(0))
# 저자 층
pal = pd.read_csv(PAL, usecols=["pid", "author_pos", "name_norm"], dtype={"pid": str}).dropna().drop_duplicates(["pid", "author_pos"])
first = pal.merge(F_all[["pid", "year"]], on="pid").groupby("name_norm")["year"].min()
risk = pd.read_csv(DATA/"F2_risk_names.csv"); mrk = np.zeros(len(risk), bool)
for c in SPEC["author_exclude"]: mrk |= tf(risk[c]).values
RISK = set(risk["name_norm"][mrk])
Au = A[A.pid.isin(d.index)][["pid", "rank", "cs_main"]].copy(); Au["author_pos"] = Au["rank"] + 1
Au = Au.merge(pal, on=["pid", "author_pos"], how="left").join(d[["year"]], on="pid"); Au["fy"] = Au["name_norm"].map(first)
Au["name_ok"] = Au["name_norm"].notna(); Au["usable"] = Au["name_ok"] & ~Au["name_norm"].isin(RISK)
Au["cn_auth"] = Au["cs_main"].str.contains(r"(?:^|\|)CN(?:$|\|)", regex=True)
U = Au[Au.usable].copy()
pp = U.groupby("pid").agg(nu=("fy", "size"), minfy=("fy", "min")); nok = Au.groupby("pid")["name_ok"].sum().rename("n_ok")
d2 = d.join(pp).join(nok); d2[["nu", "n_ok"]] = d2[["nu", "n_ok"]].fillna(0); d2["cover"] = d2["nu"]/d2["n_auth"]

# =============== P1 ===============
sec("P1. 롤링 5년 창: 국가 몫과 신규 저자 슬롯 비중")
rows = []
for e in range(2011, 2026):
    s = Mk[(Mk.year >= e-4) & (Mk.year <= e)]; m = s.groupby("country").w.sum(); sh = m/m.sum(); ua = U[(U.year >= e-4) & (U.year <= e)]; nw = ua.fy >= ua.year - SPEC["new_lag"]
    rows.append(dict(end=e, US=sh.get("US", 0), CN=sh.get("CN", 0), top5=sh.sort_values(ascending=False).head(5).sum(), HHI=(sh**2).sum(), n_countries=int((m > 0).sum()), mass=m.sum(),
                     new_slot_share=nw.mean(), cn_among_new=ua.cn_auth[nw].mean(), cn_among_est=ua.cn_auth[~nw].mean()))
P1 = pd.DataFrame(rows); save("rolling_windows", P1); print(P1.round(3).to_string(index=False))
r = P1.set_index("end"); w1 = bool(r.loc[2025, "CN"] > r.loc[2020, "CN"] and r.loc[2025, "US"] < r.loc[2020, "US"])

# =============== P2 ===============
sec("P2. 절대량 시계열(질량, 편수)")
yv = Mk.groupby("year").w.sum().rename("all_mass"); out = pd.DataFrame(yv)
for c in ["US", "CN", "GB", "CA", "AU", "DE"]:
    out[c+"_mass"] = Mk[Mk.country == c].groupby("year").w.sum(); out[c+"_mass_fixed14"] = Mk[(Mk.country == c) & Mk.fx].groupby("year").w.sum()
out["fixed14_all_mass"] = Mk[Mk.fx].groupby("year").w.sum(); out["papers_d"] = d.groupby("year").size(); out["cn_solo_papers"] = d[d.type == "CN 단독"].groupby("year").size()
P2 = out.fillna(0).reset_index(); save("absolute_series", P2); print(P2[P2.year.isin([2007, 2010, 2015, 2018, 2020, 2022, 2025])].round(0).to_string(index=False))
a = P2.set_index("year"); print(f"\nUS 질량 2007-09 평균 {a.loc[2007:2009,'US_mass'].mean():.0f} -> 2023-25 평균 {a.loc[2023:2025,'US_mass'].mean():.0f} (절대량 감소 여부), 고정14: {a.loc[2007:2009,'US_mass_fixed14'].mean():.0f} -> {a.loc[2023:2025,'US_mass_fixed14'].mean():.0f}")

# =============== P3 ===============
sec("P3. 저널 클러스터 부트스트랩(저널 복원추출)")
V = sorted(set(Mk.venue_short.astype(str)) | set(d.venue)); VI = {v: i for i, v in enumerate(V)}; Jn = len(V); NP = len(PK)
def cube(col, mask):
    s = Mk[mask]; arr = np.zeros((Jn, NP)); g = s.groupby([s.venue_short.astype(str).map(VI), s.per.map({k: i for i, k in enumerate(PK)})])[col].sum()
    for (j, p), v in g.items(): arr[int(j), int(p)] = v
    return arr
TOT, USm, CNm = cube("w", Mk.w.notna()), cube("w", Mk.country == "US"), cube("w", Mk.country == "CN")
t0, t1 = SPEC["main_pair"]; yj = d.venue.map(VI).values
def vcnt(mask, yr_): m = mask & (d.year.values == yr_); return np.bincount(yj[m], minlength=Jn).astype(float)
SOLO0, SOLO1 = vcnt((d.type == "CN 단독").values, t0), vcnt((d.type == "CN 단독").values, t1)
cnm = d.cn.values; IN0 = np.bincount(yj[cnm & (d.year.values == t0)], minlength=Jn).astype(float); IK0 = np.bincount(yj[cnm & (d.year.values == t0)], weights=d.y.values[cnm & (d.year.values == t0)], minlength=Jn)
IN1 = np.bincount(yj[cnm & (d.year.values == t1)], minlength=Jn).astype(float); IK1 = np.bincount(yj[cnm & (d.year.values == t1)], weights=d.y.values[cnm & (d.year.values == t1)], minlength=Jn)
def stats(w):
    s = lambda A_, p: (w@A_[:, p])/(w@TOT[:, p]); a, b = 0, NP-1
    return dict(CN_P0709=s(CNm, a), CN_P2025=s(CNm, b), CN_change=s(CNm, b)-s(CNm, a), US_P0709=s(USm, a), US_P2025=s(USm, b), US_change=s(USm, b)-s(USm, a),
                solo_ratio=(w@SOLO1)/max(w@SOLO0, 1e-9), cn_intl0=(w@IK0)/max(w@IN0, 1e-9), cn_intl1=(w@IK1)/max(w@IN1, 1e-9), cn_intl_change=(w@IK1)/max(w@IN1, 1e-9)-(w@IK0)/max(w@IN0, 1e-9))
base = stats(np.ones(Jn)); bs = pd.DataFrame([stats(rng.multinomial(Jn, np.ones(Jn)/Jn).astype(float)) for _ in range(B)])
P3 = pd.DataFrame([dict(stat=k, point=v, lo=bs[k].quantile(0.025), hi=bs[k].quantile(0.975)) for k, v in base.items()]); save("journal_cluster_bootstrap", P3); print(P3.round(4).to_string(index=False))
c1 = bool(P3.set_index("stat").loc["CN_change", "lo"] > 0 and P3.set_index("stat").loc["US_change", "hi"] < 0)

# =============== P4 ===============
sec("P4. 기존 저자 정의(첫 등장 후 g년) 곡선: 중국 단독, 클래스화 조건 cover >= %.1f" % SPEC["min_cover"])
sd = d2[(d2.type == "CN 단독") & (d2.cover >= SPEC["min_cover"]) & (d2.nu > 0)]; rows = []
for g in SPEC["est_gaps"]:
    for lab, cond in [("기존 저자 포함", sd.minfy <= sd.year - g), ("전원 신규", sd.minfy > sd.year - g)]:
        n0, n1 = int(((sd.year == t0) & cond).sum()), int(((sd.year == t1) & cond).sum()); rows.append(dict(gap=g, team=lab, n0=n0, n1=n1, ratio=n1/n0 if n0 else np.nan))
P4 = pd.DataFrame(rows); T = P4.pivot(index="gap", columns="team", values=["n0", "n1"]); inc = (T[("n1", "기존 저자 포함")]-T[("n0", "기존 저자 포함")]) / ((T[("n1", "기존 저자 포함")]+T[("n1", "전원 신규")]) - (T[("n0", "기존 저자 포함")]+T[("n0", "전원 신규")]))
P4 = P4.merge(inc.rename("est_inc_share").reset_index(), on="gap"); save("novelty_gap_curve", P4); print(P4.round(3).to_string(index=False))
chk = P4[(P4.gap == 3)].set_index("team"); print("\n[검증] g=3: 기존 포함 %d->%d, 전원 신규 %d->%d (Y5 보고: 333->1950, 254->522)" % (chk.loc["기존 저자 포함", "n0"], chk.loc["기존 저자 포함", "n1"], chk.loc["전원 신규", "n0"], chk.loc["전원 신규", "n1"]))
d1 = bool((P4.groupby("gap").est_inc_share.first() > 0.5).all())

# =============== P5 ===============
sec("P5. 중국 단독 637/2610 대 587/2472 차이 분해")
sa = d2[d2.type == "CN 단독"].copy(); sa["classified"] = (sa.cover >= SPEC["min_cover"]) & (sa.nu > 0)
sa["cause"] = np.where(sa.classified, "분류됨", np.where(sa.n_ok/sa.n_auth < SPEC["min_cover"], "이름 매칭 부족", np.where(sa.nu == 0, "사용 가능 저자 0", "위험군 제외로 커버리지 미달")))
P5a = sa[sa.year.isin([t0, t1])].groupby(["year", "cause"]).size().unstack(fill_value=0); P5a["합계"] = P5a.sum(1); save("reconcile_counts", P5a, True); print(P5a.to_string())
sc = sa[sa.classified]; has = lambda df, t: int(((df.year == t) & (df.minfy <= df.year - 3)).sum()); tot = lambda df, t: int((df.year == t).sum())
e0, e1 = has(sc, t0), has(sc, t1); c0, c1_ = tot(sc, t0), tot(sc, t1); u0, u1 = tot(sa, t0)-c0, tot(sa, t1)-c1_; T0, T1 = tot(sa, t0), tot(sa, t1)
rows = [dict(case="Y5 기준(미분류 제외)", est0=e0, est1=e1, tot0=c0, tot1=c1_), dict(case="상한(미분류=기존 저자 포함)", est0=e0+u0, est1=e1+u1, tot0=T0, tot1=T1), dict(case="하한(미분류=전원 신규)", est0=e0, est1=e1, tot0=T0, tot1=T1)]
P5b = pd.DataFrame(rows); P5b["est_ratio"] = P5b.est1/P5b.est0; P5b["est_inc_share"] = (P5b.est1-P5b.est0)/(P5b.tot1-P5b.tot0); save("reconcile_bounds", P5b); print("\n", P5b.round(3).to_string(index=False))
r1 = bool((P5b.est_inc_share > 0.5).all())

sec("사전 규칙 판정(코드 계산)")
print(f"W1 롤링 창 종료 2025 대 2020: CN {r.loc[2025,'CN']:.3f} vs {r.loc[2020,'CN']:.3f}, US {r.loc[2025,'US']:.3f} vs {r.loc[2020,'US']:.3f} -> {'충족' if w1 else '미충족'}")
print(f"C1 저널 클러스터 부트스트랩 CN 변화 하한>0 이고 US 변화 상한<0 -> {'충족' if c1 else '미충족'}")
print(f"D1 g=1..6 모두 기존 저자 포함 증가분 기여 > 0.5 -> {'충족' if d1 else '미충족'}")
print(f"R1 상·하한 모두 기존 저자 포함 증가분 기여 > 0.5 -> {'충족' if r1 else '미충족'}")

meta = dict(at=now(), quick=QUICK, B=B, posthoc_sha=h10, refs={"y0": pl["sha256"], **{k.lower(): v["sha256"] for k, v in prev.items()}, "s7": P7["sha256"], "s8v2": P8["sha256"]}, tables=saved, outputs={f.name: sha_f(f) for f in sorted(OUT.glob("s10_*.csv"))})
(OUT/f"Y10_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
if not QUICK:
    with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f:
        f.write(f"- {now()} | Y10 사후 보완(롤링 5년 창, 절대량, 저널 클러스터 부트스트랩, 신규 정의 곡선, 수치 불일치 분해), 명세 해시 {h10[:12]}, B={B}. Y9 결과 열람 뒤 설계 | 19_Y_sens9 | 심사 대비 보완\n")
    if COMMIT:
        t = f"Y-sens9-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
        if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
        else:
            print("add", git("add", "--", "paper1/19_Y_sens9", "paper1/y10_priority.py", "paper1/10_Y_advanced/CHANGELOG_Y.md").returncode)
            rr = git("commit", "-m", "Y10 post-hoc (rolling windows, absolute series, journal-cluster bootstrap, novelty curve, count reconciliation)"); print("commit", rr.returncode, (rr.stdout + rr.stderr)[:120])
            rr = git("tag", "-a", t, "-m", "Y10 post-hoc"); print("tag", rr.returncode, rr.stderr.strip())
print("\n저장:", saved)
