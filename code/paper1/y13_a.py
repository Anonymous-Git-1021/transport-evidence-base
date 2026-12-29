# -*- coding: utf-8 -*-
# Y13. 사후 보완(계획 밖): E1 5년 균등 창 S6 4항 분해, E2 저널 층화 부트스트랩
# 사용: python3 y13_a.py quick | python3 y13_a.py
import sys, json, hashlib, warnings, subprocess
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
QUICK = "quick" in sys.argv[1:]; COMMIT = True
ROOT = Path.home() / "Research/Minnesota_Transport"; P1 = ROOT/"paper1"
S5, S6D, S7, S8 = P1/"05_S5", P1/"06_S6", P1/"07_S7", P1/"08_S8"; Y = P1/"10_Y_advanced"
OUT = P1/"22_Y_sens12"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(P1)); import s6_lib as L6
PREV = {"Y2": "11_Y_sens/Y2", "Y3": "12_Y_sens2/Y3", "Y4": "13_Y_sens3/Y4", "Y5": "14_Y_sens4/Y5", "Y6": "15_Y_sens5/Y6", "Y7": "16_Y_sens6/Y7", "Y8": "17_Y_sens7/Y8",
        "Y9": "18_Y_sens8/Y9", "Y10": "19_Y_sens9/Y10", "Y11": "20_Y_sens10/Y11", "Y12": "21_Y_sens11/Y12"}
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)

SPEC = dict(version=1, seed=2026, B_boot=200,
    status="사후 보완(계획 밖, Y12 결과와 s6_lib 소스 열람 뒤 설계). Y-0, Y2~Y12, S5, S6, S7, S8 v2 불변.",
    window_sets={"orig": "S6_0_PREREG periods", "end2024": {"W0004": [2000, 2004], "W0509": [2005, 2009], "W1014": [2010, 2014], "W1519": [2015, 2019], "W2024": [2020, 2024]},
                 "end2025": {"V0105": [2001, 2005], "V0610": [2006, 2010], "V1115": [2011, 2015], "V1620": [2016, 2020], "V2125": [2021, 2025]}},
    schemes=["equal", "inv_n_authors"], boot_scheme="inv_n_authors", boot_sets=["orig", "end2024"],
    roles="s6_lib.Pair 그대로(P, E_new, E_ret, X_final, X_gap), 항 6개: adapt, realloc, entry_new, entry_ret, exit_final, exit_gap",
    stats="share_k = sum|term_k| / sum over 6 terms of sum|term|; share_entry = new+ret; entry_minus_adapt = share_entry - share_adapt; total_half = 0.5*sum|total|",
    bootstrap="저널 층화 복원추출: 고정 저널과 비고정 저널을 각각 같은 수만큼 복원추출, 행 가중치에 저널 중복도를 곱한 뒤 저자 역할을 재구성, IPW 가중치는 재추정하지 않음",
    decision_rules=["EW1: 세 창 세트(orig, end2024, end2025) 모두에서 inv_n_authors 가중 마지막 쌍의 entry_minus_adapt가 앞선 모든 쌍보다 크고 0보다 크면 '진입 우세의 마지막 쌍 증가는 6년 창 때문이 아님'. 아니면 해당 세트를 명시",
                    "BE1: orig 부트스트랩에서 마지막 쌍 entry_minus_adapt의 95% 백분위 구간 하한이 0보다 크면 '저널 구성 불확실성을 반영해도 진입 우세 방향 유지'. 아니면 구간 보고"],
    interpretation="서술적 분해이며 인과 아님. 균등 창에서 창 멤버십과 저자 역할이 바뀌므로 수준은 세트 간 직접 비교하지 않고 방향·순위만 읽음. 부트스트랩은 저널 구성만 반영하고 저자 단위 의존, IPW 추정 불확실성은 반영하지 않음. end2024는 2025년 논문을 제외하고, 2025년에만 활동한 저자는 마지막 쌍에서 공백 퇴출로 분류될 수 있음.")
B = 10 if QUICK else SPEC["B_boot"]

pl = json.loads((Y/"Y_0_PLAN.json").read_text(encoding="utf-8")); assert pl["sha256"] == spec_hash(pl), "Y-0 해시 불일치"
prev = {}
for k, p in PREV.items():
    f = P1/f"{p}_POSTHOC_SPEC.json"; prev[k] = json.loads(f.read_text(encoding="utf-8")); assert prev[k]["sha256"] == spec_hash(prev[k]), f"{k} 해시 불일치"
P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
assert P7["sha256"] == spec_hash(P7) and P8["sha256"] == spec_hash(P8), "S7/S8 해시 불일치"
s5 = json.loads((S5/"S5_0_PREREG.json").read_text(encoding="utf-8")); core = {k: v for k, v in s5.items() if k not in ("created", "sha256", "reference_hashes_at_freeze")}
assert sha_b(json.dumps(core, sort_keys=True, ensure_ascii=False).encode()) == s5["sha256"], "S5 동결 해시 불일치"
s6p = S6D/"S6_0_PREREG.json"; s6_sha = sha_f(s6p); st = git("status", "--porcelain", "--", "paper1/06_S6/S6_0_PREREG.json").stdout.strip()
assert not st, f"S6_0_PREREG.json이 커밋 이후 수정됨: {st}"
h13 = spec_hash(SPEC); p13 = OUT/"Y13_POSTHOC_SPEC.json"
print("검증 통과 Y-0 %s | %s | S5 %s | S6 파일 %s | 사후 명세 %s | QUICK=%s B=%d" % (pl["sha256"][:12], " ".join(f"{k} {v['sha256'][:8]}" for k, v in prev.items()), s5["sha256"][:12], s6_sha[:12], h13[:12], QUICK, B))
if not QUICK:
    if p13.exists():
        if json.loads(p13.read_text(encoding="utf-8"))["sha256"] != h13: raise SystemExit("사후 명세가 동결된 값과 다릅니다(변경 금지)")
    else:
        p13.write_text(json.dumps(dict(SPEC, created=now(), sha256=h13, refs={"Y0": pl["sha256"], **{k: v["sha256"] for k, v in prev.items()}, "S5": s5["sha256"], "S6file": s6_sha, "S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8"); print("사후 명세 동결 파일 기록:", p13.name)
rng = np.random.default_rng(SPEC["seed"]); saved = {}
def save(name, df, idx=False): df.to_csv(OUT/f"s13_{name}{'_QUICK' if QUICK else ''}.csv", index=idx, encoding="utf-8-sig"); saved[name] = len(df)

# ---------- 데이터 ----------
spec6 = L6.load_spec(); Lall = L6.load_all(spec6); Rall = Lall["R"]; V = Lall["V"]
for s in SPEC["schemes"]: assert "m_" + s in Rall.columns, f"가중치 열 m_{s} 없음(S6 schemes: {spec6['schemes']})"
TERMS = ["adapt", "realloc", "entry_new", "entry_ret", "exit_final", "exit_gap"]
def stats(out):
    ab = {k: float(np.abs(out[k]).sum()) for k in TERMS}; tot = sum(ab.values()); sh = {k: ab[k]/tot for k in TERMS}
    return dict(total_half=0.5*float(np.abs(out["total"]).sum()), **{"share_" + k: v for k, v in sh.items()}, share_entry=sh["entry_new"] + sh["entry_ret"],
                share_exit=sh["exit_final"] + sh["exit_gap"], entry_minus_adapt=sh["entry_new"] + sh["entry_ret"] - sh["adapt"])
def make_set(tag):
    if tag == "orig": return Rall, Lall, dict(spec6["periods"])
    per = {k: tuple(v) for k, v in SPEC["window_sets"][tag].items()}; R2 = Rall.copy()
    R2["period"] = R2.year.map(lambda y: next((k for k, (a, b) in per.items() if a <= y <= b), None)); R2 = R2[R2.period.notna()].copy()
    L2 = dict(Lall); L2["spec"] = dict(spec6, periods=per); return R2, L2, per
SETS = {t: make_set(t) for t in ["orig", "end2024", "end2025"]}
def one_pair(Rs, Ls, a, b, mcol): P = L6.Pair(Rs, a, b, Ls, mcol); return P, stats(P.decompose())

# ---------- 재현 검증 ----------
sec("V. S6 재현 검증 (orig 창, renewal_decomposition.csv all_venues)")
ref = pd.read_csv(S6D/"renewal_decomposition.csv", encoding="utf-8-sig"); ref = ref[ref.variant == "all_venues"]
Ro, Lo, per_o = SETS["orig"]; ks = list(per_o); vrows = []
for sc in SPEC["schemes"]:
    for a, b in zip(ks[:-1], ks[1:]):
        _, st_ = one_pair(Ro, Lo, a, b, "m_" + sc); r = ref[(ref.pair == f"{a}->{b}") & (ref.scheme == sc)]
        assert len(r) == 1, f"참조 행 없음: {a}->{b} {sc}"; r = r.iloc[0]
        vrows.append(dict(pair=f"{a}->{b}", scheme=sc, d_total_half=st_["total_half"] - r.total_half, d_share_adapt=st_["share_adapt"] - r.share_adapt, d_share_entry_new=st_["share_entry_new"] - r.share_entry_new))
VR = pd.DataFrame(vrows); save("validation", VR); print(VR.round(8).to_string(index=False))
mx = float(VR[["d_total_half", "d_share_adapt", "d_share_entry_new"]].abs().max().max())
if mx > 1e-5: raise SystemExit(f"S6 재현 실패: 최대 차이 {mx:.2e} (이 표를 알려 주세요. 정의가 다름)")
print(f"S6 재현 OK: 최대 차이 {mx:.2e}")

# ---------- E1 ----------
sec("E1. 5년 균등 창 S6 4항 분해")
rows = []
for tag, (Rs, Ls, per) in SETS.items():
    kk = list(per)
    for sc in SPEC["schemes"]:
        for a, b in zip(kk[:-1], kk[1:]):
            P, s_ = one_pair(Rs, Ls, a, b, "m_" + sc)
            rows.append(dict(set=tag, scheme=sc, pair=f"{a}->{b}", len0=per[a][1]-per[a][0]+1, len1=per[b][1]-per[b][0]+1, n_P=int((P.role == "P").sum()), n_E=int(np.isin(P.role, ["E_new", "E_ret"]).sum()), n_X=int(np.isin(P.role, ["X_final", "X_gap"]).sum()), **s_))
E1 = pd.DataFrame(rows); save("windows_decomposition", E1)
cols = ["set", "scheme", "pair", "len1", "n_P", "n_E", "n_X", "total_half", "share_adapt", "share_realloc", "share_entry_new", "share_entry_ret", "share_exit", "entry_minus_adapt"]
print(E1[cols].round(3).to_string(index=False))

# ---------- E2 ----------
sec("E2. 저널 층화 부트스트랩 (B=%d, 가중 %s)" % (B, SPEC["boot_scheme"]))
mcol = "m_" + SPEC["boot_scheme"]; present = np.sort(Rall.vi.unique()); fx = Rall.groupby("vi").fixed.first().reindex(present).values.astype(bool)
fidx, nidx = present[fx], present[~fx]; print(f"저널 {len(present)}개(고정 {len(fidx)}, 비고정 {len(nidx)})")
recs = []; fails = 0
for tag in SPEC["boot_sets"]:
    Rs, Ls, per = SETS[tag]; kk = list(per); slim = Rs[["ai", "ti", "vi", "cell", "pc", "period"]].copy(); base = Rs[mcol].values.astype(float); via = Rs.vi.values
    for b in range(B):
        idx = np.concatenate([rng.choice(fidx, len(fidx)), rng.choice(nidx, len(nidx))]); mult = np.bincount(idx, minlength=V).astype(float); slim["mb"] = base*mult[via]; ok = True; tmp = []
        for a, c in zip(kk[:-1], kk[1:]):
            try: _, s_ = one_pair(slim, Ls, a, c, "mb"); tmp.append(dict(set=tag, rep=b, pair=f"{a}->{c}", **s_))
            except (AssertionError, ValueError, IndexError): ok = False; break
        if ok: recs += tmp
        else: fails += 1
        if (b + 1) % 20 == 0: print(f"  {tag} rep {b+1}/{B} (실패 {fails})")
EB = pd.DataFrame(recs); save("boot_reps", EB); sm = []
for (tag, pr), g in EB.groupby(["set", "pair"], sort=False):
    sm.append(dict(set=tag, pair=pr, B_ok=len(g), **{f"{c}_{q}": (g[c].mean() if q == "mean" else g[c].quantile(q)) for c in ["share_adapt", "share_entry", "entry_minus_adapt"] for q in ["mean", 0.025, 0.975]}, frac_emd_pos=float((g.entry_minus_adapt > 0).mean())))
SM = pd.DataFrame(sm); save("boot_summary", SM); print(SM.round(3).to_string(index=False))
lastrank = []
for tag, g in EB.groupby("set"):
    pv = g.pivot(index="rep", columns="pair", values="entry_minus_adapt"); kk = list(pv.columns); lastrank.append(dict(set=tag, B_ok=len(pv), frac_last_is_largest=float((pv[kk[-1]] > pv[kk[:-1]].max(axis=1)).mean())))
LR = pd.DataFrame(lastrank); save("boot_last_rank", LR); print("\n[마지막 쌍의 entry_minus_adapt가 그 반복의 최댓값인 비율]\n", LR.round(3).to_string(index=False))

sec("사전 규칙 판정(코드 계산)")
ew = {}
for tag in ["orig", "end2024", "end2025"]:
    v = E1[(E1.set == tag) & (E1.scheme == "inv_n_authors")].entry_minus_adapt.values; ew[tag] = bool(v[-1] > v[:-1].max() and v[-1] > 0)
    print(f"EW1 {tag}: entry_minus_adapt = {np.round(v, 3).tolist()} -> {'충족' if ew[tag] else '미충족'}")
lo = SM[(SM.set == "orig")].iloc[-1]; be = bool(lo["entry_minus_adapt_0.025"] > 0)
print(f"BE1 orig 마지막 쌍 entry_minus_adapt 구간 [{lo['entry_minus_adapt_0.025']:.3f}, {lo['entry_minus_adapt_0.975']:.3f}] -> {'충족' if be else '미충족'}")
print(f"EW1 전체: {'충족' if all(ew.values()) else '미충족'} | 부트스트랩 실패 반복 {fails}")

meta = dict(at=now(), quick=QUICK, B=B, boot_failures=fails, posthoc_sha=h13, refs={"y0": pl["sha256"], **{k.lower(): v["sha256"] for k, v in prev.items()}, "s5": s5["sha256"], "s6file": s6_sha, "s7": P7["sha256"], "s8v2": P8["sha256"]},
            tables=saved, outputs={f.name: sha_f(f) for f in sorted(OUT.glob("s13_*.csv")) if ("QUICK" in f.name) == QUICK})
(OUT/f"Y13_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
if not QUICK:
    with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f:
        f.write(f"- {now()} | Y13 사후 보완(5년 균등 창 S6 4항 분해, 저널 층화 부트스트랩), 명세 해시 {h13[:12]}, B={B}. Y12 결과와 s6_lib 소스 열람 뒤 설계 | 22_Y_sens12 | 심사 대비 보완(A)\n")
    if COMMIT:
        t = f"Y-sens12-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
        if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
        else:
            files = [str(p.relative_to(ROOT)) for p in sorted(OUT.glob("*")) if "QUICK" not in p.name]
            print("add", git("add", "--", *files, "paper1/y13_a.py", "paper1/10_Y_advanced/CHANGELOG_Y.md").returncode)
            rr = git("commit", "-m", "Y13 post-hoc (equal 5-year windows for S6 decomposition, venue-stratified bootstrap)"); print("commit", rr.returncode, (rr.stdout + rr.stderr)[:120])
            rr = git("tag", "-a", t, "-m", "Y13 post-hoc"); print("tag", rr.returncode, rr.stderr.strip())
print("\n저장:", saved)
