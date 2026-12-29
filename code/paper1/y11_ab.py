# -*- coding: utf-8 -*-
# Y11. 사후 보완(계획 밖): A) N3 귀무(2차·3차 추세)와 검정력 곡선(N2·N3a 기저), B) 저자 국가 대 연구 대상국
# 사용: python3 y11_ab.py quick | python3 y11_ab.py
import sys, json, hashlib, warnings, subprocess, re
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
QUICK = "quick" in sys.argv[1:]; COMMIT = True
ROOT = Path.home() / "Research/project"; P1 = ROOT/"paper1"
DATA, S0, S1, S2, S4, S5, S7, S8 = ROOT/"analysis_data/final", P1/"00_S0", P1/"01_S1", P1/"02_S2", P1/"04_S4", P1/"05_S5", P1/"07_S7", P1/"08_S8"
Y = P1/"10_Y_advanced"; OUT = P1/"20_Y_sens10"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(P1)); import s5_lib as L
PREV = {"Y2": "11_Y_sens/Y2", "Y3": "12_Y_sens2/Y3", "Y4": "13_Y_sens3/Y4", "Y5": "14_Y_sens4/Y5", "Y6": "15_Y_sens5/Y6", "Y7": "16_Y_sens6/Y7", "Y8": "17_Y_sens7/Y8", "Y9": "18_Y_sens8/Y9", "Y10": "19_Y_sens9/Y10"}
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)

SPEC = dict(version=1, seed=2026, B_null=500, B_power=200, B_boot=200,
    status="사후 보완(계획 밖, Y10 결과와 s5_lib·pa_a1_v2_run·pa_b8a 소스 열람 뒤 설계). Y-0, Y2~Y10, S5, S7, S8 v2 불변.",
    null_deg={"N3a": 2, "N3b": 3}, deltas=[0.25, 0.5, 1, 2], t_star=[2008, 2012, 2016, 2020, 2023], power_baselines=["N2", "N3a"], alpha_note="S5_0_PREREG nulls.alpha 사용",
    detector="s5_lib.detect, pen=c*phi_s*(K-1)*log(T), c=c_primary, phi는 S5_0_PREREG. 표본 all/fixed14/within",
    injection="PA_A1_V2와 동일: t>=t* 모든 저널 토픽 확률에 a*d 가산 후 0 절단·재정규화, d=all 표본 2020 전후 평균 차, a는 all 표본 Hellinger 3년 창 점프가 delta*J_obs(2020,all)가 되도록 이분법",
    domains=["safety", "transit"], income_groups=["HIC", "UMC_exCN", "LMC", "LIC", "LMIC"], min_country_n=20,
    parts=["N3 귀무 2차·3차 추세 대비 p(R, k, jump)와 1차 재현 검증", "검정력 곡선: 기저 N2·N3a x t* x delta, 크기 점검, 회수율, 검정력 80% 최소 delta",
           "B 소득군별 대상국 논문의 현지 소속 저자 포함률, 낙하산형 비율, 도메인 분리, 대상국 클러스터 부트스트랩 변화 구간"],
    decision_rules=["N1: N3a, N3b 모두 세 표본에서 p_R >= alpha이면 '매끄러운 비선형 추세 귀무와도 구분되지 않음'. 하나라도 < alpha이면 해당 표본과 귀무를 명시하고 N2 서술을 직선 귀무에 한정",
                    "PW1: PA-A1 판독 규칙을 기저별로 적용: delta=1에서 t*별 검정력 최솟값>=0.8이면 '연속 변화 증거로 강화', 중앙값<0.5이면 '체제 전환 판정 불가', 그 사이이면 곡선만 보고",
                    "PB1: LMIC 대상국 논문의 현지 저자 포함률 변화(P0709->P2025)의 대상국 클러스터 구간이 0을 배제하면 방향을 서술, 아니면 '변화 불확실'"],
    interpretation="서술적이며 인과 아님. N3는 N2보다 유연하므로 불통과를 유지하거나 강화하는 방향만 가능하며 점진 변화의 증거가 아님(검정력과 함께 해석). 대상국은 제목 지명이 있는 논문만(precision 0.975, S8), 소속 국가는 국적이 아님, 소득군은 현재 분류, 논문-대상국 쌍 단위(논문 독립 가정으로 Wilson 구간은 낙관적).")
B_null, B_power, B_boot = (30, 20, 30) if QUICK else (SPEC["B_null"], SPEC["B_power"], SPEC["B_boot"])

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
h11 = spec_hash(SPEC); p11 = OUT/"Y11_POSTHOC_SPEC.json"
print("검증 통과 Y-0 %s | %s | S5 %s | 사후 명세 %s | QUICK=%s" % (pl["sha256"][:12], " ".join(f"{k} {v['sha256'][:8]}" for k, v in prev.items()), s5["sha256"][:12], h11[:12], QUICK))
if not QUICK:
    if p11.exists():
        if json.loads(p11.read_text(encoding="utf-8"))["sha256"] != h11: raise SystemExit("사후 명세가 동결된 값과 다릅니다(변경 금지)")
    else:
        p11.write_text(json.dumps(dict(SPEC, created=now(), sha256=h11, refs={"Y0": pl["sha256"], **{k: v["sha256"] for k, v in prev.items()}, "S5": s5["sha256"], "S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8"); print("사후 명세 동결 파일 기록:", p11.name)
rng = np.random.default_rng(SPEC["seed"]); saved = {}
def save(name, df, idx=False): df.to_csv(OUT/f"s11_{name}{'_QUICK' if QUICK else ''}.csv", index=idx, encoding="utf-8-sig"); saved[name] = len(df)

# =================== A. N3 귀무와 검정력 ===================
YEARS = np.asarray(L.YEARS); cnt, venues, topics, fixed_v = L.load_counts(); wbar = cnt.sum((0, 2))/cnt.sum(); T, V, K = cnt.shape; SAM = s5["samples"]
D = s5["detection"]; PHI = {k: v["phi"] for k, v in D["phi"].items()}; C0, KMAX, MINLEN = D["c_primary"], D["k_max"], D["min_len"]; ALPHA = s5["nulls"]["alpha"]
pen = lambda s: C0*PHI[s]*(K-1)*np.log(T)
def detect_s(c_arr, s):
    P, n = L.sample_P(c_arr, fixed_v, wbar, s); return L.detect(P, n, pen(s), KMAX, MINLEN)
OBSR = pd.read_csv(S5/"regime_nulls.csv", encoding="utf-8-sig"); obs = {}
for s in SAM:
    d = detect_s(cnt, s); ref = float(OBSR[(OBSR["null"] == "N2") & (OBSR["sample"] == s)].obs_R.iloc[0]); obs[s] = d
    if abs(d["R"] - ref) > 1e-3: raise SystemExit(f"S5 관측 R 재현 실패({s}): {d['R']:.4f} vs {ref:.4f}")
print("관측 R 재현 OK:", {s: round(obs[s]["R"], 4) for s in SAM})

def trend_poly(cnt, deg):
    n = cnt.sum(2).astype(float); P = np.zeros((T, V, K)); x = (YEARS - YEARS.mean())/10.0
    for v in range(V):
        ok = n[:, v] > 0
        if ok.sum() == 0: continue
        s_ = cnt[ok, v]/n[ok, v][:, None]; dg = min(deg, int(ok.sum()) - 2)
        if dg < 1: P[ok, v] = s_; continue
        X = np.vander(x[ok], dg+1, increasing=True); W = n[ok, v]
        beta = np.linalg.solve(X.T @ (W[:, None]*X) + 1e-9*np.eye(dg+1), X.T @ (W[:, None]*s_)); f = np.clip(X @ beta, 0, None); fs = f.sum(1, keepdims=True)
        P[ok, v] = np.where(fs > 0, f/np.where(fs > 0, fs, 1), s_)
    return P
P2 = L.trend_probs(cnt); chk = float(np.abs(trend_poly(cnt, 1) - P2).max()); print(f"[검증] 1차 다항 대 s5_lib.trend_probs 최대 차이 {chk:.2e} (1e-6 이하여야 함)")
assert chk < 1e-6, "1차 재현 실패: 정의가 다름"
PN = {"N2": P2, **{nm: trend_poly(cnt, dg) for nm, dg in SPEC["null_deg"].items()}}

sec("A1. N3 귀무 대비 (같은 통계·같은 phi·같은 c)")
NR = pd.read_csv(S5/"regime_nulls_reps.csv", encoding="utf-8-sig"); NULLR = {"N2": {s: NR[(NR["null"] == "N2") & (NR["sample"] == s)][["k", "R", "jump"]].values for s in SAM}}
for nm in SPEC["null_deg"]:
    acc = {s: [] for s in SAM}
    for b in range(B_null):
        cc = L.gen_N2(cnt, PN[nm], rng)
        for s in SAM: d = detect_s(cc, s); acc[s].append((d["k"], d["R"], d["jump"]))
    NULLR[nm] = {s: np.array(v) for s, v in acc.items()}; print(nm, "완료")
rows = []
for nm in NULLR:
    for s in SAM:
        a = NULLR[nm][s]; r = dict(null=nm, sample=s, B=len(a), obs_k=obs[s]["k"], obs_R=obs[s]["R"], obs_jump=obs[s]["jump"], null_med_R=float(np.median(a[:, 1])), null_q95_R=float(np.quantile(a[:, 1], .95)))
        for j, (st, ov) in enumerate([("k", obs[s]["k"]), ("R", obs[s]["R"]), ("jump", obs[s]["jump"])]): r[f"p_{st}"] = (1 + float((a[:, j] >= ov).sum()))/(1 + len(a))
        rows.append(r)
A1 = pd.DataFrame(rows); save("null_N3", A1); print(A1.round(4).to_string(index=False))
n1 = bool((A1[A1["null"].isin(list(SPEC["null_deg"]))].p_R >= ALPHA).all())

sec("A2. 검정력 곡선: 기저 N2·N3a, 점프 크기 x 연도 (PA-A1 v2 정의 복제)")
n_cell = cnt.sum(2).astype(float); i20 = int(np.where(YEARS == 2020)[0][0]); Pall, _ = L.sample_P(cnt, fixed_v, wbar, "all"); d_vec = Pall[i20:].mean(0) - Pall[:i20].mean(0)
def J(P, n, it):
    X, w = np.sqrt(P), 4.0*n; a, b = slice(max(0, it-3), it), slice(it, it+3); m = lambda sl: np.average(X[sl], axis=0, weights=w[sl]) if w[sl].sum() > 0 else X[sl].mean(0)
    return float(np.linalg.norm(m(b) - m(a))/np.sqrt(2))
Jobs = {s: J(*L.sample_P(cnt, fixed_v, wbar, s), i20) for s in SAM}; print("관측 2020 점프(Hellinger):", {k: round(v, 4) for k, v in Jobs.items()})
def inject(Pb, a, it):
    Q = Pb.copy(); Q[it:] = np.clip(Q[it:] + a*d_vec[None, None, :], 1e-9, None); sm = Q.sum(2, keepdims=True); return np.divide(Q, sm, out=np.zeros_like(Q), where=sm > 0)
jump_exp = lambda Q, s, it: J(*L.sample_P(Q*n_cell[:, :, None], fixed_v, wbar, s), it)
def run_reps(bl, Q, ts, dx, a, ratio, flag, rows):
    Rn = {s: NULLR[bl][s][:, 1] for s in SAM}; rej = {s: [] for s in SAM}; hit = {s: [] for s in SAM}
    for _ in range(B_power):
        cc = L.gen_N2(cnt, Q, rng)
        for s in SAM:
            d = detect_s(cc, s); rej[s].append((1 + float((Rn[s] >= d["R"]).sum()))/(1 + len(Rn[s])) < ALPHA); hit[s].append(any(abs(int(YEARS[b]) - ts) <= 1 for b in d["br"]) if ts else np.nan)
    for s in SAM: rows.append(dict(baseline=bl, sample=s, t_star=ts, delta=dx, a=a, power=float(np.mean(rej[s])), hit_near_tstar=float(np.nanmean(hit[s])) if ts else np.nan, J_ratio_vs_obs=(ratio or {}).get(s, np.nan), conv_flag=flag, B=B_power))
rows = []
for bl in SPEC["power_baselines"]:
    run_reps(bl, PN[bl], 0, 0, 0.0, None, "", rows)
    print(f"[{bl}] 크기 점검 delta=0 기각률:", {r["sample"]: round(r["power"], 3) for r in rows if r["baseline"] == bl and r["delta"] == 0})
    for ts in SPEC["t_star"]:
        it = int(np.where(YEARS == ts)[0][0]); base = {s: jump_exp(PN[bl], s, it) for s in SAM}
        for dx in SPEC["deltas"]:
            target = dx*Jobs["all"]; lo, hi = 0.0, 1.0/np.abs(d_vec).max(); reached = False
            for _ in range(6):
                if jump_exp(inject(PN[bl], hi, it), "all", it) - base["all"] >= target: reached = True; break
                hi *= 2
            if not reached:
                for s in SAM: rows.append(dict(baseline=bl, sample=s, t_star=ts, delta=dx, power=np.nan, conv_flag="unreachable"))
                continue
            for _ in range(40):
                mid = (lo + hi)/2; lo, hi = (mid, hi) if jump_exp(inject(PN[bl], mid, it), "all", it) - base["all"] < target else (lo, mid)
            Q = inject(PN[bl], hi, it); ratio = {s: (jump_exp(Q, s, it) - base[s])/Jobs[s] for s in SAM}; ach = (jump_exp(Q, "all", it) - base["all"])/target
            run_reps(bl, Q, ts, dx, hi, ratio, "" if abs(ach - 1) <= 0.02 else f"conv_off({ach:.3f})", rows)
        print(f"  [{bl}] t*={ts} 완료")
PW = pd.DataFrame(rows); save("power_grid", PW)
g = PW[PW.delta > 0]; print("\n[검정력: 기저 x 표본, 행=delta, 열=t*]")
for (bl, s), x in g.groupby(["baseline", "sample"]): print(f"-- {bl} / {s}"); print(x.pivot(index="delta", columns="t_star", values="power").round(2).to_string())
d80 = g.assign(ok=g.power >= 0.8).query("ok").groupby(["baseline", "sample", "t_star"]).delta.min().unstack("t_star").reindex(pd.MultiIndex.from_product([SPEC["power_baselines"], SAM], names=["baseline", "sample"])); save("delta80", d80, True)
print("\n[검정력 80%에 도달하는 최소 delta (NaN = 격자 안에서 미달)]\n", d80.to_string())
rd = []
for (bl, s), x in g[g.delta == 1].groupby(["baseline", "sample"]):
    mn, md = x.power.min(), x.power.median(); rd.append(dict(baseline=bl, sample=s, min_power=mn, median_power=md, reading="강화(연속 변화 증거)" if mn >= 0.8 else ("판정 불가(검정력 부족)" if md < 0.5 else "곡선만 보고")))
RD = pd.DataFrame(rd); save("power_reading_delta1", RD); print("\n[PA-A1 판독 규칙(delta=1)]\n", RD.round(3).to_string(index=False))

# =================== B. 저자 국가 대 연구 대상국 ===================
sec("B1. 대상국 논문의 현지 소속 저자 포함률 (제목 지명 렌즈)")
PER = {k: tuple(v) for k, v in P7["periods"].items()}; PK = list(PER); YP = {y: k for k, (a, b) in PER.items() for y in range(a, b+1)}; NP = len(PK)
F1 = pd.read_csv(DATA/"F1_papers.csv", low_memory=False); F1["pid"] = F1.pid.astype(str)
exf = S0/"EXCLUDE_PIDS_FROZEN.csv"; log = pd.read_csv(S0/"FREEZE_LOG.csv"); assert sha_f(exf) == log[log.file == exf.name].iloc[-1].sha256, "EXCLUDE 해시 불일치"
F_all = F1[~F1.pid.isin(set(pd.read_csv(exf, dtype=str, encoding="utf-8-sig").pid))].copy(); F_all = F_all[F_all.year.notna()]; F_all["year"] = F_all.year.astype(int); F = F_all[F_all.year >= 2007].copy()
Aa = pd.read_parquet(S1/"authorship_level.parquet") if (S1/"authorship_level.parquet").exists() else pd.read_csv(S1/"authorship_level.csv.gz")
Aa["pid"] = Aa.pid.astype(str); Aa["countries"] = Aa.countries.fillna(""); Aa = Aa.merge(F[["pid"]], on="pid", how="inner")
s_ = Aa[["pid", "countries"]].copy(); s_["c"] = s_["countries"].str.split("|"); s_ = s_.explode("c"); PC = s_[(s_.c != "") & ~s_.c.isin(["UNK", "ZZ_former"])][["pid", "c"]].drop_duplicates()
AC = PC.groupby("pid").c.agg(frozenset)
cur = pd.read_csv(S1/"wb_income_current.csv", keep_default_na=False); cur = cur[(cur.income != "INX") & (cur.region != "NA")]; INC = dict(zip(cur.iso2, cur.income))
tp = pd.read_csv(S1/"title_places.csv", dtype={"pid": str}, keep_default_na=False); tp = tp[tp.target_countries != ""].copy(); tp["tc"] = tp.target_countries.str.split("|"); tp = tp.explode("tc").drop_duplicates(["pid", "tc"])
tp["yr"] = pd.to_numeric(tp.year, errors="coerce"); tp = tp.dropna(subset=["yr"]); tp["per"] = tp.yr.astype(int).map(YP); tp = tp.dropna(subset=["per"])
tp["aset"] = tp.pid.map(AC); tp["known"] = tp.aset.notna(); tp["inc"] = tp.tc.map(INC).fillna("NOINC")
tp["local"] = [(c in s) if isinstance(s, frozenset) else False for c, s in zip(tp.tc, tp.aset)]
tp["hic_only"] = [(len(s) > 0 and all(INC.get(a) == "HIC" for a in s)) if isinstance(s, frozenset) else False for s in tp.aset]
tp["foreign_only"] = tp.known & ~tp.local; tp["parachute"] = tp.foreign_only & tp.hic_only
print(f"대상국 논문-국가 쌍 {len(tp):,} | 저자 국가 확인 {tp.known.mean():.3f}")
GR = {"HIC": tp.inc == "HIC", "UMC_exCN": (tp.inc == "UMC") & (tp.tc != "CN"), "LMC": tp.inc == "LMC", "LIC": tp.inc == "LIC", "LMIC": tp.inc.isin(["LMC", "LIC"])}
def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k/n; dd = 1 + z*z/n; c = p + z*z/(2*n); h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)); return ((c-h)/dd, (c+h)/dd)
def table(mask, label):
    rows = []
    for pp in PK:
        x = tp[mask & (tp.per == pp)]; kn = x[x.known]; n = len(kn); lo, hi = wilson(int(kn.local.sum()), n)
        rows.append(dict(group=label, per=pp, n_pairs=len(x), n_known=n, local_share=kn.local.mean() if n else np.nan, lo=lo, hi=hi, foreign_only=kn.foreign_only.mean() if n else np.nan, parachute_hic_only=kn.parachute.mean() if n else np.nan))
    return rows
B1 = pd.DataFrame([r for g_, m in GR.items() for r in table(m, g_)]); save("target_local_share", B1); print(B1.round(3).to_string(index=False))
lm = tp[GR["LMIC"] & tp.known]; ag = lm.groupby(["tc", "per"]).agg(n=("local", "size"), k=("local", "sum")).reset_index()
cs_ = sorted(ag.tc.unique()); ci_ = {c: i for i, c in enumerate(cs_)}; Nn = np.zeros((len(cs_), NP)); Kk = np.zeros((len(cs_), NP))
for r in ag.itertuples(): Nn[ci_[r.tc], PK.index(r.per)] = r.n; Kk[ci_[r.tc], PK.index(r.per)] = r.k
def stat(w): num, den = w @ Kk, w @ Nn; sh = np.divide(num, den, out=np.full(NP, np.nan), where=den > 0); return sh
base = stat(np.ones(len(cs_))); bs = np.array([stat(rng.multinomial(len(cs_), np.ones(len(cs_))/len(cs_)).astype(float)) for _ in range(B_boot)])
chg = bs[:, -1] - bs[:, 0]; lo_, hi_ = np.nanpercentile(chg, 2.5), np.nanpercentile(chg, 97.5); pc = base[-1] - base[0]
B2 = pd.DataFrame([dict(per=PK[i], local_share=base[i], lo=np.nanpercentile(bs[:, i], 2.5), hi=np.nanpercentile(bs[:, i], 97.5)) for i in range(NP)] + [dict(per=f"change {PK[0]}->{PK[-1]}", local_share=pc, lo=lo_, hi=hi_)])
save("lmic_cluster_bootstrap", B2); print("\n[LMIC 현지 저자 포함률: 대상국 클러스터 부트스트랩, 대상국 %d개]\n" % len(cs_), B2.round(3).to_string(index=False))
c2 = tp[GR["LMIC"] & tp.known & (tp.per == PK[-1])].groupby("tc").agg(n=("local", "size"), local_share=("local", "mean"), parachute=("parachute", "mean")).query("n >= @SPEC['min_country_n']").sort_values("n", ascending=False)
c2.insert(0, "income", [INC.get(c) for c in c2.index]); save("lmic_country_P2025", c2, True); print("\n[P2025 LMIC 대상국(논문 쌍 >= %d)]\n" % SPEC["min_country_n"], c2.round(3).to_string())
ttl = dict(zip(F1.pid, F1.title.fillna(""))); rows = []
for dm in SPEC["domains"]:
    rx = re.compile(P8["domains"][dm], re.I); fl = tp.pid.map(lambda p: bool(rx.search(ttl.get(p, ""))))
    for g_ in ["HIC", "LMIC"]: rows += [dict(r, domain=dm) for r in table(GR[g_] & fl, g_)]
B3 = pd.DataFrame(rows); save("domain_local_share", B3); print("\n[도메인별(안전·대중교통) 현지 저자 포함률]\n", B3.round(3).to_string(index=False))

sec("사전 규칙 판정(코드 계산)")
print(f"N1 N3a·N3b 모두 세 표본 p_R >= {ALPHA} -> {'충족' if n1 else '미충족'}  (p_R: " + ", ".join(f"{r.null}/{r.sample} {r.p_R:.3f}" for r in A1.itertuples() if r.null != 'N2') + ")")
print("PW1 판독(delta=1): " + " | ".join(f"{r.baseline}/{r.sample}: {r.reading}" for r in RD.itertuples()))
print(f"PB1 LMIC 현지 저자 포함률 변화 {pc:.3f} [{lo_:.3f}, {hi_:.3f}] -> {'구간이 0을 배제: 방향 서술 가능' if (lo_ > 0 or hi_ < 0) else '변화 불확실'}")

meta = dict(at=now(), quick=QUICK, B=dict(null=B_null, power=B_power, boot=B_boot), posthoc_sha=h11, refs={"y0": pl["sha256"], **{k.lower(): v["sha256"] for k, v in prev.items()}, "s5": s5["sha256"], "s7": P7["sha256"], "s8v2": P8["sha256"]}, tables=saved, outputs={f.name: sha_f(f) for f in sorted(OUT.glob("s11_*.csv"))})
(OUT/f"Y11_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
if not QUICK:
    with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f:
        f.write(f"- {now()} | Y11 사후 보완(N3 귀무 2차·3차, 검정력 곡선 N2·N3a 기저, 저자 국가 대 연구 대상국), 명세 해시 {h11[:12]}, B={B_null}/{B_power}/{B_boot}. Y10 결과와 S5·PA 소스 열람 뒤 설계 | 20_Y_sens10 | 심사 대비 보완\n")
    if COMMIT:
        t = f"Y-sens10-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
        if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
        else:
            print("add", git("add", "--", "paper1/20_Y_sens10", "paper1/y11_ab.py", "paper1/10_Y_advanced/CHANGELOG_Y.md").returncode)
            rr = git("commit", "-m", "Y11 post-hoc (N3 nulls, power curves, target-country local authorship)"); print("commit", rr.returncode, (rr.stdout + rr.stderr)[:120])
            rr = git("tag", "-a", t, "-m", "Y11 post-hoc"); print("tag", rr.returncode, rr.stderr.strip())
print("\n저장:", saved)
