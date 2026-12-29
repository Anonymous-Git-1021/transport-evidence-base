# -*- coding: utf-8 -*-
# Y9. 사후 분석(계획 밖): Y8 G2 게재량 항의 내생성 점검(중국 단독을 뺀 게재량 기준 재분해)
# 사용: python3 y9_endog.py quick | python3 y9_endog.py
import sys, json, hashlib, warnings, subprocess
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
QUICK = "quick" in sys.argv[1:]
COMMIT = True
ROOT = Path.home() / "Research/project"
DATA, S0, S1, S7, S8 = ROOT/"analysis_data/final", ROOT/"paper1/00_S0", ROOT/"paper1/01_S1", ROOT/"paper1/07_S7", ROOT/"paper1/08_S8"
Y = ROOT/"paper1/10_Y_advanced"
PREV = {"Y2": ROOT/"paper1/11_Y_sens/Y2_POSTHOC_SPEC.json", "Y3": ROOT/"paper1/12_Y_sens2/Y3_POSTHOC_SPEC.json", "Y4": ROOT/"paper1/13_Y_sens3/Y4_POSTHOC_SPEC.json", "Y5": ROOT/"paper1/14_Y_sens4/Y5_POSTHOC_SPEC.json", "Y6": ROOT/"paper1/15_Y_sens5/Y6_POSTHOC_SPEC.json", "Y7": ROOT/"paper1/16_Y_sens6/Y7_POSTHOC_SPEC.json", "Y8": ROOT/"paper1/17_Y_sens7/Y8_POSTHOC_SPEC.json"}
OUT = ROOT/"paper1/18_Y_sens8"; OUT.mkdir(parents=True, exist_ok=True)
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)

SPEC = dict(version=1, seed=2026, B=200,
    status="사후 분석(계획 밖, Y8 결과 열람 뒤 설계). Y-0, Y2~Y8, S7, S8 v2 불변.",
    sample="Y8과 동일: 소속 국가 1개 이상 확인, 저자 2인 이상 논문(2007~). 저널은 venue_short.",
    main_pair=[2020, 2025], year_pairs=[[2015, 2020], [2020, 2025], [2022, 2025]],
    leave_out=[["T-ITS", "T-TE", "TRR"], ["T-ITS", "T-TE", "TR-D", "TR-E", "TRR"]],
    bases=["nonsolo", "noncn"],
    parts=["H1 기준 R(nonsolo: 저널 총 게재량 - 중국 단독, noncn: 중국 비참여 논문)으로 중국 단독 건수 C = q x R 분해(R 변화 / q 변화 / 진입·퇴출, 중간점 정확 분해), Poisson 부트스트랩",
           "H2 Y8과 같은 상위 3·5개 저널 제외 집합(하드코딩)에서 H1 재계산",
           "H3 저널별 R, q, 항 기여 표(nonsolo)"],
    decision_rules=["U1: main_pair에서 nonsolo, noncn 두 기준 모두 q(강도) 효과 몫의 구간 하한이 0.5 초과이면 '증가의 다수는 중국 단독 논문의 상대적 강도 상승이며 저널의 다른 게재량 증가가 아님'",
                    "U2: nonsolo 기준에서 상위 3·5개 저널 제외 후에도 main_pair q 효과 몫 구간 하한이 0.5 초과이면 'U1이 소수 저널 때문이 아님'"],
    interpretation="서술적 분해이며 인과 아님. q = 중국 단독 건수 / 다른 게재량. nonsolo의 R에는 중국 참여 공저 논문이 남아 있어 완전한 외생이 아니며 noncn이 가장 엄격한 기준. 34개 저널 코퍼스, 게재량은 표본 내 편수.")
B = 30 if QUICK else SPEC["B"]

pl = json.loads((Y/"Y_0_PLAN.json").read_text(encoding="utf-8")); assert pl["sha256"] == spec_hash(pl), "Y-0 해시 불일치"
prev = {}
for k, p in PREV.items():
    prev[k] = json.loads(p.read_text(encoding="utf-8")); assert prev[k]["sha256"] == spec_hash(prev[k]), f"{k} 해시 불일치"
P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
assert P7["sha256"] == spec_hash(P7) and P8["sha256"] == spec_hash(P8), "S7/S8 해시 불일치"
h9 = spec_hash(SPEC); p9 = OUT/"Y9_POSTHOC_SPEC.json"
print("검증 통과 Y-0 %s | %s | 사후 명세 %s | QUICK=%s B=%d" % (pl["sha256"][:12], " ".join(f"{k} {v['sha256'][:12]}" for k, v in prev.items()), h9[:12], QUICK, B))
if not QUICK:
    if p9.exists():
        if json.loads(p9.read_text(encoding="utf-8"))["sha256"] != h9: raise SystemExit("사후 명세가 동결된 값과 다릅니다(변경 금지)")
    else:
        p9.write_text(json.dumps(dict(SPEC, created=now(), sha256=h9, refs={"Y0": pl["sha256"], **{k: v["sha256"] for k, v in prev.items()}, "S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8"); print("사후 명세 동결 파일 기록:", p9.name)
rng = np.random.default_rng(SPEC["seed"]); saved = {}
def save(name, df): df.to_csv(OUT/f"s9_{name}{'_QUICK' if QUICK else ''}.csv", index=False, encoding="utf-8-sig"); saved[name] = len(df)

# ---------- 데이터(Y8과 동일 규칙) ----------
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
d = PM[(PM.nc >= 1) & (PM.n_auth >= 2)].copy(); d["venue"] = d.venue.astype(str)
cn = set(PC[PC.c == "CN"].pid); d["cn"] = d.index.isin(cn)
d["type"] = np.where(~d["cn"], "비중국", np.where(d["nc"] == 1, "CN 단독", "CN 공저"))
codes, uniq = pd.factorize(d["venue"]); J = len(uniq); yr = d["year"].values; solo = (d["type"] == "CN 단독").values; cnm = d["cn"].values
print(f"논문 {len(d):,} | 중국 참여 {int(cnm.sum()):,} | CN 단독 {int(solo.sum()):,} | 저널 {J}")
assert len(d) == 75739 and int(solo.sum()) == 11353, "Y8 표본과 다릅니다(75,739 / 11,353)"
y0m, y1m = SPEC["main_pair"]; pk = f"{y0m}->{y1m}"; one = np.ones(len(d))

# ---------- 분해 ----------
def cnt(w, t):
    m = yr == t; N = np.bincount(codes[m], weights=w[m], minlength=J)
    ms = m & solo; C = np.bincount(codes[ms], weights=w[ms], minlength=J)
    mo = m & ~cnm; M = np.bincount(codes[mo], weights=w[mo], minlength=J)
    return N, C, M
def dec(w, a, b, mode):
    N0, C0, M0 = cnt(w, a); N1, C1, M1 = cnt(w, b)
    R0, R1 = (N0-C0, N1-C1) if mode == "nonsolo" else (M0, M1)
    ok = (R0 > 0) & (R1 > 0); q0 = np.where(ok, C0/np.maximum(R0, 1e-12), 0.0); q1 = np.where(ok, C1/np.maximum(R1, 1e-12), 0.0)
    vol = np.where(ok, (R1-R0)*(q0+q1)/2, 0.0); inten = np.where(ok, (q1-q0)*(R0+R1)/2, 0.0); ent = np.where(ok, 0.0, C1-C0)
    return (C1-C0).sum(), vol.sum(), inten.sum(), ent.sum(), (vol, inten, ent, R0, R1, q0, q1, C0, C1)

sec("H3. 저널별 R, q, 항 기여(nonsolo, main_pair)")
dl, vs, ins, es, det = dec(one, y0m, y1m, "nonsolo"); assert abs(vs+ins+es-dl) < 1e-6, "항등식 불일치"
vol, inten, ent, R0, R1, q0, q1, C0, C1 = det
H3 = pd.DataFrame(dict(venue=uniq, C0=C0, C1=C1, R0=R0, R1=R1, R_ratio=np.where(R0 > 0, R1/np.maximum(R0, 1), np.nan), q0=np.where(R0 > 0, q0, np.nan), q1=np.where(R1 > 0, q1, np.nan), vol_term=vol, intensity_term=inten, entry_exit=ent, delta=C1-C0)).sort_values("delta", ascending=False).reset_index(drop=True)
save("journal_R_q", H3); print(H3.round(3).head(14).to_string(index=False)); print(f"\n{pk} nonsolo: 증가 {dl:.0f} = R 변화 {vs:.1f} + q 변화 {ins:.1f} + 진입·퇴출 {es:.1f}")

sec("H1·H2. 기준 R별 분해(전체 / 상위 3 제외 / 상위 5 제외)")
sets = [("full", None)] + [(f"k{len(s)}", s) for s in SPEC["leave_out"]]
rows = []
for mode in SPEC["bases"]:
    for nm, dset in sets:
        keep = one.copy() if dset is None else (~d["venue"].isin(dset)).values.astype(float)
        for a, b in SPEC["year_pairs"]:
            base = dec(keep, a, b, mode)[:4]; bs = np.array([dec(keep*rng.poisson(1.0, len(d)).astype(float), a, b, mode)[:4] for _ in range(B)])
            r = dict(basis=mode, set=nm, pair=f"{a}->{b}", delta=base[0])
            for i, c in enumerate(["R_vol", "q_intensity", "entry_exit"], start=1):
                fr = bs[:, i]/bs[:, 0]; r[c] = base[i]; r[c+"_frac"] = base[i]/base[0]; r[c+"_frac_lo"], r[c+"_frac_hi"] = np.percentile(fr, 2.5), np.percentile(fr, 97.5)
            rows.append(r)
H1 = pd.DataFrame(rows); save("decomp_by_basis", H1); print(H1.drop(columns=["R_vol", "q_intensity", "entry_exit"]).round(3).to_string(index=False))
print("\n[참고] Y8 G2(총 게재량 N 기준) 2020->2025: 게재량 0.405 [0.378, 0.437], 저널 내 비중 0.573 [0.543, 0.600], 진입 0.022")

sec("사전 규칙 판정(코드 계산)")
mm = H1[(H1.pair == pk) & (H1.set == "full")].set_index("basis")
u1 = bool((mm.q_intensity_frac_lo > 0.5).all())
print("U1 " + ", ".join(f"{k}: q 효과 몫 {r.q_intensity_frac:.3f} [{r.q_intensity_frac_lo:.3f}, {r.q_intensity_frac_hi:.3f}] (R 변화 {r.R_vol_frac:.3f})" for k, r in mm.iterrows()) + f" -> {'충족' if u1 else '미충족'}")
lo = H1[(H1.pair == pk) & (H1.basis == "nonsolo") & (H1.set != "full")]; u2 = bool((lo.q_intensity_frac_lo > 0.5).all())
print("U2 " + ", ".join(f"{r.set}: {r.q_intensity_frac:.3f} [{r.q_intensity_frac_lo:.3f}, {r.q_intensity_frac_hi:.3f}]" for r in lo.itertuples()) + f" -> {'충족' if u2 else '미충족'}")

meta = dict(at=now(), quick=QUICK, B=B, posthoc_sha=h9, refs={"y0": pl["sha256"], **{k.lower(): v["sha256"] for k, v in prev.items()}, "s7": P7["sha256"], "s8v2": P8["sha256"]}, tables=saved, outputs={f.name: sha_f(f) for f in sorted(OUT.glob("s9_*.csv"))})
(OUT/f"Y9_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
if not QUICK:
    with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f:
        f.write(f"- {now()} | Y9 사후 분석(Y8 G2 게재량 항 내생성 점검: 중국 단독을 뺀 게재량 기준 재분해, 상위 저널 제외), 명세 해시 {h9[:12]}, B={B}. Y8 결과 열람 뒤 설계 | 18_Y_sens8 | 게재량 효과 내생성\n")
    if COMMIT:
        t = f"Y-sens8-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
        if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
        else:
            print("add", git("add", "--", "paper1/18_Y_sens8", "paper1/y9_endog.py", "paper1/10_Y_advanced/CHANGELOG_Y.md").returncode)
            r = git("commit", "-m", "Y9 post-hoc (endogeneity check of volume term, non-China-solo base)"); print("commit", r.returncode, (r.stdout + r.stderr)[:120])
            r = git("tag", "-a", t, "-m", "Y9 post-hoc"); print("tag", r.returncode, r.stderr.strip())
print("\n저장:", saved)
