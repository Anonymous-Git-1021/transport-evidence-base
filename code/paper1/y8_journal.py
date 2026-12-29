# -*- coding: utf-8 -*-
# Y8. 사후 분석(계획 밖): 중국 단독 논문 급증의 저널 단위 분해
# 사용: python3 y8_journal.py quick | python3 y8_journal.py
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
PREV = {"Y2": ROOT/"paper1/11_Y_sens/Y2_POSTHOC_SPEC.json", "Y3": ROOT/"paper1/12_Y_sens2/Y3_POSTHOC_SPEC.json", "Y4": ROOT/"paper1/13_Y_sens3/Y4_POSTHOC_SPEC.json", "Y5": ROOT/"paper1/14_Y_sens4/Y5_POSTHOC_SPEC.json", "Y6": ROOT/"paper1/15_Y_sens5/Y6_POSTHOC_SPEC.json", "Y7": ROOT/"paper1/16_Y_sens6/Y7_POSTHOC_SPEC.json"}
OUT = ROOT/"paper1/17_Y_sens7"; OUT.mkdir(parents=True, exist_ok=True)
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)

SPEC = dict(version=1, seed=2026, B=200,
    status="사후 분석(계획 밖, Y7 결과 열람 뒤 설계). Y-0·Y2~Y7, S7, S8 v2 불변.",
    sample="Y4·Y5와 동일: 소속 국가 1개 이상 확인, 저자 2인 이상 논문(2007~). 저널 총 게재량 N은 이 표본 안의 편수. 저널은 venue_short.",
    main_pair=[2020, 2025], year_pairs=[[2015, 2020], [2020, 2025], [2022, 2025]], show_years=[2015, 2020, 2022, 2025], leave_out_k=[3, 5], top_table=34,
    parts=["G1 저널별 중국 단독 건수, 증가분 기여, 배율, 저널 내 중국 단독 비중, 증가 저널 수, 저널 집중도",
           "G2 중국 단독 건수 증가의 저널 게재량 / 저널 내 비중 / 진입·퇴출 정확 분해(중간점 방식), Poisson 부트스트랩",
           "G3 중국 논문 국제공저율 변화의 저널 내 / 저널 구성 정확 분해, Poisson 부트스트랩",
           "G4 main_pair 증가분 기여 상위 k개 저널 제외(k는 leave_out_k) 후 G1~G3 핵심 지표 재계산"],
    decision_rules=["Q1: 증가분 기여 상위 3개 저널의 합이 중국 단독 증가분의 0.5 미만이고 증가 저널 수가 전체 저널의 0.75 이상이면 '증가는 소수 저널에 집중되지 않고 저널 전반에서 나타남'",
                    "Q2: G2에서 저널 내 중국 단독 비중 효과의 몫 구간 하한이 0.5 초과이면 '증가의 다수는 저널 총 게재량 증가가 아니라 저널 내 중국 단독 비중 상승'",
                    "Q3: G4에서 모든 k에 대해 제외 후 G3 저널 내 항 구간 상한이 0 미만이면 '소수 저널을 빼도 중국 논문 국제공저율 하락이 유지됨'"],
    interpretation="서술적 분해이며 인과 아님. 저널 단위는 투고처 이동과 저널 자체 성장을 구분하지만 국내 저널·학회 확대의 원인은 말하지 못함. 34개 저널은 연구자가 고른 코퍼스이며 중국 국내 저널은 포함되지 않음. 저널 총 게재량은 표본 내 편수.")
B = 30 if QUICK else SPEC["B"]

pl = json.loads((Y/"Y_0_PLAN.json").read_text(encoding="utf-8")); assert pl["sha256"] == spec_hash(pl), "Y-0 해시 불일치"
prev = {}
for k, p in PREV.items():
    prev[k] = json.loads(p.read_text(encoding="utf-8")); assert prev[k]["sha256"] == spec_hash(prev[k]), f"{k} 해시 불일치"
P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
assert P7["sha256"] == spec_hash(P7) and P8["sha256"] == spec_hash(P8), "S7/S8 해시 불일치"
h8 = spec_hash(SPEC); p8 = OUT/"Y8_POSTHOC_SPEC.json"
print("검증 통과 Y-0 %s | %s | 사후 명세 %s | QUICK=%s B=%d" % (pl["sha256"][:12], " ".join(f"{k} {v['sha256'][:12]}" for k, v in prev.items()), h8[:12], QUICK, B))
if not QUICK:
    if p8.exists():
        if json.loads(p8.read_text(encoding="utf-8"))["sha256"] != h8: raise SystemExit("사후 명세가 동결된 값과 다릅니다(변경 금지)")
    else:
        p8.write_text(json.dumps(dict(SPEC, created=now(), sha256=h8, refs={"Y0": pl["sha256"], **{k: v["sha256"] for k, v in prev.items()}, "S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8"); print("사후 명세 동결 파일 기록:", p8.name)
rng = np.random.default_rng(SPEC["seed"]); saved = {}
def save(name, df, idx=False): df.to_csv(OUT/f"s8_{name}{'_QUICK' if QUICK else ''}.csv", index=idx, encoding="utf-8-sig"); saved[name] = len(df)

# ---------- 데이터(Y4~Y7과 동일 규칙) ----------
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
print(f"논문 {len(d):,} | 중국 참여 {int(d['cn'].sum()):,} | CN 단독 {int((d['type']=='CN 단독').sum()):,}")
codes, uniq = pd.factorize(d["venue"]); J = len(uniq); print("저널 수", J)
yr = d["year"].values; solo = (d["type"] == "CN 단독").values; cnm = d["cn"].values; yv = d["y"].values.astype(float); y0m, y1m = SPEC["main_pair"]; pk = f"{y0m}->{y1m}"

def counts(w, t):
    m = yr == t; N = np.bincount(codes[m], weights=w[m], minlength=J); ms = m & solo; C = np.bincount(codes[ms], weights=w[ms], minlength=J); return N, C
def dec_solo(w, a, b):
    N0, C0 = counts(w, a); N1, C1 = counts(w, b); both = (N0 > 0) & (N1 > 0)
    s0 = np.where(N0 > 0, C0/np.maximum(N0, 1e-12), 0.0); s1 = np.where(N1 > 0, C1/np.maximum(N1, 1e-12), 0.0)
    vol = np.where(both, (N1-N0)*(s0+s1)/2, 0.0); sh = np.where(both, (s1-s0)*(N0+N1)/2, 0.0); ent = np.where(both, 0.0, C1-C0)
    return (C1-C0).sum(), vol.sum(), sh.sum(), ent.sum()
def dec_intl(w, a, b):
    out = []
    for t in (a, b):
        m = (yr == t) & cnm; n = np.bincount(codes[m], weights=w[m], minlength=J); k = np.bincount(codes[m], weights=(w*yv)[m], minlength=J); out.append((n, k))
    (n0, k0), (n1, k1) = out; ok = (n0 > 0) & (n1 > 0); r0, r1 = k0[ok]/n0[ok], k1[ok]/n1[ok]; w0, w1 = n0[ok]/n0[ok].sum(), n1[ok]/n1[ok].sum()
    return (w1*r1).sum()-(w0*r0).sum(), (((w0+w1)/2)*(r1-r0)).sum(), (((r0+r1)/2)*(w1-w0)).sum()

# =============== G1 ===============
sec("G1. 저널별 중국 단독 건수, 증가분 기여, 저널 내 중국 단독 비중")
one = np.ones(len(d)); N0, C0 = counts(one, y0m); N1, C1 = counts(one, y1m)
def jrate(t):
    m = (yr == t) & cnm; n = np.bincount(codes[m], minlength=J); k = np.bincount(codes[m], weights=yv[m], minlength=J); return np.where(n > 0, k/np.maximum(n, 1), np.nan), n
ir0, cn0 = jrate(y0m); ir1, cn1 = jrate(y1m)
G1 = pd.DataFrame(dict(venue=uniq, N0=N0, N1=N1, solo0=C0, solo1=C1, solo_share0=np.where(N0 > 0, C0/np.maximum(N0, 1), np.nan), solo_share1=np.where(N1 > 0, C1/np.maximum(N1, 1), np.nan), cn_n0=cn0, cn_n1=cn1, cn_intl0=ir0, cn_intl1=ir1))
G1["delta_solo"] = G1.solo1 - G1.solo0; G1["inc_share"] = G1.delta_solo/G1.delta_solo.sum(); G1["ratio"] = np.where(G1.solo0 > 0, G1.solo1/np.maximum(G1.solo0, 1), np.nan); G1["total_ratio"] = np.where(G1.N0 > 0, G1.N1/np.maximum(G1.N0, 1), np.nan)
G1 = G1.sort_values("delta_solo", ascending=False).reset_index(drop=True); save("journal_table", G1); print(G1.round(3).head(SPEC["top_table"]).to_string(index=False))
tot_inc = G1.delta_solo.sum(); top3 = G1.inc_share.head(3).sum(); n_up = int((G1.delta_solo > 0).sum()); hh = lambda x: ((x/x.sum())**2).sum()
print(f"\n{pk} 중국 단독 {int(G1.solo0.sum())}->{int(G1.solo1.sum())}편 (증가 {int(tot_inc)}) | 상위3 저널 몫 {top3:.3f} | 증가 저널 {n_up}/{J} | 저널 HHI(중국 단독 질량) {hh(G1.solo0.values):.3f}->{hh(G1.solo1.values):.3f}")
print("상위 3 저널:", list(G1.venue.head(3)))
drop = {k: set(G1.venue.head(k)) for k in SPEC["leave_out_k"]}

# =============== G2 ===============
sec("G2. 중국 단독 증가의 저널 게재량 / 저널 내 비중 / 진입·퇴출 분해")
rows = []
for a, b in SPEC["year_pairs"]:
    base = dec_solo(one, a, b); bs = np.array([dec_solo(rng.poisson(1.0, len(d)).astype(float), a, b) for _ in range(B)])
    r = dict(pair=f"{a}->{b}", delta=base[0])
    for i, nm in enumerate(["volume", "share", "entry_exit"], start=1):
        r[nm] = base[i]; r[nm+"_frac"] = base[i]/base[0]; fr = bs[:, i]/bs[:, 0]; r[nm+"_frac_lo"], r[nm+"_frac_hi"] = np.percentile(fr, 2.5), np.percentile(fr, 97.5)
    rows.append(r)
G2 = pd.DataFrame(rows); save("solo_volume_share_decomp", G2); print(G2.round(3).to_string(index=False))
print("\n해석 주의: volume = 저널 총 게재량 증가 x 저널 내 중국 단독 비중 평균, share = 저널 내 비중 변화 x 총 게재량 평균. 중간점 방식으로 항등식이 정확히 성립.")
g2m = G2[G2.pair == pk].iloc[0]

# =============== G3 ===============
sec("G3. 중국 논문 국제공저율 변화의 저널 내 / 저널 구성 분해")
rows = []
for a, b in SPEC["year_pairs"]:
    base = dec_intl(one, a, b); bs = np.array([dec_intl(rng.poisson(1.0, len(d)).astype(float), a, b) for _ in range(B)]); r = dict(pair=f"{a}->{b}", n0=int(((yr == a) & cnm).sum()), n1=int(((yr == b) & cnm).sum()))
    for i, nm in enumerate(["total", "within_journal", "composition"]): r[nm], r[nm+"_lo"], r[nm+"_hi"] = base[i], np.percentile(bs[:, i], 2.5), np.percentile(bs[:, i], 97.5)
    rows.append(r)
G3 = pd.DataFrame(rows); save("intl_journal_decomp", G3); print(G3.round(4).to_string(index=False))

# =============== G4 ===============
sec("G4. 증가분 상위 k개 저널 제외 후 재계산")
rows = []
for k, dset in drop.items():
    keep = (~d["venue"].isin(dset)).values.astype(float)
    Nn0, Cc0 = counts(keep, y0m); Nn1, Cc1 = counts(keep, y1m)
    for a, b in SPEC["year_pairs"]:
        sd = dec_solo(keep, a, b); idb = dec_intl(keep, a, b); bs = np.array([dec_intl(keep*rng.poisson(1.0, len(d)), a, b) for _ in range(B)])
        bf = np.array([(lambda r: r[2]/r[0])(dec_solo(keep*rng.poisson(1.0, len(d)).astype(float), a, b)) for _ in range(B)])
        rows.append(dict(k=k, dropped="; ".join(sorted(dset)), pair=f"{a}->{b}", solo_ratio=counts(keep, b)[1].sum()/max(counts(keep, a)[1].sum(), 1e-9), solo_delta=sd[0], share_frac=sd[2]/sd[0], share_frac_lo=np.percentile(bf, 2.5), share_frac_hi=np.percentile(bf, 97.5),
                         intl_total=idb[0], intl_within=idb[1], intl_within_lo=np.percentile(bs[:, 1], 2.5), intl_within_hi=np.percentile(bs[:, 1], 97.5), intl_comp=idb[2], intl_comp_lo=np.percentile(bs[:, 2], 2.5), intl_comp_hi=np.percentile(bs[:, 2], 97.5)))
G4 = pd.DataFrame(rows); save("leave_out_top_journals", G4); print(G4.drop(columns=["dropped"]).round(4).to_string(index=False)); [print(f"k={k} 제외 저널: {sorted(v)}") for k, v in drop.items()]

sec("사전 규칙 판정(코드 계산)")
q1 = bool(top3 < 0.5 and n_up/J >= 0.75); q2 = bool(g2m["share_frac_lo"] > 0.5)
g4m = G4[G4.pair == pk]; q3 = bool((g4m["intl_within_hi"] < 0).all())
print(f"Q1 상위3 저널 몫 {top3:.3f}, 증가 저널 비율 {n_up/J:.3f} -> {'충족' if q1 else '미충족'}")
print(f"Q2 저널 내 비중 효과 몫 {g2m['share_frac']:.3f} [{g2m['share_frac_lo']:.3f}, {g2m['share_frac_hi']:.3f}] (게재량 {g2m['volume_frac']:.3f}, 진입퇴출 {g2m['entry_exit_frac']:.3f}) -> {'충족' if q2 else '미충족'}")
print("Q3 k별 저널 내 항 구간 상한 " + ", ".join(f"k={int(r.k)}: {r.intl_within_hi:.3f}" for r in g4m.itertuples()) + f" -> {'충족' if q3 else '미충족'}")

meta = dict(at=now(), quick=QUICK, B=B, posthoc_sha=h8, refs={"y0": pl["sha256"], **{k.lower(): v["sha256"] for k, v in prev.items()}, "s7": P7["sha256"], "s8v2": P8["sha256"]}, tables=saved, outputs={f.name: sha_f(f) for f in sorted(OUT.glob("s8_*.csv"))})
(OUT/f"Y8_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
if not QUICK:
    with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f:
        f.write(f"- {now()} | Y8 사후 분석(중국 단독 논문 급증의 저널 단위 분해: 게재량/저널 내 비중 분해, 저널 내/구성 국제공저율 분해, 상위 저널 제외), 명세 해시 {h8[:12]}, B={B}. Y7 결과 열람 뒤 설계 | 17_Y_sens7 | 급증 원인 후보 분리\n")
    if COMMIT:
        t = f"Y-sens7-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
        if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
        else:
            print("add", git("add", "--", "paper1/17_Y_sens7", "paper1/y8_journal.py", "paper1/10_Y_advanced/CHANGELOG_Y.md").returncode)
            r = git("commit", "-m", "Y8 post-hoc (journal-level decomposition of China-only surge)"); print("commit", r.returncode, (r.stdout + r.stderr)[:120])
            r = git("tag", "-a", t, "-m", "Y8 post-hoc"); print("tag", r.returncode, r.stderr.strip())
print("\n저장:", saved)
