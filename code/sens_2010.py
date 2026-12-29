import numpy as np, pandas as pd, itertools
src = open("sens_boot.py", encoding="utf-8").read()
exec(src[:src.index("# (1)")])          # DOMS, COLS, F1, paths, shares 재사용(수정 없음)
pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda x: f"{x:.2f}")
EA = [(2000, 2006), (2010, 2014)]; LA = [(2019, 2025), (2019, 2024)]
rows = []; detail = {}
for trr, w0, w1 in itertools.product([True, False], EA, LA):
    F = F1 if trr else F1[F1.venue_short != "TRR"]
    R, nc, nn = paths(F, w0, w1); S = shares(R); detail[(trr, w0, w1)] = R
    t = R[COLS].abs().sum(); t = t/t.sum()
    dom = R[COLS].abs().idxmax(axis=1)
    rows.append(dict(TRR="포함" if trr else "제외", early=f"{w0[0]}-{w0[1]}", late=f"{w1[0]}-{w1[1]}", n_common=nc, n_new=nn,
        p_within=t["within"], p_rew=t["reweight_common"], p_new=t["new_journal_entry"],
        elec_new=S.loc["A 전기화·에너지 기술", "new_journal_entry"], ai_rew=S.loc["D AI 센싱·통신·보안", "reweight_common"],
        infra_rew=S.loc["K 인프라·재료·토목", "reweight_common"], infra_delta=R.loc["K 인프라·재료·토목", "delta"],
        dom_A=dom["A 전기화·에너지 기술"][:3], dom_D=dom["D AI 센싱·통신·보안"][:3], dom_K=dom["K 인프라·재료·토목"][:3]))
G = pd.DataFrame(rows); print("[기준(2000-06) 대 2010-14 사양, TRR 포함/제외]"); print(G.to_string(index=False))
G.to_csv("sens_2010.csv", index=False, encoding="utf-8-sig")
b = G[(G.TRR == "포함") & (G.early == "2000-2006") & (G.late == "2019-2025")].iloc[0]
c = G[(G.TRR == "포함") & (G.early == "2010-2014") & (G.late == "2019-2025")].iloc[0]
print(f"\nAI 재배분 비중: 기준 {b.ai_rew:.2f} → 2010-14 {c.ai_rew:.2f} (차 {c.ai_rew-b.ai_rew:+.2f}) | 규칙: |차| ≤ 0.10 & 지배 경로 유지")
print(f"지배 경로(기준→2010-14): 전기화 {b.dom_A}→{c.dom_A}, AI {b.dom_D}→{c.dom_D}, 인프라 {b.dom_K}→{c.dom_K}")
R10 = detail[(True, (2010, 2014), (2019, 2025))]; print("\n[2010-14 대 2019-25 영역별 경로 기여 %p, TRR 포함]"); print(R10[["delta"]+COLS].to_string())
