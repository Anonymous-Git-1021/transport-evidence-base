# -*- coding: utf-8 -*-
# Y4. 사후 분해(계획 밖): 중국 참여 논문의 국제공저율 하락을 구성/행태로 분해
# 사용: python3 y4_decompose.py quick | python3 y4_decompose.py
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
Y = ROOT/"paper1/10_Y_advanced"; SENS = ROOT/"paper1/11_Y_sens"; SENS2 = ROOT/"paper1/12_Y_sens2"; OUT = ROOT/"paper1/13_Y_sens3"; OUT.mkdir(parents=True, exist_ok=True)
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)

SPEC = dict(version=1, seed=2026,
    status="사후 분해(계획 밖, Y-0·Y2·Y3 결과 열람 뒤 설계). Y-0 31e78a1de3d0, Y2 2b7e40cd42db, Y3 f4a7200954e9, S7 2a7a1091d7b4, S8 v2 9f59a75d7c63 불변.",
    parts=["C1 중국 참여 논문 3유형(CN 단독, CN+US, CN+기타) 연도별 비중·건수",
           "C2 파트너별 중국 논문당 공저율, 홍콩·마카오 제외 엄격 국제공저율",
           "C3 중국 논문 국제공저율 변화의 층(팀 규모 5구간 x 저널) 내/구성 정확 분해, Poisson 부트스트랩",
           "C4 전체 국제공저율 변화의 3항 분해(중국 참여 비중, 중국 논문 내 변화, 비중국 논문 내 변화)",
           "C5 팀 규모별 중국 논문 국제공저율 연도 추이"],
    year_pairs=[[2015, 2020], [2020, 2025], [2022, 2025]], team_bins=[2, 3, 4, 6], B=200, top_partners=8,
    sample="저자 2인 이상, 알려진 국가 1개 이상 논문(Y2·Y3와 동일). 소속 국가 main 변형.",
    decision_rules=["C3: 2020->2025에서 층 내 항의 95% 구간이 0 미만이면 '팀 규모·저널을 고정해도 중국 논문의 국제공저율이 낮아짐(행태/층 내)', 구성 항 구간이 0 미만이면 '구성 변화 기여'",
                    "C4: 중국 참여 비중 항과 중국 논문 내 항 중 절대값이 큰 쪽을 전체 변화의 주된 성분으로 서술(구간이 0을 배제하는 항만)",
                    "C2: 엄격 국제공저율(HK·MO 파트너 제외)이 CN 논문 국제공저율과 같은 방향이면 홍콩·마카오 소속 효과 단독 설명은 기각"],
    interpretation="서술적 분해이며 인과 아님. 소속 국가는 국적이 아님. 논문 독립 가정. 구성과 행태는 층 정의에 의존.")

pl = json.loads((Y/"Y_0_PLAN.json").read_text(encoding="utf-8")); assert pl["sha256"] == spec_hash(pl), "Y-0 해시 불일치"
y2 = json.loads((SENS/"Y2_POSTHOC_SPEC.json").read_text(encoding="utf-8")); assert y2["sha256"] == spec_hash(y2), "Y2 해시 불일치"
y3 = json.loads((SENS2/"Y3_POSTHOC_SPEC.json").read_text(encoding="utf-8")); assert y3["sha256"] == spec_hash(y3), "Y3 해시 불일치"
P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
assert P7["sha256"] == spec_hash(P7) and P8["sha256"] == spec_hash(P8), "S7/S8 해시 불일치"
h4 = spec_hash(SPEC); p4 = OUT/"Y4_POSTHOC_SPEC.json"
print(f"검증 통과 Y-0 {pl['sha256'][:12]} | Y2 {y2['sha256'][:12]} | Y3 {y3['sha256'][:12]} | 사후 명세 {h4[:12]} | QUICK={QUICK} B={B}")
if not QUICK:
    if p4.exists():
        if json.loads(p4.read_text(encoding="utf-8"))["sha256"] != h4: raise SystemExit("사후 명세가 동결된 값과 다릅니다(변경 금지)")
    else:
        p4.write_text(json.dumps(dict(SPEC, created=now(), sha256=h4, refs={"Y0": pl["sha256"], "Y2": y2["sha256"], "Y3": y3["sha256"], "S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8"); print("사후 명세 동결 파일 기록:", p4.name)

rng = np.random.default_rng(SPEC["seed"]); saved = {}
def save(name, df, idx=False): df.to_csv(OUT/f"s4_{name}{'_QUICK' if QUICK else ''}.csv", index=idx, encoding="utf-8-sig"); saved[name] = len(df)

# ---------- 데이터(y3_posthoc.py와 동일 규칙) ----------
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
d["type"] = np.where(~d.cn, "비중국", np.where(d.nc == 1, "CN 단독", np.where(d.us, "CN+US", "CN+기타")))
print(f"논문 {len(d):,} | 중국 참여 {int(d.cn.sum()):,} | 전체 국제공저율 {d.y.mean():.3f} | 중국 논문 {d[d.cn].y.mean():.3f}")
YRS = list(range(2007, 2026)); dc = d[d.cn].copy()

# =============== C1 ===============
sec("C1. 중국 참여 논문의 3유형: 연도별 비중과 건수")
c1 = dc.groupby(["year", "type"]).size().unstack(fill_value=0).reindex(YRS, fill_value=0)[["CN 단독", "CN+US", "CN+기타"]]
c1["n"] = c1.sum(1)
for t in ["CN 단독", "CN+US", "CN+기타"]: c1[f"share_{t}"] = c1[t]/c1.n
save("cn_types_yearly", c1, True); print(c1.round(3).T.to_string())
g = c1.loc[[2015, 2020, 2022, 2025], ["CN 단독", "CN+US", "CN+기타", "n"]]; print("\n[건수 성장 배율 2020->2025]\n", (c1.loc[2025, ["CN 단독", "CN+US", "CN+기타", "n"]]/c1.loc[2020, ["CN 단독", "CN+US", "CN+기타", "n"]]).round(2).to_string())
print("\n해석 규칙: 중국 논문의 국제공저율 = 1 - CN 단독 비중. 건수 배율이 유형별로 다르면 하락은 CN 단독 논문의 상대적 증가임.")

# =============== C2 ===============
sec("C2. 파트너별 중국 논문당 공저율, 홍콩·마카오 제외 엄격 국제공저율")
P = PC[PC.pid.isin(dc.index) & (PC.c != "CN")].merge(dc[["year"]], left_on="pid", right_index=True)
ny = dc.groupby("year").size().reindex(YRS)
cnt = P.groupby(["year", "c"]).size().unstack(fill_value=0).reindex(YRS, fill_value=0)
top = list(cnt.loc[2025].sort_values(ascending=False).head(SPEC["top_partners"]).index)
rate = cnt[top].div(ny, axis=0); rate["any_partner"] = dc.groupby("year").y.mean().reindex(YRS)
strict = P[~P.c.isin(["HK", "MO"])].groupby("year").pid.nunique().reindex(YRS, fill_value=0)/ny; rate["strict_no_HK_MO"] = strict
save("cn_partner_rates", rate, True); print("[중국 논문 중 파트너 포함 비율]\n", rate.round(3).T.to_string())
print("\n판정: 엄격 국제공저율이 any_partner와 같은 방향(하락)이면 홍콩·마카오 효과만으로는 설명되지 않음.")

# =============== C3 층 내/구성 분해 ===============
sec("C3. 중국 논문 국제공저율 변화의 층(팀 규모 x 저널) 내/구성 분해")
tb = np.digitize(dc.n_auth.values, SPEC["team_bins"]); vc = pd.factorize(dc.venue)[0]; nv = vc.max()+1
strat = tb*nv + vc; S = int(strat.max())+1; yr = dc.year.values; yv = dc.y.values.astype(float); ncn = len(dc)
def decomp(w, y0, y1):
    out = []
    for t in (y0, y1):
        m = (yr == t); n = np.bincount(strat[m], weights=w[m], minlength=S); k = np.bincount(strat[m], weights=(w*yv)[m], minlength=S); out.append((n, k))
    (n0, k0), (n1, k1) = out; ok = (n0 > 0) & (n1 > 0)
    if ok.sum() == 0: return None
    r0, r1 = k0[ok]/n0[ok], k1[ok]/n1[ok]; w0, w1 = n0[ok]/n0[ok].sum(), n1[ok]/n1[ok].sum()
    within = (((w0+w1)/2)*(r1-r0)).sum(); comp = (((r0+r1)/2)*(w1-w0)).sum(); tot = (w1*r1).sum()-(w0*r0).sum()
    cov = (n0[ok].sum()/n0.sum(), n1[ok].sum()/n1.sum()); return tot, within, comp, cov
rows = []
for y0, y1 in SPEC["year_pairs"]:
    base = decomp(np.ones(ncn), y0, y1); bs = np.array([decomp(rng.poisson(1.0, ncn).astype(float), y0, y1)[:3] for _ in range(B)])
    r = dict(pair=f"{y0}->{y1}", total=base[0], within=base[1], composition=base[2], cover0=base[3][0], cover1=base[3][1], n0=int((yr == y0).sum()), n1=int((yr == y1).sum()))
    for i, nm in enumerate(["total", "within", "composition"]): r[nm+"_lo"], r[nm+"_hi"] = np.percentile(bs[:, i], 2.5), np.percentile(bs[:, i], 97.5)
    rows.append(r)
C3 = pd.DataFrame(rows); save("cn_stratified_decomp", C3); print(C3.round(4).to_string(index=False))
print("\n판정: 층 내 항 구간이 0 미만이면 팀 규모·저널을 고정해도 하락(행태/층 내). 구성 항은 팀 규모·저널 구성 변화의 기여. cover는 양년 공통 층이 차지하는 질량 비율.")

# =============== C4 전체 3항 분해 ===============
sec("C4. 전체 국제공저율 변화의 3항 분해: 중국 참여 비중 / 중국 논문 내 / 비중국 논문 내")
yd = d.year.values; yy = d.y.values.astype(float); cc = d.cn.values; nd = len(d)
def three(w, y0, y1):
    st = []
    for t in (y0, y1):
        m = yd == t; N = w[m].sum(); Nc = w[m & cc].sum(); kc = (w*yy)[m & cc].sum(); kn = (w*yy)[m & ~cc].sum()
        st.append((Nc/N, kc/Nc, kn/(N-Nc), (kc+kn)/N))
    (s0, rc0, rn0, o0), (s1, rc1, rn1, o1) = st; sb, rcb, rnb = (s0+s1)/2, (rc0+rc1)/2, (rn0+rn1)/2
    return o1-o0, (s1-s0)*(rcb-rnb), sb*(rc1-rc0), (1-sb)*(rn1-rn0)
rows = []
for y0, y1 in SPEC["year_pairs"]:
    base = three(np.ones(nd), y0, y1); bs = np.array([three(rng.poisson(1.0, nd).astype(float), y0, y1) for _ in range(B)])
    r = dict(pair=f"{y0}->{y1}", total=base[0], cn_share_term=base[1], cn_papers_within=base[2], noncn_papers_within=base[3], check=base[0]-sum(base[1:]))
    for i, nm in enumerate(["total", "cn_share_term", "cn_papers_within", "noncn_papers_within"]): r[nm+"_lo"], r[nm+"_hi"] = np.percentile(bs[:, i], 2.5), np.percentile(bs[:, i], 97.5)
    rows.append(r)
C4 = pd.DataFrame(rows); save("overall_three_term", C4); print(C4.round(4).to_string(index=False))
print("\n항등식 확인(check는 0에 가까워야 함). 중국 참여 비중 항: 중국 논문(국제공저율 높음)이 늘수록 +, 중국 논문 내 항: 중국 논문의 국제공저율 변화.")

# =============== C5 ===============
sec("C5. 팀 규모별 중국 논문 국제공저율")
dc["team"] = pd.cut(dc.n_auth, [1, 2, 3, 5, 100], labels=["2인", "3인", "4~5인", "6인+"])
c5 = dc.groupby(["year", "team"]).agg(n=("y", "size"), rate=("y", "mean")).unstack()
save("cn_team_rates", c5, True); print(c5.loc[[2015, 2018, 2020, 2022, 2025]].round(3).to_string())
t2 = dc.groupby(["year", "team"]).size().unstack(); print("\n[팀 규모 구성 비중]\n", t2.div(t2.sum(1), axis=0).loc[[2015, 2020, 2025]].round(3).to_string())

meta = dict(at=now(), quick=QUICK, B=B, posthoc_sha=h4, y0=pl["sha256"], y2=y2["sha256"], y3=y3["sha256"], s7=P7["sha256"], s8v2=P8["sha256"], tables=saved, outputs={f.name: sha_f(f) for f in sorted(OUT.glob("s4_*.csv"))})
(OUT/f"Y4_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
if not QUICK:
    with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f:
        f.write(f"- {now()} | Y4 사후 분해(중국 논문 3유형, 파트너별 공저율, 층 내/구성 분해, 전체 3항 분해), 명세 해시 {h4[:12]}, B={B}. Y-0·Y2·Y3 결과 열람 뒤 설계한 계획 밖 분석 | 13_Y_sens3 | 하락 해석 보완\n")
    if COMMIT:
        t = f"Y-sens3-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
        if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
        else:
            print("add", git("add", "--", "paper1/13_Y_sens3", "paper1/y4_decompose.py", "paper1/10_Y_advanced/CHANGELOG_Y.md").returncode)
            r = git("commit", "-m", "Y4 post-hoc decomposition (China-paper intl-collab decline)"); print("commit", r.returncode, (r.stdout + r.stderr)[:120])
            r = git("tag", "-a", t, "-m", "Y4 post-hoc decomposition"); print("tag", r.returncode, r.stderr.strip())
print("\n저장:", saved)
