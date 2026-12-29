# -*- coding: utf-8 -*-
# Y12. 사후 보완(계획 밖): M1 검정력 곡선 후처리, M2 저널 층화 클러스터 부트스트랩, M3 leave-one-venue-out (변화점 안정성)
# 사용: python3 y12_a.py quick | python3 y12_a.py
import sys, json, hashlib, warnings, subprocess
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
QUICK = "quick" in sys.argv[1:]; COMMIT = True
ROOT = Path.home() / "Research/Minnesota_Transport"; P1 = ROOT/"paper1"
S5, S7, S8 = P1/"05_S5", P1/"07_S7", P1/"08_S8"; Y = P1/"10_Y_advanced"; Y11D = P1/"20_Y_sens10"
OUT = P1/"21_Y_sens11"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(P1)); import s5_lib as L
PREV = {"Y2": "11_Y_sens/Y2", "Y3": "12_Y_sens2/Y3", "Y4": "13_Y_sens3/Y4", "Y5": "14_Y_sens4/Y5", "Y6": "15_Y_sens5/Y6", "Y7": "16_Y_sens6/Y7",
        "Y8": "17_Y_sens7/Y8", "Y9": "18_Y_sens8/Y9", "Y10": "19_Y_sens9/Y10", "Y11": "20_Y_sens10/Y11"}
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)

SPEC = dict(version=1, seed=2026, B_boot=200,
    status="사후 보완(계획 밖, Y11 결과 열람 뒤 설계). Y-0, Y2~Y11, S5, S7, S8 v2 불변.",
    inputs=["20_Y_sens10/s11_power_grid.csv (Y11_meta.json의 해시와 대조)"],
    power_post={"late_t": [2016, 2020, 2023], "early_t": [2008, 2012], "delta_min_window": 0.5, "level": 0.8, "drop_flag": 0.2},
    bootstrap="저널 층화 복원추출: 고정 저널과 비고정 저널을 각각 같은 수만큼 복원추출, s5_lib 탐지(c_primary, 동결 phi) 반복, 표본 all/fixed14/within",
    loo="저널 1개씩 제거(표본 fixed14는 고정 저널을 제거할 때만), 같은 탐지 재실행",
    expected_breaks={"all": [2012, 2020], "fixed14": [2008, 2015, 2020], "within": [2009, 2015, 2020]},
    near_window=1,
    decision_rules=["BS1: 세 표본 모두에서 2020 +-1년 변화점 회수율 >= 0.9이면 '2020 부근 변화점은 저널 구성 표집에 견고'. 하나라도 < 0.9이면 해당 표본을 명시",
                    "LOO1: all 표본에서 저널 1개를 빼도 2020 +-1년 변화점이 모두 유지되면 '단일 저널 의존 아님'. 사라지는 저널이 있으면 목록 보고",
                    "PW2: 후반 t*(2016, 2020, 2023)와 delta >= 0.5 칸의 최소 검정력을 기저x표본별로 보고(판정 규칙 없음, 서술용)"],
    interpretation="서술적이며 인과 아님. 변화점 안정성은 체제 전환의 증거가 아님(S5 N2 불통과 유지). 저널 34개(고정 14개) 표집이라 거친 변동만 반영. 지속 최소 delta와 후반/초반 요약은 y11 출력의 후처리.")
B = 20 if QUICK else SPEC["B_boot"]

pl = json.loads((Y/"Y_0_PLAN.json").read_text(encoding="utf-8")); assert pl["sha256"] == spec_hash(pl), "Y-0 해시 불일치"
prev = {}
for k, p in PREV.items():
    f = P1/f"{p}_POSTHOC_SPEC.json"; prev[k] = json.loads(f.read_text(encoding="utf-8")); assert prev[k]["sha256"] == spec_hash(prev[k]), f"{k} 해시 불일치"
P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
assert P7["sha256"] == spec_hash(P7) and P8["sha256"] == spec_hash(P8), "S7/S8 해시 불일치"
s5 = json.loads((S5/"S5_0_PREREG.json").read_text(encoding="utf-8")); core = {k: v for k, v in s5.items() if k not in ("created", "sha256", "reference_hashes_at_freeze")}
assert sha_b(json.dumps(core, sort_keys=True, ensure_ascii=False).encode()) == s5["sha256"], "S5 동결 해시 불일치"
for f, h in s5.get("reference_hashes_at_freeze", {}).items():
    if not (ROOT/f).exists() or sha_f(ROOT/f) != h: print("⚠ S5 참조 파일 해시가 동결 시점과 다름:", f)
h12 = spec_hash(SPEC); p12 = OUT/"Y12_POSTHOC_SPEC.json"
print("검증 통과 Y-0 %s | %s | S5 %s | 사후 명세 %s | QUICK=%s B=%d" % (pl["sha256"][:12], " ".join(f"{k} {v['sha256'][:8]}" for k, v in prev.items()), s5["sha256"][:12], h12[:12], QUICK, B))
if not QUICK:
    if p12.exists():
        if json.loads(p12.read_text(encoding="utf-8"))["sha256"] != h12: raise SystemExit("사후 명세가 동결된 값과 다릅니다(변경 금지)")
    else:
        p12.write_text(json.dumps(dict(SPEC, created=now(), sha256=h12, refs={"Y0": pl["sha256"], **{k: v["sha256"] for k, v in prev.items()}, "S5": s5["sha256"], "S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8"); print("사후 명세 동결 파일 기록:", p12.name)
rng = np.random.default_rng(SPEC["seed"]); saved = {}
def save(name, df, idx=False): df.to_csv(OUT/f"s12_{name}{'_QUICK' if QUICK else ''}.csv", index=idx, encoding="utf-8-sig"); saved[name] = len(df)
LV, DROP, DMIN = SPEC["power_post"]["level"], SPEC["power_post"]["drop_flag"], SPEC["power_post"]["delta_min_window"]
LATE, EARLY, W = SPEC["power_post"]["late_t"], SPEC["power_post"]["early_t"], SPEC["near_window"]
near = lambda brs, y: any(abs(b - y) <= W for b in brs)

# ============ M1. 검정력 곡선 후처리 ============
sec("M1. 검정력 곡선 후처리 (y11 s11_power_grid.csv)")
meta11 = json.loads((Y11D/"Y11_meta.json").read_text(encoding="utf-8")); pg = Y11D/"s11_power_grid.csv"
assert meta11["outputs"]["s11_power_grid.csv"] == sha_f(pg), "s11_power_grid.csv 해시가 Y11_meta.json과 다릅니다"
PW = pd.read_csv(pg, encoding="utf-8-sig"); PW = PW[(PW.delta > 0) & PW.power.notna()].copy()
rows = []
for (bl, s, ts), g in PW.groupby(["baseline", "sample", "t_star"]):
    g = g.sort_values("delta"); d, p = g.delta.values, g.power.values
    first = d[p >= LV][0] if (p >= LV).any() else np.nan; sus = np.nan
    for i in range(len(d)):
        if (p[i:] >= LV).all(): sus = d[i]; break
    drop = float((np.maximum.accumulate(p) - p).max())
    rows.append(dict(baseline=bl, sample=s, t_star=int(ts), first_reach=first, sustained=sus, max_drop=drop, nonmono=bool(drop >= DROP),
                     power_by_delta=" / ".join(f"{x:.2f}" for x in p), hit_by_delta=" / ".join(f"{x:.2f}" for x in g.hit_near_tstar.values)))
M1 = pd.DataFrame(rows); save("delta_sustained", M1)
print("[지속 최소 delta(sustained)와 최초 도달(first_reach), NaN = 격자 안에서 미달]")
print(M1.pivot_table(index=["baseline", "sample"], columns="t_star", values="sustained", dropna=False).to_string())
print("\n[비단조 칸(검정력이 이전 최고값보다 %.1f 이상 하락)]" % DROP); print(M1[M1.nonmono][["baseline", "sample", "t_star", "power_by_delta", "hit_by_delta"]].to_string(index=False))
w = []
for (bl, s), g in PW.groupby(["baseline", "sample"]):
    for nm, tl in [("late", LATE), ("early", EARLY)]:
        x = g[g.t_star.isin(tl) & (g.delta >= DMIN)]
        w.append(dict(baseline=bl, sample=s, window=nm, t_star=",".join(map(str, tl)), n_cells=len(x), min_power=x.power.min(), frac_ge_08=float((x.power >= LV).mean())))
M1w = pd.DataFrame(w); save("power_windows", M1w); print("\n[delta >= %.1f 칸의 후반/초반 t* 요약]\n" % DMIN, M1w.round(3).to_string(index=False))

# ============ M2·M3. 변화점 안정성 ============
cnt, venues, topics, fixed_v = L.load_counts(); T, V, K = cnt.shape; YEARS = np.asarray(L.YEARS); assert len(venues) == V
SAM = s5["samples"]; D = s5["detection"]; PHI = {k: v["phi"] for k, v in D["phi"].items()}; C0, KMAX, MINLEN = D["c_primary"], D["k_max"], D["min_len"]
pen = lambda s: C0*PHI[s]*(K-1)*np.log(T); EXP = SPEC["expected_breaks"]
fv = np.asarray(fixed_v)
if fv.dtype == bool and fv.shape == (V,): fmask = fv.copy(); mk = lambda m: m
elif np.issubdtype(fv.dtype, np.integer): fmask = np.zeros(V, bool); fmask[fv] = True; mk = lambda m: np.where(m)[0]
else: raise SystemExit(f"fixed_v 형식을 처리할 수 없습니다: dtype={fv.dtype}, shape={fv.shape}, 예시={fv[:3]}  (이 줄을 알려 주세요)")
print(f"\n저널 {V}개(고정 {int(fmask.sum())}개), 연도 {YEARS[0]}~{YEARS[-1]}")
def det_b(idx, s):
    cb = cnt[:, idx, :]; wb = cb.sum((0, 2))/cb.sum(); P, n = L.sample_P(cb, mk(fmask[idx]), wb, s); return L.detect(P, n, pen(s), KMAX, MINLEN)
brs_of = lambda d: sorted(int(YEARS[x]) for x in d["br"])
OBSR = pd.read_csv(S5/"regime_nulls.csv", encoding="utf-8-sig"); ident = np.arange(V)
for s in SAM:
    d = det_b(ident, s); ref = float(OBSR[(OBSR["null"] == "N2") & (OBSR["sample"] == s)].obs_R.iloc[0])
    assert abs(d["R"] - ref) < 1e-3, f"관측 R 재현 실패({s}): {d['R']:.4f} vs {ref:.4f}"
    assert brs_of(d) == EXP[s], f"관측 변화점 불일치({s}): 계산 {brs_of(d)} 대 S5 보고 {EXP[s]} (연도 대응 규칙을 확인해야 함)"
print("관측 R·변화점 재현 OK:", {s: brs_of(det_b(ident, s)) for s in SAM})

sec("M2. 저널 층화 클러스터 부트스트랩 (B=%d)" % B)
fidx, nidx = np.where(fmask)[0], np.where(~fmask)[0]; recs = []
for b in range(B):
    idx = np.concatenate([rng.choice(fidx, len(fidx)), rng.choice(nidx, len(nidx))])
    for s in SAM:
        d = det_b(idx, s); recs.append(dict(rep=b, sample=s, k=d["k"], R=d["R"], jump=d["jump"], breaks="|".join(map(str, brs_of(d)))))
    if (b + 1) % 50 == 0: print("  rep", b + 1)
RB = pd.DataFrame(recs); save("bootstrap_reps", RB); sm = []
for s in SAM:
    g = RB[RB["sample"] == s]; BR = [[int(x) for x in z.split("|")] if z else [] for z in g.breaks]
    r = dict(sample=s, B=len(g), obs_k=len(EXP[s]), k_mode=int(g.k.mode().iloc[0]), R_q05=g.R.quantile(.05), R_med=g.R.median(), R_q95=g.R.quantile(.95),
             recall_2020_pm1=float(np.mean([near(x, 2020) for x in BR])), share_2020_exact=float(np.mean([2020 in x for x in BR])))
    for y in EXP[s]:
        if y != 2020: r[f"recall_{y}_pm1"] = float(np.mean([near(x, y) for x in BR]))
    sm.append(r)
SM = pd.DataFrame(sm); save("bootstrap_summary", SM); print(SM.round(3).to_string(index=False))

sec("M3. leave-one-venue-out")
lo = []
for v in range(V):
    idx = np.delete(np.arange(V), v)
    for s in SAM:
        if s == "fixed14" and not fmask[v]: continue
        d = det_b(idx, s); br = brs_of(d); lo.append(dict(venue=str(venues[v]), is_fixed=bool(fmask[v]), sample=s, k=d["k"], R=d["R"], breaks="|".join(map(str, br)), has_2020=near(br, 2020), same_as_obs=(br == EXP[s])))
LO = pd.DataFrame(lo); save("leave_one_venue_out", LO)
for s in SAM:
    g = LO[LO["sample"] == s]; print(f"-- {s}: 제거 {len(g)}회, 2020 유지 {int(g.has_2020.sum())}/{len(g)}, 관측과 동일 {int(g.same_as_obs.sum())}/{len(g)}")
    ch = g[~g.same_as_obs]
    if len(ch): print(ch[["venue", "is_fixed", "k", "R", "breaks", "has_2020"]].round(4).to_string(index=False))

sec("사전 규칙 판정(코드 계산)")
bs1 = bool((SM.recall_2020_pm1 >= 0.9).all()); lo1 = bool(LO[LO["sample"] == "all"].has_2020.all())
print("BS1 세 표본 2020 +-1 회수율 >= 0.9 -> %s (%s)" % ("충족" if bs1 else "미충족", ", ".join(f"{r.sample} {r.recall_2020_pm1:.3f}" for r in SM.itertuples())))
print("LOO1 all 표본 저널 1개 제거 시 2020 +-1 유지 -> %s" % ("충족" if lo1 else "미충족: " + ", ".join(LO[(LO['sample'] == 'all') & ~LO.has_2020].venue)))
print("PW2 후반 t* delta>=%.1f 최소 검정력:" % DMIN, " | ".join(f"{r.baseline}/{r.sample} {r.min_power:.2f}" for r in M1w[M1w.window == 'late'].itertuples()))

meta = dict(at=now(), quick=QUICK, B=B, posthoc_sha=h12, refs={"y0": pl["sha256"], **{k.lower(): v["sha256"] for k, v in prev.items()}, "s5": s5["sha256"], "s7": P7["sha256"], "s8v2": P8["sha256"]},
            tables=saved, outputs={f.name: sha_f(f) for f in sorted(OUT.glob("s12_*.csv")) if ("QUICK" in f.name) == QUICK})
(OUT/f"Y12_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
if not QUICK:
    with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f:
        f.write(f"- {now()} | Y12 사후 보완(검정력 후처리, 저널 층화 클러스터 부트스트랩, leave-one-venue-out), 명세 해시 {h12[:12]}, B={B}. Y11 결과 열람 뒤 설계 | 21_Y_sens11 | 심사 대비 보완\n")
    if COMMIT:
        t = f"Y-sens11-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
        if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
        else:
            files = [str(p.relative_to(ROOT)) for p in sorted(OUT.glob("*")) if "QUICK" not in p.name]
            print("add", git("add", "--", *files, "paper1/y12_a.py", "paper1/10_Y_advanced/CHANGELOG_Y.md").returncode)
            rr = git("commit", "-m", "Y12 post-hoc (power post-processing, venue-stratified bootstrap, leave-one-venue-out)"); print("commit", rr.returncode, (rr.stdout + rr.stderr)[:120])
            rr = git("tag", "-a", t, "-m", "Y12 post-hoc"); print("tag", rr.returncode, rr.stderr.strip())
print("\n저장:", saved)
