import numpy as np, pandas as pd
src = open("sens_boot.py", encoding="utf-8").read()
exec(src[:src.index("# (1)")])                      # DOMS, F1, paths 재사용(수정 없음)
J = pd.read_csv("journal_founding.csv"); J["f"] = pd.to_numeric(J.founded, errors="coerce")
J["basis"] = np.where(J.f.notna(), J.get("verification_status", "provisional"), "대체(첫 관측)"); J["f"] = J.f.fillna(J.first_obs); fy = J.set_index("venue_short").f
pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda x: f"{x:.2f}")
rows = []
for w0 in EARLY:
    w1 = (2019, 2025)
    A0, A1 = F1[F1.year.between(*w0)], F1[F1.year.between(*w1)]
    sh = lambda A: A.dom.value_counts(normalize=True).reindex(DOMS).fillna(0)
    V0, V1 = A0.venue_short.value_counts(), A1.venue_short.value_counts(); T1 = V1/len(A1)
    new = V1.index.difference(V0.index); Sb = (sh(A0)+sh(A1))/2
    cat = {v: ("A" if fy.get(v, 9999) > w0[1] else "B") for v in new}
    print(f"\n[초기 창 {w0}] 신규 {len(new)}개 | A: {sorted(v for v in new if cat[v]=='A')} | B: {sorted(v for v in new if cat[v]=='B')}")
    contrib = {v: T1[v]*(sh(A1[A1.venue_short == v])-Sb)*100 for v in new}
    for c in "AB":
        s = sum((contrib[v] for v in new if cat[v] == c), 0*Sb); s.index = DOMS
        rows.append(dict(early=f"{w0[0]}-{w0[1]}", cat=c, n_journals=sum(1 for v in new if cat[v] == c), mass_pct=sum(T1[v] for v in new if cat[v] == c)*100,
                         electrification=s["A 전기화·에너지 기술"], ai_sensing=s["D AI 센싱·통신·보안"], infra=s["K 인프라·재료·토목"], all_abs=s.abs().sum()))
    if w0 == EARLY[0]:
        e = pd.Series({v: contrib[v]["A 전기화·에너지 기술"] if False else contrib[v].loc["A 전기화·에너지 기술"] for v in new}).sort_values(ascending=False)
        print("전기화 신규 진입 항의 저널별 기여(%p, 상위 6):"); print(e.head(6).to_string())
R = pd.DataFrame(rows); print("\n[신규 저널 진입 항의 A/B 분리 (%p)]"); print(R.to_string(index=False)); R.to_csv("founding_split.csv", index=False, encoding="utf-8-sig")
print("\n창간 연도 출처:", J.basis.value_counts().to_dict())
