# -*- coding: utf-8 -*-
# Y. 고등 분석(탐색적): 저자 층 국가 구성, 국가 쌍 공저 네트워크, 저널 통제 국가·토픽, 다양성, 프로필 거리, 인용
# 사용: python3 y_advanced_analysis.py plan | python3 y_advanced_analysis.py run quick | python3 y_advanced_analysis.py run
import sys, json, hashlib, warnings, subprocess, itertools
from pathlib import Path
import numpy as np, pandas as pd
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 120)

MODE = sys.argv[1] if len(sys.argv) > 1 else "plan"
QUICK = "quick" in sys.argv[2:]
COMMIT = True
B = 30 if QUICK else 200

ROOT = Path.home() / "Research/project"
DATA, S0, S1, S2, S3, S7, S8 = ROOT/"analysis_data/final", ROOT/"paper1/00_S0", ROOT/"paper1/01_S1", ROOT/"paper1/02_S2", ROOT/"paper1/03_S3", ROOT/"paper1/07_S7", ROOT/"paper1/08_S8"
PAL = ROOT/"analysis_data/paper_author_long.csv"
Y = ROOT/"paper1/10_Y_advanced"; Y.mkdir(parents=True, exist_ok=True)
now = lambda: pd.Timestamp.now().isoformat(timespec="seconds")
sha_b = lambda b: hashlib.sha256(b).hexdigest(); sha_f = lambda p: sha_b(Path(p).read_bytes())
spec_hash = lambda s: sha_b(json.dumps({k: v for k, v in s.items() if k not in ("sha256", "created", "refs")}, sort_keys=True, ensure_ascii=False).encode())
tf = lambda s: s.astype(str).str.strip().str.lower().isin(["1", "1.0", "true", "t", "yes"])
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
class Halt(Exception): pass
def sec(t): print("\n" + "="*110 + f"\n## {t}\n" + "="*110)
def show(df, n=None, idx=False): print((df if n is None else df.head(n)).round(3).to_string(index=idx))

SPEC = dict(version=1, seed=2026,
    status="탐색적 고등 분석. S7 해시 2a7a1091d7b4, S8 v2 해시 9f59a75d7c63 규칙 불변. 결과 열람 전 계획 동결.",
    focus_countries=["US", "CN", "GB", "CA", "AU", "DE", "NL", "IT", "HK", "KR", "IN", "SG"], top_countries=25,
    min_pair_papers=10, min_mass_rca=10.0, min_mass_div=150.0, rarefy_n=150, rarefy_big_n=5000, js_min_mass=100.0, n_clusters=4,
    modules=["M1 국제공저율(3 정의 x 2 변형)과 저널 고정효과 로짓", "M2 국가 쌍 네트워크(연결 강도, 허브, 커뮤니티, 소득군 간, 남북)",
             "M3 저자 층: 신규 저자 국가 구성, 유지율, 국가 전환 흐름", "M4 저널 통제: 국가 몫 표준화와 저널 내/간 분해",
             "M5 저널 보정 토픽 특화(RCA)와 국가 토픽 변화의 저널 내/간 분해, T-TE 제외 민감도",
             "M6 국가 토픽 다양성(희석 표집)과 프로필 JS 거리(순열 바닥 보정), 군집",
             "M7 인용 백분위(<=2022)의 국가 평균, 국제공저 프리미엄", "M8 집중도의 중국 제외 민감도(희석 표집)"],
    inference="논문 단위 Poisson(1) 부트스트랩, 논문 독립 가정(구간 낙관적), 희석 표집과 다항 바닥은 B회",
    interpretation="소속 국가는 국적이 아님. 서술적 분해이며 인과 아님. 저자는 이름 기준(위험군 제외).")

def plan():
    h = spec_hash(SPEC); p = Y/"Y_0_PLAN.json"; print("Y 계획 해시(예정)", h[:12])
    if p.exists(): print("이미 동결됨:", "동일" if json.loads(p.read_text(encoding="utf-8"))["sha256"] == h else "다름(사후 변경 금지)"); return
    P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
    p.write_text(json.dumps(dict(SPEC, created=now(), sha256=h, refs={"S7": P7["sha256"], "S8v2": P8["sha256"]}), ensure_ascii=False, indent=1), encoding="utf-8")
    (Y/"CHANGELOG_Y.md").write_text(f"# CHANGELOG Y (탐색적)\n\n- {now()} | Y-0 계획 동결(해시 {h[:12]}): 모듈 8종, 표시 기준, 부트스트랩 방식. 결과 열람 전. S7·S8 산출물과 X 단계 결과는 열람한 상태 | Y 설계 | Y 전체\n", encoding="utf-8")
    t = f"Y-0-plan-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
    if COMMIT:
        print("add", git("add", "--", "paper1/10_Y_advanced", "paper1/y_advanced_analysis.py").returncode)
        r = git("commit", "-m", "Y-0 plan freeze (exploratory advanced analysis)"); print("commit", r.returncode, (r.stdout + r.stderr)[:150])
        r = git("tag", "-a", t, "-m", "Y-0 plan"); print("tag", r.returncode, r.stderr.strip())

def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)); return ((c-h)/d, (c+h)/d)
def js_rows(P, Q):
    P, Q = np.atleast_2d(P), np.atleast_2d(Q); M = (P+Q)/2
    def kl(A, Bm):
        with np.errstate(divide="ignore", invalid="ignore"): t = np.where(A > 0, A*np.log2(A/Bm), 0.0)
        return t.sum(1)
    return np.sqrt(np.maximum(0.5*kl(P, M)+0.5*kl(Q, M), 0))

def run():
    p = Y/"Y_0_PLAN.json"
    if not p.exists(): raise Halt("먼저 plan 실행")
    pl = json.loads(p.read_text(encoding="utf-8"))
    if pl["sha256"] != spec_hash(pl) or pl["sha256"] != spec_hash(SPEC): raise Halt("계획 동결 해시와 현재 SPEC이 다릅니다")
    P7 = json.loads((S7/"S7_0_PREREG.json").read_text(encoding="utf-8")); P8 = json.loads((S8/"S8_0_PREREG_v2.json").read_text(encoding="utf-8"))
    assert P7["sha256"] == spec_hash(P7) and P8["sha256"] == spec_hash(P8), "S7/S8 동결 해시 불일치"
    print(f"검증 통과 Y {pl['sha256'][:12]} | S7 {P7['sha256'][:12]} | S8v2 {P8['sha256'][:12]} | QUICK={QUICK} B={B}")
    rng = np.random.default_rng(SPEC["seed"]); saved = {}
    def save(name, df, idx=False): df.to_csv(Y/f"y_{name}{'_QUICK' if QUICK else ''}.csv", index=idx, encoding="utf-8-sig"); saved[name] = len(df)
    PER = {k: tuple(v) for k, v in P7["periods"].items()}; PK = list(PER); YP = {y: k for k, (a, b) in PER.items() for y in range(a, b+1)}; PI = {k: i for i, k in enumerate(PK)}
    UNK = ["UNK", "ZZ_former"]; FOC = SPEC["focus_countries"]; TOPC = SPEC["top_countries"]
    cur = pd.read_csv(S1/"wb_income_current.csv", keep_default_na=False); cur = cur[(cur.income != "INX") & (cur.region != "NA")]
    INC = dict(zip(cur.iso2, cur.income)); NM = dict(zip(cur.iso2, cur.name)); NM.update({"HK": "Hong Kong", "MO": "Macao", "TW": "Taiwan", "KR": "S.Korea", "GB": "UK", "US": "USA"})
    lab = lambda c: f"{c} {str(NM.get(c, ''))[:14]}".strip(); incof = lambda c: INC.get(c, "NOINC")
    # ---------- 데이터 ----------
    F1 = pd.read_csv(DATA/"F1_papers.csv", low_memory=False); F1["pid"] = F1.pid.astype(str)
    exf = S0/"EXCLUDE_PIDS_FROZEN.csv"; log = pd.read_csv(S0/"FREEZE_LOG.csv"); assert sha_f(exf) == log[log.file == exf.name].iloc[-1].sha256, "EXCLUDE 해시 불일치"
    F_all = F1[~F1.pid.isin(set(pd.read_csv(exf, dtype=str, encoding="utf-8-sig").pid))].copy(); F_all = F_all[F_all.year.notna()]; F_all["year"] = F_all.year.astype(int)
    F = F_all[F_all.year >= 2007].copy()
    print("F1 열:", list(F.columns)); print("저널:", sorted(F.venue_short.dropna().unique()))
    pm = S2/"country_mass_long.parquet"; M0 = pd.read_parquet(pm) if pm.exists() else pd.read_csv(S2/"country_mass_long.csv.gz", dtype={"pid": str}); M0["pid"] = M0.pid.astype(str)
    sp_ = P7["main"]; Mk = M0[(M0.scheme == sp_["scheme"]) & (M0.variant == "main") & (M0.year >= 2007)].copy(); Mk["per"] = Mk.year.map(YP); Mk = Mk[~Mk.country.isin(UNK)].dropna(subset=["per"]).reset_index(drop=True)
    venues = sorted(Mk.venue_short.unique()); J = len(venues); VI = {v: i for i, v in enumerate(venues)}
    countries = sorted(Mk.country.unique()); Cn = len(countries); CI = {c: i for i, c in enumerate(countries)}
    TTE = [VI[v] for v in venues if "T-TE" in v or v == "TTE"]; print("T-TE 저널 색인:", [venues[i] for i in TTE], "| 국가", Cn, "저널", J)
    mass_c = Mk.groupby("country").w.sum().sort_values(ascending=False); top = list(mass_c.head(TOPC).index)
    A = pd.read_parquet(S1/"authorship_level.parquet") if (S1/"authorship_level.parquet").exists() else pd.read_csv(S1/"authorship_level.csv.gz")
    A["pid"] = A.pid.astype(str); A["countries"] = A.countries.fillna("")
    Rr = pd.read_csv(S1/"authorship_level_recovered.csv.gz", dtype={"pid": str}); Rr["countries_rec"] = Rr.countries_rec.fillna("")
    A = A.merge(Rr[["pid", "rank", "countries_rec"]], on=["pid", "rank"], how="left"); A["countries_rec"] = A.countries_rec.fillna("")
    A["cs_main"] = A.countries; A["cs_rec"] = np.where((A.countries == "") & (A.countries_rec != ""), A.countries_rec, A.countries)
    A = A.merge(F[["pid", "year", "venue_short"]], on="pid", how="inner"); A["per"] = A.year.map(YP); A = A.dropna(subset=["per"])
    A["n_auth"] = A.groupby("pid")["rank"].transform("size"); A["u_main"] = (A.cs_main == "").astype(int); A["u_rec"] = (A.cs_rec == "").astype(int)
    PM = A.groupby("pid").agg(year=("year", "first"), venue=("venue_short", "first"), per=("per", "first"), n_auth=("n_auth", "first"), unk_main=("u_main", "sum"), unk_rec=("u_rec", "sum"))
    def paper_countries(col):
        s = A[["pid", col]].copy(); s["c"] = s[col].str.split("|"); s = s.explode("c"); return s[(s.c != "") & ~s.c.isin(UNK)][["pid", "c"]].drop_duplicates()
    PC = {v: paper_countries("cs_" + v) for v in ["main", "rec"]}
    for v in PC: PM["nc_" + v] = PC[v].groupby("pid").c.nunique().reindex(PM.index).fillna(0).astype(int)
    print(f"논문 {len(PM):,} | 저자 행 {len(A):,}")

    # =============== M1 국제공저율 ===============
    sec("M1. 국제공저율: 3개 정의 x 2개 변형(복구 전/후), 기간별, Wilson 95%")
    rows = []
    for v in ["main", "rec"]:
        nc = PM["nc_" + v]
        for nm, mk in [("known>=1", nc >= 1), ("저자>=2", (nc >= 1) & (PM.n_auth >= 2)), ("소속 완전", (nc >= 1) & (PM["unk_" + v] == 0))]:
            for pp in PK:
                x = PM[mk & (PM.per == pp)]; k = int((x["nc_" + v] >= 2).sum()); lo, hi = wilson(k, len(x))
                rows.append(dict(variant=v, subset=nm, per=pp, n=len(x), intl_rate=k/len(x) if len(x) else np.nan, lo=lo, hi=hi, mean_countries_if_intl=x.loc[x["nc_" + v] >= 2, "nc_" + v].mean()))
    T = pd.DataFrame(rows); save("intl_rate", T); show(T)
    yr = PM[(PM.nc_main >= 1) & (PM.n_auth >= 2)].groupby("year").apply(lambda d: pd.Series(dict(n=len(d), intl_rate=(d.nc_main >= 2).mean()))); save("intl_rate_yearly", yr, True)
    print("\n[연도별 국제공저율(저자>=2, 복구 전)]\n", yr.round(3).T.to_string())
    try:
        import statsmodels.formula.api as smf
        d = PM[(PM.nc_main >= 1) & (PM.n_auth >= 2)].copy(); d["y"] = (d.nc_main >= 2).astype(int); d["yr"] = d.year-2007; d["logn"] = np.log(d.n_auth)
        out = []
        for nm, dd in [("전체", d), ("소속 완전", d[d.unk_main == 0])]:
            m = smf.logit("y ~ yr + logn + C(venue)", data=dd).fit(disp=0, cov_type="cluster", cov_kwds={"groups": pd.factorize(dd.venue)[0]}); ci = m.conf_int().loc["yr"]
            out.append(dict(sample=nm, n=len(dd), or_per_year=np.exp(m.params["yr"]), lo=np.exp(ci[0]), hi=np.exp(ci[1]), p=m.pvalues["yr"])); 
        L = pd.DataFrame(out); save("intl_logit", L); print("\n[로짓: 국제공저 ~ 연도 + log팀규모 + 저널 고정효과, 저널 군집 SE]\n", L.round(4).to_string(index=False))
    except Exception as e: print("statsmodels 없음/실패:", str(e)[:100])
    pcm = PC["main"].merge(PM[["per", "nc_main", "n_auth", "venue"]], left_on="pid", right_index=True); pcm["intl"] = (pcm.nc_main >= 2).astype(int)
    g = pcm.groupby(["c", "per"]).agg(n=("pid", "size"), intl=("intl", "sum")).reset_index(); g["intl_share"] = g.intl/g.n
    CS = g[g.c.isin(top)].pivot(index="c", columns="per", values="intl_share")[PK]; CS["n_P2025"] = g[g.per == "P2025"].set_index("c").n.reindex(CS.index); CS.index = [lab(c) for c in CS.index]
    save("country_intl_share", CS, True); print("\n[국가별 국제공저 비율(그 국가가 참여한 논문 중, 복구 전)]\n", CS.round(3).to_string())

    # =============== M2 네트워크 ===============
    sec("M2. 국가 쌍 공저 네트워크")
    multi = set(PM.index[PM.nc_main >= 2]); rows = []
    for pid, s in PC["main"][PC["main"].pid.isin(multi)].sort_values("c").groupby("pid").c:
        l = s.tolist(); k = len(l); wt = 1/(k*(k-1)/2)
        for a, b in itertools.combinations(l, 2): rows.append((pid, a, b, wt))
    PD = pd.DataFrame(rows, columns=["pid", "a", "b", "wt"]).merge(PM[["per"]], left_on="pid", right_index=True)
    pairc = PD.groupby(["per", "a", "b"]).agg(n_ab=("pid", "size"), frac=("wt", "sum")).reset_index()
    nn = pcm.groupby(["per", "c"]).size().rename("n_c").reset_index(); Nper = PM[PM.nc_main >= 1].groupby("per").size()
    pairc = pairc.merge(nn.rename(columns={"c": "a", "n_c": "n_a"}), on=["per", "a"]).merge(nn.rename(columns={"c": "b", "n_c": "n_b"}), on=["per", "b"])
    pairc["N"] = pairc.per.map(Nper); pairc["ratio"] = pairc.n_ab*pairc.N/(pairc.n_a*pairc.n_b); pairc["salton"] = pairc.n_ab/np.sqrt(pairc.n_a*pairc.n_b)
    save("pairs_all", pairc[pairc.n_ab >= 3])
    for pp in PK:
        x = pairc[pairc.per == pp].copy(); x["쌍"] = [lab(a) + " - " + lab(b) for a, b in zip(x.a, x.b)]; tot_int = len(set(PD[PD.per == pp].pid))
        print(f"\n[{pp}] 국제공저 논문 {tot_int:,} | 연결 수가 많은 국가 쌍 상위 12")
        show(x.sort_values("n_ab", ascending=False)[["쌍", "n_ab", "salton", "ratio"]], 12)
        print(f"[{pp}] 관측/기대비(ratio) 상위 8 (n_ab >= {SPEC['min_pair_papers']})")
        show(x[x.n_ab >= SPEC["min_pair_papers"]].sort_values("ratio", ascending=False)[["쌍", "n_ab", "ratio", "salton"]], 8)
    print("\n[주요 국가의 파트너 구성: 그 국가의 국제공저 논문 중 파트너 포함 비율(%) 상위 6]")
    prow = []
    for c in ["CN", "US", "GB", "DE", "IN", "KR", "HK", "AU"]:
        for pp in PK:
            ni = g[(g.c == c) & (g.per == pp)].intl.sum()
            if ni < 20: continue
            x = pairc[(pairc.per == pp) & ((pairc.a == c) | (pairc.b == c))].copy(); x["partner"] = np.where(x.a == c, x.b, x.a); x["share"] = x.n_ab/ni
            tp6 = x.sort_values("share", ascending=False).head(6); prow += [dict(country=c, per=pp, partner=r.partner, share=r.share, n_intl=ni) for r in tp6.itertuples()]
            print(f"{c} {pp} (국제공저 {int(ni)}): " + " | ".join(f"{r.partner} {r.share*100:.0f}" for r in tp6.itertuples()))
    save("partner_shares", pd.DataFrame(prow))
    order = ["HIC", "UMC", "LMC", "LIC", "NOINC"]; pairc["ta"] = pairc.a.map(incof); pairc["tb"] = pairc.b.map(incof)
    pairc["type"] = [" - ".join(sorted([x, y], key=order.index)) for x, y in zip(pairc.ta, pairc.tb)]
    it = pairc.groupby(["per", "type"]).frac.sum().unstack(fill_value=0).T[PK]; it = it/it.sum()*100; save("pair_income_types", it, True); print("\n[국제공저 연결의 소득군 조합(분수 가중 %)]\n", it.round(1).to_string())
    pcm["inc"] = pcm.c.map(incof); fl = pcm.assign(h=(pcm.inc == "HIC"), l=pcm.inc.isin(["LMC", "LIC"])).groupby("pid")[["h", "l"]].max().join(PM[["per", "nc_main"]]); rows = []
    for pp in PK:
        x = fl[(fl.per == pp) & fl.l]; n = len(x)
        rows.append(dict(per=pp, n_LMIC_papers=n, domestic_only=(x.nc_main == 1).mean() if n else np.nan, with_HIC_partner=(x.h & (x.nc_main >= 2)).mean() if n else np.nan,
                         intl_without_HIC=((~x.h) & (x.nc_main >= 2)).mean() if n else np.nan, share_of_all_intl_papers_NS=((fl.per == pp) & fl.l & fl.h & (fl.nc_main >= 2)).sum()/max(((fl.per == pp) & (fl.nc_main >= 2)).sum(), 1)))
    NS = pd.DataFrame(rows); save("north_south", NS); print("\n[저소득·중하위소득(LMC/LIC) 국가가 참여한 논문의 공저 구조]\n", NS.round(3).to_string(index=False))
    try:
        import networkx as nx
        rows = []; comm_rows = []
        for pp in PK:
            x = pairc[(pairc.per == pp) & (pairc.n_ab >= 3)]; nodes = nn[(nn.per == pp) & (nn.n_c >= 30)].c; x = x[x.a.isin(nodes) & x.b.isin(nodes)]
            G = nx.Graph(); G.add_weighted_edges_from(zip(x.a, x.b, x.n_ab)); H = G.copy()
            for u, v, d in H.edges(data=True): d["inv"] = 1/d["weight"]
            btw = nx.betweenness_centrality(H, weight="inv"); st = dict(G.degree(weight="weight")); dg = dict(G.degree())
            comms = nx.community.louvain_communities(G, weight="weight", seed=SPEC["seed"]); mod = nx.community.modularity(G, comms, weight="weight")
            tot_st = sum(st.values()); rows.append(dict(per=pp, nodes=G.number_of_nodes(), edges=G.number_of_edges(), density=nx.density(G), modularity=mod, n_comm=len(comms),
                                                        US_strength_share=st.get("US", 0)/tot_st, CN_strength_share=st.get("CN", 0)/tot_st, US_betw=btw.get("US", np.nan), CN_betw=btw.get("CN", np.nan)))
            for ci_, cs_ in enumerate(sorted(comms, key=lambda s: -sum(st[n] for n in s))): comm_rows.append(dict(per=pp, community=ci_, size=len(cs_), top_members=" ".join(sorted(cs_, key=lambda n: -st[n])[:8])))
            print(f"\n[{pp}] 강도(strength) 상위 8:", " | ".join(f"{c} {st[c]:.0f}(차수 {dg[c]})" for c in sorted(st, key=lambda c: -st[c])[:8]))
        NW = pd.DataFrame(rows); save("network_metrics", NW); save("network_communities", pd.DataFrame(comm_rows)); print("\n[네트워크 지표(국가 노드: 기간 내 참여 논문 >= 30, 연결: 공저 >= 3)]\n", NW.round(3).to_string(index=False))
        print("\n[커뮤니티(강도 기준 상위 3개)]\n", pd.DataFrame(comm_rows).groupby("per").head(3).to_string(index=False))
    except Exception as e: print("networkx 없음/실패(pip install networkx):", str(e)[:100])

    # =============== M3 저자 층 ===============
    sec("M3. 저자 층: 신규 저자의 국가 구성, 유지율, 국가 전환(이름 기반, 위험군 제외)")
    pal = pd.read_csv(PAL, usecols=["pid", "author_pos", "name_norm"], dtype={"pid": str}).dropna().drop_duplicates(["pid", "author_pos"])
    first = pal.merge(F_all[["pid", "year"]], on="pid").groupby("name_norm").year.min()
    risk = pd.read_csv(DATA/"F2_risk_names.csv"); RISK = set(risk[tf(risk.ambiguous) | tf(risk.heavy)].name_norm)
    Au = A[["pid", "rank", "n_auth", "cs_main", "per"]].copy(); Au["author_pos"] = Au["rank"]+1; Au = Au.merge(pal, on=["pid", "author_pos"], how="left")
    print(f"이름 매칭 실패 {Au.name_norm.isna().mean():.2%}"); Au = Au.dropna(subset=["name_norm"]); Au = Au[~Au.name_norm.isin(RISK)]
    s = Au.cs_main.where(Au.cs_main != "", "UNK").str.split("|"); k = s.str.len().values
    X = pd.DataFrame({"name": np.repeat(Au.name_norm.values, k), "per": np.repeat(Au.per.values, k), "w": np.repeat(1.0/Au.n_auth.values/k, k), "country": np.concatenate(s.values)}); X = X[~X.country.isin(UNK)]
    AC = X.groupby(["name", "per", "country"], as_index=False).w.sum(); tot = X.groupby(["name", "per"]).w.sum()
    mainc = AC.sort_values("w", ascending=False).drop_duplicates(["name", "per"]).set_index(["name", "per"]).country
    rows, flows = [], []
    for a, b in zip(PK[:-1], PK[1:]):
        ta, tb = tot.xs(a, level="per"), tot.xs(b, level="per"); cont = ta.index.intersection(tb.index); ent = tb.index.difference(ta.index)
        fy = first.reindex(ent).fillna(9999); new_idx = ent[fy.values >= PER[b][0]]; ret_idx = ent.difference(new_idx)
        role = pd.Series("cont", index=tb.index); role.loc[new_idx] = "new"; role.loc[ret_idx] = "ret"
        XB = X[X.per == b].copy(); XB["role"] = XB.name.map(role); mt = XB.groupby(["country", "role"]).w.sum().unstack(fill_value=0).reindex(columns=["cont", "new", "ret"], fill_value=0)
        mt["tot"] = mt.sum(1); sh = mt/mt.sum()
        ma, mb = mainc.xs(a, level="per"), mainc.xs(b, level="per"); ret = pd.Series(ma.index.isin(tb.index), index=ma.index).groupby(ma.values).agg(["mean", "size"])
        sw = (ma.reindex(cont) != mb.reindex(cont)); swr = sw.groupby(ma.reindex(cont).values).mean()
        for c in top:
            if c in mt.index: rows.append(dict(pair=f"{a}->{b}", country=c, mass_b=mt.loc[c, "tot"], new_dependence=mt.loc[c, "new"]/mt.loc[c, "tot"], share_among_new=sh.loc[c, "new"], share_among_cont=sh.loc[c, "cont"],
                                               entrant_premium=sh.loc[c, "new"]/sh.loc[c, "cont"] if sh.loc[c, "cont"] > 0 else np.nan, retention=ret["mean"].get(c, np.nan), n_authors_a=ret["size"].get(c, np.nan), switch_rate_origin=swr.get(c, np.nan)))
        ct = pd.crosstab(ma.reindex(cont).values, mb.reindex(cont).values, rownames=["from"], colnames=["to"]).stack().rename("n").reset_index(); ct = ct[ct["from"] != ct["to"]].sort_values("n", ascending=False).head(15); ct.insert(0, "pair", f"{a}->{b}"); flows.append(ct)
        print(f"\n[{a}->{b}] 계속 {len(cont):,} | 신규 {len(new_idx):,} | 복귀 {len(ret_idx):,} | 전체 국가 전환 비율(계속 저자) {sw.mean():.3f}")
        print("주요 국가 전환 흐름 상위 8(저자 수):", " | ".join(f"{r['from']}->{r.to} {r.n}" for _, r in ct.head(8).iterrows()))
    ENT = pd.DataFrame(rows); save("entrants_country", ENT); save("country_switch_flows", pd.concat(flows))
    for pr in ["P1014->P1519", "P1519->P2025"]:
        x = ENT[ENT.pair == pr].copy(); x["국가"] = x.country.map(lab); print(f"\n[{pr}] 신규 의존도(국가 질량 중 신규 비중), 신규 프리미엄(신규 중 몫/지속 중 몫), 유지율, 출발 국가 전환율"); show(x[["국가", "mass_b", "new_dependence", "entrant_premium", "retention", "switch_rate_origin"]], 25)
    print("※ 이름 기반 동일인 가정, 소속 변화는 이주가 아님(공동 소속·방문 포함).")

    # =============== M4 저널 통제 국가 몫 ===============
    sec("M4. 저널 통제: 국가 몫의 직접 표준화(저널 구성 고정)와 저널 내/간 정확 분해")
    pidc, upid = pd.factorize(Mk.pid); nP = len(upid); perI = Mk.per.map(PI).values; jI = Mk.venue_short.map(VI).values; cI = Mk.country.map(CI).values
    flat = (perI*J + jI)*Cn + cI; wv = Mk.w.values
    def cube_of(v): return np.bincount(flat, weights=wv*v[pidc], minlength=4*J*Cn).reshape(4, J, Cn)
    def shares_std(cube):
        nj = cube.sum(2); s = np.divide(cube, nj[:, :, None], out=np.zeros_like(cube), where=nj[:, :, None] > 0); obs = cube.sum(1)/cube.sum((1, 2))[:, None]; out = {}
        for r in (0, 3):
            std = np.zeros((4, Cn))
            for pp in range(4):
                m = (nj[r] > 0) & (nj[pp] > 0); w = nj[r][m]/nj[r][m].sum(); std[pp] = (w[:, None]*s[pp][m]).sum(0)
            out[r] = std
        return obs, out
    cube0 = cube_of(np.ones(nP)); obs0, std0 = shares_std(cube0); fidx = [CI[c] for c in FOC if c in CI]; bo, b0, b3 = [], [], []
    for _ in range(B):
        o, st_ = shares_std(cube_of(rng.poisson(1.0, nP).astype(float))); bo.append(o[:, fidx]); b0.append(st_[0][:, fidx]); b3.append(st_[3][:, fidx])
    bo, b0, b3 = np.array(bo), np.array(b0), np.array(b3); rows = []
    for ii, ci_ in enumerate(fidx):
        for pp in range(4):
            q = lambda arr: (np.percentile(arr[:, pp, ii], 2.5), np.percentile(arr[:, pp, ii], 97.5))
            rows.append(dict(country=countries[ci_], per=PK[pp], observed=obs0[pp, ci_], obs_lo=q(bo)[0], obs_hi=q(bo)[1], std_ref_P0709=std0[0][pp, ci_], s0_lo=q(b0)[0], s0_hi=q(b0)[1], std_ref_P2025=std0[3][pp, ci_], s3_lo=q(b3)[0], s3_hi=q(b3)[1]))
    ST = pd.DataFrame(rows); save("country_share_standardized", ST); x = ST.copy(); x["국가"] = x.country.map(lab)
    for col in ["observed", "std_ref_P0709", "std_ref_P2025"]: x[col] = (x[col]*100).round(1)
    print("\n[국가 몫(%): 관측 / 저널 구성을 P0709로 고정 / P2025로 고정]  (구간은 CSV)"); print(x.pivot(index="국가", columns="per", values=["observed", "std_ref_P0709", "std_ref_P2025"]).to_string())
    rows = []
    for a, b in zip(PK[:-1], PK[1:]):
        c0, c1 = cube0[PI[a]], cube0[PI[b]]; n0, n1 = c0.sum(1), c1.sum(1); w0, w1 = n0/n0.sum(), n1/n1.sum()
        s0 = np.divide(c0, n0[:, None], out=np.zeros_like(c0), where=n0[:, None] > 0); s1 = np.divide(c1, n1[:, None], out=np.zeros_like(c1), where=n1[:, None] > 0)
        wi = (((w0+w1)/2)[:, None]*(s1-s0)).sum(0); bt = (((s0+s1)/2)*(w1-w0)[:, None]).sum(0); dt = (w1[:, None]*s1).sum(0)-(w0[:, None]*s0).sum(0)
        assert np.abs(wi+bt-dt).max() < 1e-9, "분해 항등식 실패"
        for c in top: i = CI[c]; rows.append(dict(pair=f"{a}->{b}", country=c, delta=dt[i], within_journal=wi[i], between_journal=bt[i], between_share=abs(bt[i])/(abs(wi[i])+abs(bt[i])+1e-15)))
    DJ = pd.DataFrame(rows); save("country_journal_decomp", DJ)
    for pr in ["P0709->P1014", "P1519->P2025"]:
        x = DJ[DJ.pair == pr].copy(); x["국가"] = x.country.map(lab); print(f"\n[{pr}] 국가 몫 변화의 저널 내/간 분해 (%p)"); x[["delta", "within_journal", "between_journal"]] *= 100; show(x[["국가", "delta", "within_journal", "between_journal", "between_share"]], 16)

    # =============== M5 토픽 ===============
    sec("M5. 저널 보정 토픽 특화(RCA)와 국가 토픽 변화의 저널 내/간 분해, T-TE 제외 민감도")
    tops = np.array(sorted(pd.read_csv(S3/"L7_topic_grade.csv").topic.astype(int))); tix = {t: i for i, t in enumerate(tops)}; K = len(tops)
    tp = F[tf(F.has_topic) & F.topic150.notna()][["pid", "title", "topic150"]].reset_index(drop=True); tp["ti"] = tp.topic150.astype(int).map(tix); tp = tp.dropna(subset=["ti"]); tp["ti"] = tp.ti.astype(int)
    try:
        g7 = pd.read_csv(S3/"L7_topic_grade.csv"); gc = [c for c in g7.columns if "grade" in c.lower()]; GR = dict(zip(g7.topic.astype(int), g7[gc[0]])) if gc else {}
    except Exception: GR = {}
    KW = {}
    try:
        from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS
        sw = list(ENGLISH_STOP_WORDS | {"based", "using", "analysis", "study", "approach", "model", "models", "method", "methods", "case", "new", "effects", "impact", "evidence", "data"})
        cv = CountVectorizer(stop_words=sw, min_df=5, max_features=20000, token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z\-]{2,}\b"); Xw = cv.fit_transform(tp.title.fillna("")); voc = np.array(cv.get_feature_names_out())
        pall = np.asarray(Xw.sum(0)).ravel()+1; pall = pall/pall.sum()
        for t, idx in tp.reset_index(drop=True).groupby("ti").indices.items():
            pt = np.asarray(Xw[idx].sum(0)).ravel()+1; pt = pt/pt.sum(); KW[t] = ", ".join(voc[np.argsort(-(pt*np.log(pt/pall)))[:4]])
    except Exception as e: print("키워드 생성 실패:", str(e)[:80])
    tmap = dict(zip(tp.pid, tp.ti)); Mt = Mk.assign(ti=Mk.pid.map(tmap)).dropna(subset=["ti"]); Mt["ti"] = Mt.ti.astype(int)
    tcode = pd.Index(upid).get_indexer(Mt.pid); ft = ((Mt.per.map(PI).values*Cn + Mt.country.map(CI).values)*J + Mt.venue_short.map(VI).values)*K + Mt.ti.values; wt_ = Mt.w.values
    def arr_of(v): return np.bincount(ft, weights=wt_*v[tcode], minlength=4*Cn*J*K).reshape(4, Cn, J, K)
    arr0 = arr_of(np.ones(nP)); print("토픽 배열", arr0.shape, f"질량 {arr0.sum():,.0f}")
    def adj_rca(a, ci_, Msum):
        ac = a[ci_]; tc = ac.sum()
        if tc <= 0: return None
        obs = ac.sum(0)/tc; Mjt = Msum-ac; Mj = Mjt.sum(1); d = Mj > 0; s = np.divide(Mjt, Mj[:, None], out=np.zeros_like(Mjt), where=d[:, None])
        wcj = ac.sum(1)/tc; ww = wcj*d; exp = (ww[:, None]*s).sum(0)/ww.sum() if ww.sum() > 0 else np.full(K, np.nan); overall = Msum.sum(0)/Msum.sum()
        return obs/exp, obs/overall, ac.sum(0), obs, exp
    fci = [CI[c] for c in FOC if c in CI]; res = {}
    for pp in ("P1519", "P2025"):
        a = arr0[PI[pp]]; Ms = a.sum(0); res[pp] = {ci_: adj_rca(a, ci_, Ms) for ci_ in fci}
    boot = {pp: [] for pp in res}
    for _ in range(B):
        ar = arr_of(rng.poisson(1.0, nP).astype(float))
        for pp in res:
            a = ar[PI[pp]]; Ms = a.sum(0); boot[pp].append(np.array([adj_rca(a, ci_, Ms)[0] if adj_rca(a, ci_, Ms) is not None else np.full(K, np.nan) for ci_ in fci]))
    rows = []
    for pp in res:
        bt = np.array(boot[pp]); lo, hi = np.nanpercentile(bt, 2.5, axis=0), np.nanpercentile(bt, 97.5, axis=0)
        for ii, ci_ in enumerate(fci):
            r = res[pp][ci_]
            if r is None: continue
            for t in range(K): rows.append(dict(per=pp, country=countries[ci_], topic=int(tops[t]), grade=GR.get(int(tops[t]), "?"), mass=r[2][t], obs_share=r[3][t], exp_share_journal=r[4][t], adj_rca=r[0][t], lo=lo[ii, t], hi=hi[ii, t], raw_rca=r[1][t], kw=KW.get(t, "")))
    TR = pd.DataFrame(rows); save("topic_adj_rca", TR)
    for c in FOC:
        x = TR[(TR.per == "P2025") & (TR.country == c) & (TR.mass >= SPEC["min_mass_rca"]) & TR.grade.isin(["A", "B"]) & (TR.lo > 1)].sort_values("adj_rca", ascending=False).head(6)
        print(f"\n<{lab(c)}> P2025 저널 보정 특화 토픽(95% 하한 > 1, A·B등급, 질량 >= {SPEC['min_mass_rca']:.0f})")
        for r in x.itertuples(): print(f"  T{r.topic}({r.grade}) adjRCA {r.adj_rca:.2f}[{r.lo:.2f},{r.hi:.2f}] raw {r.raw_rca:.2f} 질량 {r.mass:.0f} | {r.kw}")
    jd = TR[(TR.per == "P2025") & (TR.mass >= SPEC["min_mass_rca"]) & (TR.raw_rca > 1.5) & (TR.lo <= 1)]; print("\n[저널 구성이 만든 특화(raw RCA > 1.5인데 보정 후 구간이 1 포함) 건수]", len(jd), "| 예:", " | ".join(f"{r.country} T{r.topic}" for r in jd.sort_values("raw_rca", ascending=False).head(10).itertuples()))
    def tshare(ac, drop=None):
        ac = ac.copy()
        if drop: ac[drop, :] = 0
        mj = ac.sum(1); w = mj/mj.sum() if mj.sum() > 0 else mj; s = np.divide(ac, mj[:, None], out=np.zeros_like(ac), where=mj[:, None] > 0); return w, s
    rows = []
    for a, b in [("P0709", "P1014"), ("P1014", "P1519"), ("P1519", "P2025")]:
        for ci_ in fci:
            w0, s0 = tshare(arr0[PI[a]][ci_]); w1, s1 = tshare(arr0[PI[b]][ci_]); wi = (((w0+w1)/2)[:, None]*(s1-s0)).sum(0); bt = (((s0+s1)/2)*(w1-w0)[:, None]).sum(0); dt = (w1[:, None]*s1).sum(0)-(w0[:, None]*s0).sum(0)
            assert np.abs(wi+bt-dt).max() < 1e-9
            e0 = tshare(arr0[PI[a]][ci_], TTE); e1 = tshare(arr0[PI[b]][ci_], TTE); dte = (e1[0][:, None]*e1[1]).sum(0)-(e0[0][:, None]*e0[1]).sum(0)
            for t in range(K): rows.append(dict(pair=f"{a}->{b}", country=countries[ci_], topic=int(tops[t]), delta_pp=dt[t]*100, within_pp=wi[t]*100, between_pp=bt[t]*100, between_share=abs(bt[t])/(abs(wi[t])+abs(bt[t])+1e-15), delta_exTTE_pp=dte[t]*100, kw=KW.get(t, "")))
    TD = pd.DataFrame(rows); save("topic_change_decomp", TD)
    for c in FOC:
        x = TD[(TD.pair == "P1519->P2025") & (TD.country == c)]; up, dn = x.sort_values("delta_pp", ascending=False).head(5), x.sort_values("delta_pp").head(5)
        print(f"\n<{lab(c)}> P1519->P2025 토픽 비중 변화(%p): 총 / 저널 내 / 저널 간 / T-TE 제외 총")
        print("  ↑ " + " | ".join(f"T{r.topic} {r.delta_pp:+.2f}/{r.within_pp:+.2f}/{r.between_pp:+.2f}/{r.delta_exTTE_pp:+.2f}" for r in up.itertuples()))
        print("  ↓ " + " | ".join(f"T{r.topic} {r.delta_pp:+.2f}/{r.within_pp:+.2f}/{r.between_pp:+.2f}/{r.delta_exTTE_pp:+.2f}" for r in dn.itertuples()))
    print("\n[T88·T45·T69: 국가별 P1519->P2025 총 / 저널 내 / 저널 간 / T-TE 제외 (%p)]")
    for t in (88, 45, 69):
        x = TD[(TD.pair == "P1519->P2025") & (TD.topic == t)]; print(f"T{t}: " + " | ".join(f"{r.country} {r.delta_pp:+.2f}/{r.within_pp:+.2f}/{r.between_pp:+.2f}/{r.delta_exTTE_pp:+.2f}" for r in x.itertuples()))

    # =============== M6 다양성·거리 ===============
    sec("M6. 국가 토픽 다양성(희석 표집)과 프로필 JS 거리(순열 바닥 보정), 군집")
    cK = arr0.sum(2); N = SPEC["rarefy_n"]; rows = []
    for c in top[:15]:
        for pp in PK:
            m = cK[PI[pp], CI[c]]; tm = m.sum()
            if tm < SPEC["min_mass_div"]: continue
            dr = rng.multinomial(N, m/tm, size=B)/N; H = -np.where(dr > 0, dr*np.log(np.where(dr > 0, dr, 1)), 0).sum(1); hh = (dr**2).sum(1)
            rows.append(dict(country=c, per=pp, mass=tm, eff_topics=np.exp(np.median(H)), eff_lo=np.exp(np.percentile(H, 2.5)), eff_hi=np.exp(np.percentile(H, 97.5)), hhi=np.median(hh)))
    DV = pd.DataFrame(rows); save("topic_diversity_rarefied", DV); x = DV.pivot(index="country", columns="per", values="eff_topics"); x.index = [lab(c) for c in x.index]; print(f"[토픽 유효수(exp Shannon), 논문 {N}편으로 희석 표집 중앙값]\n", x.round(1).to_string())
    def js_corr(ma, mb, Bn):
        na, nb = int(round(ma.sum())), int(round(mb.sum())); pa, pb = ma/ma.sum(), mb/mb.sum(); pool = (ma+mb)/(ma+mb).sum(); obs = js_rows(pa, pb)[0]
        fl_ = js_rows(rng.multinomial(na, pool, size=Bn)/na, rng.multinomial(nb, pool, size=Bn)/nb); return obs, np.median(fl_), (fl_ >= obs).mean()
    rows = []
    for pp in PK:
        for a_, b_ in [("US", "CN"), ("US", "GB"), ("US", "DE"), ("CN", "KR"), ("CN", "IN"), ("CN", "HK"), ("GB", "DE")]:
            ma, mb = cK[PI[pp], CI[a_]], cK[PI[pp], CI[b_]]
            if min(ma.sum(), mb.sum()) < SPEC["js_min_mass"]: continue
            o, f_, pv = js_corr(ma, mb, B); rows.append(dict(per=pp, a=a_, b=b_, js=o, floor=f_, js_corrected=o-f_, p=pv))
    JS = pd.DataFrame(rows); save("js_pairs", JS); print("\n[JS 거리(base 2): 관측, 표본 크기 바닥, 보정값, 바닥 >= 관측 확률]\n", JS.round(3).to_string(index=False))
    cl = [c for c in top[:15] if cK[PI["P2025"], CI[c]].sum() >= SPEC["js_min_mass"]]; D = np.zeros((len(cl), len(cl)))
    for i, j in itertools.combinations(range(len(cl)), 2): o, f_, _ = js_corr(cK[3, CI[cl[i]]], cK[3, CI[cl[j]]], max(B//2, 20)); D[i, j] = D[j, i] = max(o-f_, 0)
    save("js_matrix_P2025", pd.DataFrame(D, index=cl, columns=cl), True); labs = fcluster(linkage(squareform(D), "average"), SPEC["n_clusters"], "maxclust")
    print("\n[P2025 토픽 프로필 군집(평균 연결, 보정 JS, k=%d)]" % SPEC["n_clusters"]); [print(f"  군집 {k}: " + " ".join(c for c, l in zip(cl, labs) if l == k)) for k in sorted(set(labs))]

    # =============== M7 인용 ===============
    sec("M7. 인용 백분위(연도x저널 내, 논문 연도 <= 2022): 국가 평균과 국제공저 프리미엄")
    citc = [c for c in F.columns if "cit" in c.lower()]; print("인용 후보 열:", citc)
    if citc:
        cc = "cited_by_count" if "cited_by_count" in F.columns else citc[0]; print("사용 열:", cc)
        Fc = F[F.year <= 2022][["pid", "year", "venue_short", cc]].copy(); Fc[cc] = pd.to_numeric(Fc[cc], errors="coerce"); Fc = Fc.dropna(); Fc["pct"] = Fc.groupby(["year", "venue_short"])[cc].rank(pct=True)
        pct = dict(zip(Fc.pid, Fc.pct)); Mc = Mk.assign(pct=Mk.pid.map(pct)).dropna(subset=["pct"]); cpi = Mc.pid.map(dict(zip(upid, range(nP)))).values; keyc = Mc.country.map(CI).values*4+Mc.per.map(PI).values
        def cm(v): return np.bincount(keyc, weights=Mc.w.values*v[cpi]*Mc.pct.values, minlength=Cn*4)/np.maximum(np.bincount(keyc, weights=Mc.w.values*v[cpi], minlength=Cn*4), 1e-12)
        o = cm(np.ones(nP)); bs = np.array([cm(rng.poisson(1.0, nP).astype(float)) for _ in range(B)]); rows = []
        for c in top[:15]:
            for pp in PK:
                k_ = CI[c]*4+PI[pp]; n = Mc[(Mc.country == c) & (Mc.per == pp)].w.sum()
                if n >= 30: rows.append(dict(country=c, per=pp, mass=n, mean_pct=o[k_], lo=np.percentile(bs[:, k_], 2.5), hi=np.percentile(bs[:, k_], 97.5)))
        CP = pd.DataFrame(rows); save("country_citation_pct", CP); x = CP.pivot(index="country", columns="per", values="mean_pct"); x.index = [lab(c) for c in x.index]; print("[국가 평균 인용 백분위(0.5=저널·연도 평균). P2025는 2020~22년 논문만]\n", x.round(3).to_string())
        fl2 = fl.join(PM[["year", "venue", "n_auth"]]); fl2 = fl2.join(Fc.set_index("pid").pct, how="inner"); fl2["intl"] = (fl2.nc_main >= 2).astype(int); fl2["ns"] = (fl2.h & fl2.l & (fl2.nc_main >= 2)).astype(int); fl2["logn"] = np.log(fl2.n_auth)
        print("\n[기간별 평균 인용 백분위: 국내 / 국제공저 / 남북 공저]"); print(fl2.groupby(["per", "intl"]).pct.mean().unstack().round(3).to_string()); print(fl2[fl2.ns == 1].groupby("per").pct.mean().round(3).to_dict())
        try:
            import statsmodels.formula.api as smf
            m = smf.ols("pct ~ intl + ns + logn + C(venue) + C(year)", data=fl2).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(fl2.venue)[0]}); ci = m.conf_int()
            O = pd.DataFrame({"coef": m.params[["intl", "ns", "logn"]], "lo": ci.loc[["intl", "ns", "logn"]][0], "hi": ci.loc[["intl", "ns", "logn"]][1], "p": m.pvalues[["intl", "ns", "logn"]]}); save("citation_ols", O, True)
            print("\n[OLS: 인용 백분위 ~ 국제공저 + 남북공저 + log팀규모 + 저널·연도 고정효과, 저널 군집 SE]\n", O.round(4).to_string())
        except Exception as e: print("OLS 실패:", str(e)[:100])
    else: print("인용 열이 없어 건너뜀(F1에 인용 수 열을 확인하세요).")

    # =============== M8 집중도 ===============
    sec("M8. 집중도의 중국 제외 민감도(희석 표집)")
    nmin = int(min(SPEC["rarefy_big_n"], min(Mk[Mk.per == p].w.sum() for p in PK))); rows = []
    for pp in PK:
        m = Mk[Mk.per == pp].groupby("country").w.sum()
        for nm, ex in [("전체", []), ("중국 제외", ["CN"]), ("중국·미국 제외", ["CN", "US"])]:
            v = m.drop([c for c in ex if c in m.index]); p_ = (v/v.sum()).values; dr = rng.multinomial(nmin, p_, size=B)/nmin; hh = (dr**2).sum(1); t5 = -np.sort(-dr, axis=1)[:, :5].sum(1)
            rows.append(dict(per=pp, set=nm, n_draw=nmin, hhi=np.median(hh), hhi_lo=np.percentile(hh, 2.5), hhi_hi=np.percentile(hh, 97.5), eff_countries=np.median(1/hh), top5=np.median(t5), n_countries=(v > 0).sum()))
    CC = pd.DataFrame(rows); save("concentration_sensitivity", CC); print(f"[희석 표집 N={nmin}]\n", CC.round(4).to_string(index=False))

    meta = dict(at=now(), quick=QUICK, B=B, plan_sha=pl["sha256"], s7=P7["sha256"], s8v2=P8["sha256"], tables=saved, outputs={f.name: sha_f(f) for f in sorted(Y.glob("y_*.csv"))})
    (Y/f"Y_meta{'_QUICK' if QUICK else ''}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    if not QUICK:
        with (Y/"CHANGELOG_Y.md").open("a", encoding="utf-8") as f: f.write(f"- {now()} | Y 본 실행(계획 해시 {pl['sha256'][:12]}, B={B}): 모듈 8종 실행, 계획 변경 없음. 탐색적 | Y | 본문 보완\n")
        if COMMIT:
            t = f"Y-results-{pd.Timestamp.now().strftime('%Y-%m-%d')}"
            if git("tag", "-l", t).stdout.strip(): print("태그 이미 있음", t)
            else:
                print("add", git("add", "--", "paper1/10_Y_advanced", "paper1/y_advanced_analysis.py").returncode); r = git("commit", "-m", "Y results (plan frozen)"); print("commit", r.returncode, (r.stdout + r.stderr)[:120]); r = git("tag", "-a", t, "-m", "Y results"); print("tag", r.returncode, r.stderr.strip())
    print("\n저장:", saved)

try: {"plan": plan, "run": run}[MODE]()
except Halt as e: print(f"중단: {e}")
