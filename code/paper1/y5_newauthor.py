# -*- coding: utf-8 -*-
# Y5. 사후 분석(계획 밖): 중국 단독 논문 급증과 신규 저자 유입
# 사용: python3 y5_newauthor.py quick | python3 y5_newauthor.py
import sys, json, hashlib, warnings, subprocess
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)

QUICK = "quick" in sys.argv[1:]
COMMIT = True
B = 30 if QUICK else 200

ROOT = Path.home() / "Research/project"
DATA, S0, S1, S2, S7, S8 = ROOT/"analysis_data/final", ROOT/"paper1/00_S0", ROOT/"paper1/01_S1", ROOT/"paper1/02_S2", ROOT/"paper1/07_S7", ROOT/"paper1/08_S8"
PAL = ROOT/"analysis_data/paper_author_long.csv"
Y = ROOT/"paper1/10_Y_advanced"; SENS = ROOT/"paper1/11_Y_sens"; SENS2 = ROOT/"paper1/12_Y_sens2"; SENS3 = ROOT/"paper1/13_Y_sens3"; OUT = ROOT/"paper1/14_Y_sens4"; OUT.mkdir(parents=True, exist_ok=True)
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
tf = lambda s: s.astype(str).str.strip().str.lower().isin(["1", "1.0", "true", "t", "yes"])
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)

SPEC = dict(version=1, seed=2026,
    status="사후 분석(계획 밖, Y-0·Y2·Y3·Y4 결과 열람 뒤 설계). Y-0 31e78a1de3d0, Y2 2b7e40cd42db, Y3 f4a7200954e9, Y4 97f0536df588, S7 2a7a1091d7b4, S8 v2 9f59a75d7c63 불변.",
    novelty_def="저자 첫 등장 연도(코퍼스 전체, 이름 기준) >= 논문 연도-2 이면 신규 진입자, 그 외 기존 저자. 이름 매칭 실패·위험군 이름 제외.",
    min_cover=0.5, novelty_bins="논문 내 신규 진입자 비중 0 / (0,0.5) / >=0.5", team_bins=[2, 3, 4, 6], year_pairs=[[2015, 2020], [2020, 2025], [2022, 2025]], est_gap=3, intl_window=5, B=200,
    parts=["D1 유형별 연도별 신규 진입자 비중, 전원 신규 팀 비중, 커버리지",
           "D2 중국 논문 유형 x (기존 저자 포함/전원 신규) 건수와 2020->2025 성장 배율",
           "D3 중국 논문 국제공저율 변화의 (신규 비중 3구간 x 팀 규모 5구간) 층 내/구성 정확 분해, Poisson 부트스트랩",
           "D4 기존 중국 소속 저자 중 최근 5년 국제공저 경험자의 당해 연도 국내 단독 전환 비율"],
    decision_rules=["D3: 2020->2025 층 내 항 구간이 0 미만이면 '신규 저자 비중과 팀 규모를 고정해도 중국 논문의 국제공저율이 낮아짐', 구성 항 구간이 0 미만이면 '신규 진입자 증가가 하락에 기여'",
                    "D2: 중국 단독 논문의 성장 배율이 기존 저자 포함 팀에서도 중국+기타·중국+미국보다 크면 '신규 유입만으로 설명되지 않음'",
                    "D4: 국제공저 경험자 중 당해 국내 단독 전환 비율이 2020 대비 2025에 증가하고 구간 없이 방향만 보고함(기술 지표)"],
    interpretation="서술적 분해이며 인과 아님. 이름 기반 동일인 가정, 중국계 이름은 동명이인·표기 변이가 많아 위험군 제외가 선택 표본을 만들 수 있음(커버리지 병기). 첫 등장 연도는 경력 시작의 상한. 소속 국가는 국적이 아님.")

pl = json.loads((Y/"Y_0_PLAN.json").read_text(encoding="utf-8")); assert pl["sha256"] == spec_hash(pl), "Y-0 해시 불일치"
y2 = json.loads((SENS/"Y2_POSTHOC_SPEC.json").read_text(encoding="utf-8")); assert y2["sha256"] == spec_hash(y2), "Y2 해시 불일치"
y3 = json.loads((SENS2/"Y3_POSTHOC_SPEC.json").read_text(encoding="utf-8")); assert y3["sha256"] == spec_hash(y3), "Y3 해시 불일치"
y4 = json.loads((SENS3/"Y4_POSTHOC_SPEC.json").read_text(encoding="utf-8")); assert y4["sha256"] == spec_hash(y4), "Y4 해시 불일치"
P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
assert P7["sha256"] == spec_hash(P7) and P8["sha256"] == spec_hash(P8), "S7/S8 해시 불일치"
h5 = spec_hash(SPEC); p5 = OUT/"Y5_POSTHOC_SPEC.json"
print(f"검증 통과 Y-0 {pl['sha256'][:12]} | Y2 {y2['sha256'][:12]} | Y3 {y3['sha256'][:12]} | Y4 {y4['sha256'][:12]} | 사후 명세 {h5[:12]} | QUICK={QUICK} B={B}")
if not QUICK:
    if p5.exists():
        if json.loads(p5.read_text(encoding="utf-8"))["sha256"] != h5: raise SystemExit("사후 명세가 동결된 값과 다릅니다(변경 금지)")
    else:
        p5.write_text(json.dumps(dict(SPEC, created=now(), sha256=h5, refs={"Y0": pl["sha256"], "Y2": y2["sha256"], "Y3": y3["sha256"], "Y4": y4["sha256"], "S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8"); print("사후 명세 동결 파일 기록:", p5.name)

rng = np.random.default_rng(SPEC["seed"]); saved = {}
def save(name, df, idx=False): df.to_csv(OUT/f"s5_{name}{'_QUICK' if QUICK else ''}.csv", index=idx, encoding="utf-8-sig"); saved[name] = len(df)

# ---------- 데이터(y4_decompose.py와 동일 규칙) ----------
PER = {k: tuple(v) for k, v in P7["periods"].items()}; YP = {y: k for k, (a, b) in PER.items() for y in range(a, b+1)}
UNK = ["UNK", "ZZ_former"]
F1 = pd.read_csv(DATA/"F1_papers.csv", low_memory=False); F1["pid"] = F1.pid.astype(str)
exf = S0/"EXCLUDE_PIDS_FROZEN.csv"; log = pd.read_csv(S0/"FREEZE_LOG.csv"); assert sha_f(exf) == log[log.file == exf.name].iloc[-1].sha256, "EXCLUDE 해시 불일치"
F_all = F1[~F1.pid.isin(set(pd.read_csv(exf, dtype=str, encoding="utf-8-sig").pid))].copy(); F_all = F_all[F_all.year.notna()]; F_all["year"] = F_all.year.astype(int)
F = F_all[F_all.year >= 2007].copy()
print(f"F_all 연도 범위 {F_all.year.min()}~{F_all.year.max()} (첫 등장 연도의 좌측 절단 점검)")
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
d["type"] = np.where(~d.cn, "비중국", np.where(d.nc == 1, "CN 단독", np.where(d.us, "CN+US", "CN+기타")))
print(f"논문 {len(d):,} | 중국 참여 {int(d.cn.sum()):,}")

# ---------- 저자 층 ----------
pal = pd.read_csv(PAL, usecols=["pid", "author_pos", "name_norm"], dtype={"pid": str}).dropna().drop_duplicates(["pid", "author_pos"])
first = pal.merge(F_all[["pid", "year"]], on="pid").groupby("name_norm").year.min()
risk = pd.read_csv(DATA/"F2_risk_names.csv"); RISK = set(risk[tf(risk.ambiguous) | tf(risk.heavy)].name_norm)
Au = A[A.pid.isin(d.index)][["pid", "rank", "cs_main"]].copy(); Au["author_pos"] = Au["rank"] + 1
Au = Au.merge(pal, on=["pid", "author_pos"], how="left"); print(f"이름 매칭 실패 {Au.name_norm.isna().mean():.2%}")
Au["usable"] = Au.name_norm.notna() & ~Au.name_norm.isin(RISK)
Au = Au.join(d[["year", "y", "cn", "type"]], on="pid"); Au["first_year"] = Au.name_norm.map(first)
Au["recent"] = Au.first_year >= Au.year - 2; Au["est"] = Au.first_year <= Au.year - SPEC["est_gap"]
Au["cn_auth"] = Au.cs_main.str.contains(r"(?:^|\|)CN(?:$|\|)", regex=True)
U = Au[Au.usable]
agg = U.groupby("pid").agg(nu=("recent", "size"), nr=("recent", "sum"), n_est=("est", "sum"))
d = d.join(agg); d[["nu", "nr", "n_est"]] = d[["nu", "nr", "n_est"]].fillna(0)
d["cover"] = d.nu/d.n_auth; d["sr"] = np.where(d.nu > 0, d.nr/np.maximum(d.nu, 1), np.nan)
ds = d[(d.cover >= SPEC["min_cover"]) & (d.nu > 0)].copy()
print(f"커버리지 조건(이름 사용 가능 저자 >= {SPEC['min_cover']:.0%}) 통과 논문 {len(ds):,} / {len(d):,}; 중국 참여 {int(ds.cn.sum()):,} / {int(d.cn.sum()):,}")
TYPES = ["CN 단독", "CN+US", "CN+기타", "비중국"]; YSEL = [2015, 2020, 2022, 2025]; YRS = list(range(2012, 2026))

# =============== D1 ===============
sec("D1. 유형별 신규 진입자 비중, 전원 신규 팀 비중, 커버리지")
ds["all_new"] = (ds.nr == ds.nu); ds["has_est"] = (ds["n_est"] >= 1)
g = ds.groupby(["year", "type"]).agg(n=("sr", "size"), mean_new_share=("sr", "mean"), share_all_new_team=("all_new", "mean"), share_has_established=("has_est", "mean")).reset_index()
cov = d.groupby(["year", "type"]).agg(n_all=("cover", "size"), mean_cover=("cover", "mean")).reset_index(); g = g.merge(cov, on=["year", "type"]); g["retained"] = g.n/g.n_all
save("novelty_by_type_year", g)
for col in ["mean_new_share", "share_all_new_team", "retained", "n"]:
    print(f"\n[{col}]"); print(g[g.year.isin(YSEL)].pivot(index="type", columns="year", values=col).reindex(TYPES).round(3).to_string())
print("\n주의: retained(이름 사용 가능 논문 비율)가 유형·연도에 따라 크게 다르면 선택 편향. 중국계 이름 위험군 제외 영향.")

# =============== D2 ===============
sec("D2. 중국 논문 유형 x (기존 저자 포함 / 전원 신규) 건수와 성장 배율")
dc = ds[ds.cn].copy(); dc["team_novelty"] = np.where(dc.has_est, "기존 저자 포함", "전원 신규")
c2 = dc.groupby(["year", "type", "team_novelty"]).size().unstack(["type", "team_novelty"], fill_value=0).reindex(YRS, fill_value=0)
save("cn_type_novelty_counts", c2, True); print(c2.loc[YSEL].to_string())
rows = []
for t in ["CN 단독", "CN+US", "CN+기타"]:
    for tn in ["기존 저자 포함", "전원 신규", "전체"]:
        s = dc[(dc.type == t)] if tn == "전체" else dc[(dc.type == t) & (dc.team_novelty == tn)]; n20, n25 = (s.year == 2020).sum(), (s.year == 2025).sum()
        rows.append(dict(type=t, team=tn, n2020=n20, n2025=n25, ratio=n25/n20 if n20 else np.nan))
R2 = pd.DataFrame(rows); save("growth_ratios", R2); print("\n[2020->2025 건수 배율]\n", R2.round(2).to_string(index=False))
sh = dc.groupby(["year", "team_novelty"]).size().unstack(fill_value=0); sh = sh.div(sh.sum(1), axis=0); print("\n[중국 논문 중 전원 신규 팀 비중]\n", sh.loc[YSEL].round(3).to_string())
print("\n판정: 중국 단독의 성장 배율이 '기존 저자 포함' 팀에서도 다른 유형보다 크면 신규 유입만으로는 설명되지 않음.")

# =============== D3 ===============
sec("D3. 중국 논문 국제공저율 변화: (신규 비중 3구간 x 팀 규모 5구간) 층 내/구성 분해")
nb = np.where(dc.sr.values == 0, 0, np.where(dc.sr.values < 0.5, 1, 2)); tb = np.digitize(dc.n_auth.values, SPEC["team_bins"]); strat = nb*5 + tb; S = 15
yr = dc.year.values; yv = dc.y.values.astype(float); ncn = len(dc)
def decomp(w, y0, y1):
    out = []
    for t in (y0, y1):
        m = (yr == t); n = np.bincount(strat[m], weights=w[m], minlength=S); k = np.bincount(strat[m], weights=(w*yv)[m], minlength=S); out.append((n, k))
    (n0, k0), (n1, k1) = out; ok = (n0 > 0) & (n1 > 0)
    r0, r1 = k0[ok]/n0[ok], k1[ok]/n1[ok]; w0, w1 = n0[ok]/n0[ok].sum(), n1[ok]/n1[ok].sum()
    within = (((w0+w1)/2)*(r1-r0)).sum(); comp = (((r0+r1)/2)*(w1-w0)).sum(); tot = (w1*r1).sum()-(w0*r0).sum()
    return tot, within, comp, (n0[ok].sum()/n0.sum(), n1[ok].sum()/n1.sum())
rows = []
for y0, y1 in SPEC["year_pairs"]:
    base = decomp(np.ones(ncn), y0, y1); bs = np.array([decomp(rng.poisson(1.0, ncn).astype(float), y0, y1)[:3] for _ in range(B)])
    r = dict(pair=f"{y0}->{y1}", total=base[0], within=base[1], composition=base[2], cover0=base[3][0], cover1=base[3][1], n0=int((yr == y0).sum()), n1=int((yr == y1).sum()))
    for i, nm in enumerate(["total", "within", "composition"]): r[nm+"_lo"], r[nm+"_hi"] = np.percentile(bs[:, i], 2.5), np.percentile(bs[:, i], 97.5)
    rows.append(r)
C3 = pd.DataFrame(rows); save("novelty_team_decomp", C3); print(C3.round(4).to_string(index=False))
dc["nov_bin"] = pd.Series(nb, index=dc.index).map({0: "신규 0%", 1: "신규 <50%", 2: "신규 >=50%"})
t3 = dc.groupby(["year", "nov_bin"]).agg(n=("y", "size"), intl_rate=("y", "mean")).unstack(); save("cn_rate_by_novelty", t3, True)
print("\n[중국 논문: 신규 비중 구간별 건수와 국제공저율]\n", t3.loc[YSEL].round(3).to_string())
print("\n판정: 층 내 항 구간이 0 미만이면 신규 비중과 팀 규모를 고정해도 하락. 구성 항 구간이 0 미만이면 신규 진입자 증가가 하락에 기여. cover는 양년 공통 층 질량 비율.")

# =============== D4 ===============
sec("D4. 기존 중국 소속 저자 중 최근 5년 국제공저 경험자의 당해 연도 국내 단독 전환")
ay = U.groupby(["name_norm", "year"]).agg(any_intl=("y", "max"), any_cn_paper=("cn", "max"), cn_auth=("cn_auth", "max")).reset_index()
ay["first_year"] = ay.name_norm.map(first); intl_ny = ay[ay.any_intl == 1][["name_norm", "year"]]
rows = []
for t in [2015, 2018, 2020, 2022, 2025]:
    prior = set(intl_ny[(intl_ny.year >= t-SPEC["intl_window"]) & (intl_ny.year <= t-1)].name_norm)
    act = ay[(ay.year == t) & ay.any_cn_paper.astype(bool) & ay.cn_auth.astype(bool) & (ay.first_year <= t-SPEC["est_gap"])].copy(); act["prior_intl"] = act.name_norm.isin(prior)
    for pr in [True, False]:
        x = act[act.prior_intl == pr]; rows.append(dict(year=t, prior_intl_experience=pr, n_authors=len(x), share_domestic_only_this_year=(x.any_intl == 0).mean() if len(x) else np.nan))
D4 = pd.DataFrame(rows); save("prior_intl_to_domestic", D4); print(D4.round(3).to_string(index=False))
print("\n해석: prior_intl_experience=True 집단의 '국내 단독 전환' 비율이 연도에 따라 커지면 국제공저 경험이 있던 기존 저자가 국내 공저로 돌아선 것. 서술 지표이며 구간 미제공.")

meta = dict(at=now(), quick=QUICK, B=B, posthoc_sha=h5, y0=pl["sha256"], y2=y2["sha256"], y3=y3["sha256"], y4=y4["sha256"], s7=P7["sha256"], s8v2=P8["sha256"], tables=saved, outputs={f.name: sha_f(f) for f in sorted(OUT.glob("s5_*.csv"))})
(OUT/f"Y5_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
if not QUICK:
    with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f:
        f.write(f"- {now()} | Y5 사후 분석(중국 단독 논문 급증과 신규 저자 유입: 유형별 신규 비중, 성장 배율, 신규 비중x팀 규모 층 분해, 국제공저 경험자의 국내 전환), 명세 해시 {h5[:12]}, B={B}. Y-0·Y2·Y3·Y4 결과 열람 뒤 설계 | 14_Y_sens4 | 하락 해석 보완\n")
    if COMMIT:
        t = f"Y-sens4-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
        if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
        else:
            print("add", git("add", "--", "paper1/14_Y_sens4", "paper1/y5_newauthor.py", "paper1/10_Y_advanced/CHANGELOG_Y.md").returncode)
            r = git("commit", "-m", "Y5 post-hoc (China-only paper surge and new-author inflow)"); print("commit", r.returncode, (r.stdout + r.stderr)[:120])
            r = git("tag", "-a", t, "-m", "Y5 post-hoc"); print("tag", r.returncode, r.stderr.strip())
print("\n저장:", saved)
