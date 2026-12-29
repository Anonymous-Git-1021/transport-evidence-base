import pandas as pd, numpy as np

rng = np.random.default_rng(20261028)
NPERM = 1000
tf = {"true": 1, "false": 0, "1": 1, "0": 0, "1.0": 1, "0.0": 0}
d = pd.read_csv("exposure_coding_FROZEN_draft.csv")
d = d[d.grade.isin(["high", "mid", "low"])]
score = d.set_index("topic").score

m = pd.read_csv("paper1.5/paper_master.csv", usecols=["pid", "year", "topic_id", "is_fixed14", "has_topic"],
                keep_default_na=False, low_memory=False)
m["year"] = pd.to_numeric(m.year, errors="coerce")
m["pid"] = m.pid.astype(str)
m["fx"] = pd.to_numeric(m.is_fixed14.astype(str).str.lower().map(tf), errors="coerce") == 1
m["ht"] = pd.to_numeric(m.has_topic.astype(str).str.lower().map(tf), errors="coerce") == 1
m["topic_id"] = pd.to_numeric(m.topic_id, errors="coerce")
m = m[m.fx & m.ht & m.topic_id.notna() & m.year.between(2011, 2019)].copy()
m["year"] = m.year.astype(int)
m["topic_id"] = m.topic_id.astype(int)
fxp = set(m.pid)
Nt = m.groupby("year").size()

# H1 패널: 토픽 x 연도 전체 격자(0편 포함)
tops1 = sorted(score.index)
cnt = m[m.topic_id.isin(tops1)].groupby(["topic_id", "year"]).size().unstack(fill_value=0).reindex(
    index=tops1, columns=range(2011, 2020), fill_value=0)
h1 = cnt.stack().rename("n").reset_index()
h1.columns = ["topic_id", "year", "n"]
h1["y"] = np.log((h1.n + .5) / h1.year.map(Nt))
prior1 = cnt.loc[:, 2011:2014].mean(axis=1)

# H2 패널
ap = pd.read_csv("paper1.5/author_paper_long.csv", usecols=["pid", "year", "topic_id", "new_g3"],
                 keep_default_na=False, low_memory=False)
ap["pid"] = ap.pid.astype(str)
ap["year"] = pd.to_numeric(ap.year, errors="coerce")
ap = ap[ap.pid.isin(fxp) & ap.year.between(2011, 2019)].copy()
ap["year"] = ap.year.astype(int)
ap["topic_id"] = pd.to_numeric(ap.topic_id, errors="coerce")
ap["new"] = pd.to_numeric(ap.new_g3.astype(str).str.lower().map(tf), errors="coerce")
ap = ap.dropna(subset=["topic_id", "new"])
ap["topic_id"] = ap.topic_id.astype(int)
ap = ap[ap.topic_id.isin(score.index)]
c = ap.groupby(["topic_id", "year"]).agg(slots=("new", "size"), new=("new", "sum")).reset_index()
c["old"] = c.slots - c.new
c = c[c.slots >= 10].copy()
c["y"] = np.log(c.new + .5) - np.log(c.old + .5)
prior2 = c[c.year <= 2014].groupby("topic_id").slots.mean()

def strata(tops, prior):
    p = pd.Series(prior).reindex(tops).fillna(0).values
    return pd.qcut(pd.Series(p).rank(method="first"), 3, labels=False).values

def one(panel, prior, T, trend, nperm=NPERM):
    p = panel[panel.year <= T + 2]
    tops = sorted(p.topic_id.unique())
    S = score.reindex(tops).values.astype(float)
    st = strata(tops, prior)
    ti = p.topic_id.map({t: i for i, t in enumerate(tops)}).values
    yrs = sorted(p.year.unique())
    yi = p.year.map({y: i for i, y in enumerate(yrs)}).values
    K = len(tops)
    F = np.c_[np.eye(K)[ti], np.eye(len(yrs))[yi][:, 1:]]
    if trend:
        F = np.c_[F, np.eye(K)[ti] * (yi - yi.mean())[:, None]]
    Pm = np.linalg.pinv(F)
    yv = p.y.values
    yr = yv - F @ (Pm @ yv)
    post = (p.year.values >= T)
    def beta(Sv):
        x = Sv[ti] * post
        xr = x - F @ (Pm @ x)
        den = xr @ xr
        return (xr @ yr) / den if den > 1e-12 else np.nan
    b = beta(S)
    pm = []
    for _ in range(nperm):
        Sp = S.copy()
        for g in range(3):
            ix = np.where(st == g)[0]
            Sp[ix] = rng.permutation(S[ix])
        pm.append(beta(Sp))
    pm = np.array(pm); pm = pm[~np.isnan(pm)]
    return f"{b:+.3f} ({(1 + np.sum(np.abs(pm) >= abs(b))) / (1 + len(pm)):.2f})"

rows = []
for name, panel, prior in [("H1 ln비중", h1, prior1), ("H2 contrast", c, prior2)]:
    for trend in (False, True):
        for T in (2015, 2016, 2017):
            rows.append((name, "추세" if trend else "FE", T, one(panel, prior, T, trend)))
t = pd.DataFrame(rows, columns=["outcome", "spec", "T", "bp"])
print(f"[고정 14, 3년 창 위약, nperm={NPERM}, seed=20261028] 토픽 수 H1: {len(tops1)}  H2: {c.topic_id.nunique()}")
print(t.pivot(index=["outcome", "spec"], columns="T", values="bp").to_string())
