import sys, pandas as pd, numpy as np
f = sys.argv[1] if len(sys.argv) > 1 else "tte_sample_for_coding.csv"
D = pd.read_csv(f, dtype=str).fillna("")
col = "transport_system_target"; c1, c2 = f"coder1_{col}", f"coder2_{col}"
ok = {"예", "아니오", "불명"}
bad = D[(D[c1] != "") & ~D[c1].isin(ok)]
if len(bad): sys.exit(f"coder1 값 오류 {len(bad)}행: 예/아니오/불명만 허용")
done = D[D[c1] != ""]; print(f"코딩 완료 {len(done)} / {len(D)}편")
if len(done) == 0: sys.exit("coder1 열이 비어 있습니다.")
if "stratum" in done:
    t = pd.crosstab(done.stratum, done[c1]); t["n"] = t.sum(axis=1)
    for c in ok:
        if c not in t: t[c] = 0
    t["예 비율"] = (t["예"]/t["n"]).round(2); print("\n[층별 교통 시스템 대상]"); print(t.to_string())
v = done[c1].value_counts(); print("\n[전체]", {k: f"{n} ({n/len(done):.0%})" for k, n in v.items()})
st = f"coder1_study_type"
if st in done and (done[st] != "").any(): print("\n[연구 유형]"); print(done[done[st] != ""][st].value_counts().to_string())
b = D[(D[c1] != "") & (D[c2] != "")]
if len(b) >= 10:
    cats = sorted(ok); p = np.array([[((b[c1] == i) & (b[c2] == j)).sum() for j in cats] for i in cats], float); p /= p.sum()
    po = np.trace(p); pe = (p.sum(1)*p.sum(0)).sum(); print(f"\n두 코더 일치 {len(b)}편 | 일치율 {po:.2f} | κ {(po-pe)/(1-pe) if pe < 1 else float('nan'):.2f}")
else: print("\ncoder2 중복 코딩 10편 미만: κ 생략")
