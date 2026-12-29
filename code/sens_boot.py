import numpy as np, pandas as pd, itertools, time
src = open("domains2.py", encoding="utf-8").read()
exec(src[:src.index("R, nc, nn, ng = split3")])     # DOM, F1(dom 포함), split3 재사용(수정 없음)
rng = np.random.default_rng(20261222); t0 = time.time()
B = 300; DOMS = sorted(DOM); COLS = ["within", "reweight_common", "new_journal_entry"]
EARLY = [(2000, 2006), (2000, 2009), (2003, 2009)]; LATE = [(2019, 2025), (2019, 2024)]

def paths(F, w0, w1):
    """split3와 동일한 계산. 창만 인자로 받는다."""
    A0, A1 = F[F.year.between(*w0)], F[F.year.between(*w1)]
    sh = lambda A: A.dom.value_counts(normalize=True).reindex(DOMS).fillna(0)
    V0, V1 = A0.venue_short.value_counts(), A1.venue_short.value_counts()
    T0, T1 = V0/len(A0), V1/len(A1)
    com, new = V0.index.intersection(V1.index), V1.index.difference(V0.index)
    S0, S1 = sh(A0), sh(A1); Sb = (S0+S1)/2
    g0 = {v: sh(A0[A0.venue_short == v]) for v in com}; g1 = {v: sh(A1[A1.venue_short == v]) for v in V1.index}
    within = sum((T0[v]+T1[v])/2*(g1[v]-g0[v]) for v in com)
    rew = sum((T1[v]-T0[v])*((g0[v]+g1[v])/2-Sb) for v in com)
    ent = sum(T1[v]*(g1[v]-Sb) for v in new) if len(new) else 0*S0
    R = pd.DataFrame({"delta": (S1-S0)*100, "within": within*100, "reweight_common": rew*100, "new_journal_entry": ent*100}, index=DOMS)
    return R, len(com), len(new)

def shares(R):
    a = R[COLS].abs(); return a.div(a.sum(axis=1).replace(0, np.nan), axis=0)

# (1) 사양 격자: TRR 포함/제외 x 초기 3 x 후기 2
rows = []; base = {}
for trr, w0, w1 in itertools.product([True, False], EARLY, LATE):
    F = F1 if trr else F1[F1.venue_short != "TRR"]
    R, nc, nn = paths(F, w0, w1); S = shares(R); base[(trr, w0, w1)] = R
    tot = R[COLS].abs().sum(); tot = tot/tot.sum()
    rows.append(dict(TRR="포함" if trr else "제외", early=f"{w0[0]}-{w0[1]}", late=f"{w1[0]}-{w1[1]}", n_common=nc, n_new=nn,
                     p_within=tot["within"], p_reweight=tot["reweight_common"], p_new=tot["new_journal_entry"],
                     elec_new_share=S.loc["A 전기화·에너지 기술", "new_journal_entry"], ai_rew_share=S.loc["D AI 센싱·통신·보안", "reweight_common"],
                     infra_rew_share=S.loc["K 인프라·재료·토목", "reweight_common"], infra_delta=R.loc["K 인프라·재료·토목", "delta"]))
G = pd.DataFrame(rows); pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda x: f"{x:.2f}")
print("[사양 격자: 전체 경로 비중(절댓값 합)과 세 대표 영역의 지배 경로 비중]"); print(G.to_string(index=False)); G.to_csv("sens_grid.csv", index=False, encoding="utf-8-sig")
print(f"\n전기화 신규 저널 비중 범위 {G.elec_new_share.min():.2f}-{G.elec_new_share.max():.2f} | AI 재배분 {G.ai_rew_share.min():.2f}-{G.ai_rew_share.max():.2f} | 인프라 재배분 {G.infra_rew_share.min():.2f}-{G.infra_rew_share.max():.2f}")

# (2) 재표집: 기준 사양(TRR 포함, 2000-06 vs 2019-25), 논문 단위와 저널 단위를 별도 보고
W0, W1 = (2000, 2006), (2019, 2025)
Fw = F1[F1.year.between(*W0) | F1.year.between(*W1)].reset_index(drop=True)
def boot(kind):
    out = []
    for _ in range(B):
        if kind == "paper":
            idx = np.concatenate([rng.choice(np.where(Fw.year.between(*w))[0], int(Fw.year.between(*w).sum())) for w in (W0, W1)])
            Fb = Fw.iloc[idx]
        else:
            vs = Fw.venue_short.unique(); pick = rng.choice(vs, len(vs)); Fb = pd.concat([Fw[Fw.venue_short == v].assign(venue_short=f"{v}#{i}") for i, v in enumerate(pick)])
        R, _, _ = paths(Fb, W0, W1); out.append(R)
    return out
base0 = base[(True, W0, W1)]
for kind, name in (("paper", "논문 단위"), ("journal", "저널 단위")):
    bs = boot(kind); D = np.array([r[COLS].values for r in bs]); tot = np.array([r["delta"].values for r in bs])
    lo, hi = np.percentile(D, [2.5, 97.5], axis=0)
    print(f"\n=== 재표집: {name} (B={B}) | 영역별 경로 기여(%p) 점추정 [95% 구간] ===")
    for i, d in enumerate(DOMS):
        print(f"{d:<18}", " | ".join(f"{c[:3]} {base0.loc[d, c]:+.2f} [{lo[i, j]:+.2f},{hi[i, j]:+.2f}]" for j, c in enumerate(COLS)))
    # 경로 간 차이: 신규 저널 진입 기여, 전기화 - AI 센싱 / 전기화 - 인프라
    ie, ia, ik = (DOMS.index(x) for x in ("A 전기화·에너지 기술", "D AI 센싱·통신·보안", "K 인프라·재료·토목"))
    j = COLS.index("new_journal_entry"); dif = D[:, ie, j] - D[:, ia, j]
    print(f"전기화-AI 센싱 신규 저널 기여 차: 점추정 {base0.iloc[ie, 3]-base0.iloc[ia, 3]:+.2f} [{np.percentile(dif, 2.5):+.2f}, {np.percentile(dif, 97.5):+.2f}]")
    jr = COLS.index("reweight_common"); dif2 = D[:, ia, jr] - D[:, ie, jr]
    print(f"AI 센싱-전기화 재배분 기여 차: 점추정 {base0.iloc[ia, 2]-base0.iloc[ie, 2]:+.2f} [{np.percentile(dif2, 2.5):+.2f}, {np.percentile(dif2, 97.5):+.2f}]")
    # 영역별 지배 경로 유지율 (|총변화| >= 2 %p인 영역만)
    dom0 = base0[COLS].abs().idxmax(axis=1); keep = []
    for i, d in enumerate(DOMS):
        if abs(base0.loc[d, "delta"]) < 2: continue
        dm = np.array(COLS)[np.abs(D[:, i, :]).argmax(axis=1)]; keep.append((d, dom0[d], (dm == dom0[d]).mean()))
    print("지배 경로 유지율(|총변화|≥2%p):", ", ".join(f"{d[:1]} {p[:3]} {r:.2f}" for d, p, r in keep))
print(f"\n완료 {time.time()-t0:.0f}s | 저장: sens_grid.csv")
