import numpy as np, pandas as pd, time
from pathlib import Path
FIN = Path("./analysis_data/final")
B = 300; rng = np.random.default_rng(20261219); t0 = time.time()
W0, W1 = (2000, 2006), (2019, 2025)

F1 = pd.read_csv(FIN / "F1_papers.csv", usecols=["pid", "year", "venue_short", "topic150"])
F1 = F1.dropna(subset=["topic150", "venue_short"])
F1 = F1[F1.year.between(2000, 2025)].copy()
F1["k"] = F1.topic150.astype(int)
yrs = np.arange(2000, 2026); K = int(F1.k.max()) + 1
N = np.zeros((len(yrs), K))
for (y, k), c in F1.groupby(["year", "k"]).size().items(): N[y - 2000, k] = c
ny = N.sum(1); P = N / ny[:, None]
print(f"논문 {len(F1):,} | 토픽 {K} | 저널 {F1.venue_short.nunique()}")

def slope(Pm):  # 비중 ~ 연도 OLS 기울기 (연당 %p)
    x = yrs - yrs.mean()
    return (x[:, None] * (Pm - Pm.mean(0))).sum(0) / (x ** 2).sum() * 100

sl = slope(P)
bs = np.array([slope(np.vstack([rng.multinomial(int(n), p) for n, p in zip(ny, P)]) / ny[:, None]) for _ in range(B)])
lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)

def win(a, b): m = (F1.year >= a) & (F1.year <= b); return F1[m]
A0, A1 = win(*W0), win(*W1)
S0 = np.bincount(A0.k, minlength=K) / len(A0); S1 = np.bincount(A1.k, minlength=K) / len(A1)
d = S1 - S0
# M4: 두 창 모두 있는 저널의 저널 내 항 vs 나머지(저널 구성 이동 + 저널 진입/이탈)
V0 = A0.groupby("venue_short").size(); V1 = A1.groupby("venue_short").size()
common = V0.index.intersection(V1.index)
T0, T1 = V0 / len(A0), V1 / len(A1)
Tb = (T0.reindex(common) + T1.reindex(common)) / 2
within = np.zeros(K)
for v in common:
    s0 = np.bincount(A0[A0.venue_short == v].k, minlength=K) / V0[v]
    s1 = np.bincount(A1[A1.venue_short == v].k, minlength=K) / V1[v]
    within += Tb[v] * (s1 - s0)
between = d - within   # 저널 구성 이동 + 저널 진입/이탈 (정확 항등식: within + between = d)

pk = pd.DataFrame(P).rolling(3, center=True, min_periods=1).mean().values.argmax(0) + 2000
cls = np.where(lo > 0, "상승", np.where(hi < 0, "하락", "안정"))
late_vs_peak = P[-3:].mean(0) / np.maximum(P.max(0), 1e-12)
cls = np.where((cls == "안정") & (pk >= 2006) & (pk <= 2018) & (late_vs_peak < 0.7), "정점후감소", cls)
R = pd.DataFrame(dict(topic=range(K), share_early=S0, share_late=S1, delta=d, within_common=within, between_incl_entry=between,
                      between_frac=np.where(np.abs(d) > 1e-9, between / d, np.nan), slope_pp_per_yr=sl, lo=lo, hi=hi, peak_year=pk, 유형=cls))
R = R[R.share_early + R.share_late > 0]
R.to_csv("m2m4_topics.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 200); pd.set_option("display.float_format", lambda x: f"{x:.4f}")
print("\n유형별 토픽 수:", R.유형.value_counts().to_dict())
print("\n[상승 상위 10: 기울기]"); print(R.nlargest(10, "slope_pp_per_yr")[["topic","share_early","share_late","slope_pp_per_yr","lo","hi","between_frac"]].to_string(index=False))
print("\n[하락 상위 10]"); print(R.nsmallest(10, "slope_pp_per_yr")[["topic","share_early","share_late","slope_pp_per_yr","lo","hi","between_frac"]].to_string(index=False))
top = R.reindex(R.delta.abs().sort_values(ascending=False).index).head(25)
print(f"\n변화 폭 상위 25개 토픽의 저널 구성 비중 중앙값: {top.between_frac.median():.2f}")
print(f"공통 저널 {len(common)}개 | 완료 {time.time()-t0:.0f}s")