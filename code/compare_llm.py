import pandas as pd, numpy as np
A = pd.read_csv("coderA_out.csv", dtype=str).set_index("pid"); B = pd.read_csv("coderB_out.csv", dtype=str).set_index("pid")
ids = A.index.intersection(B.index); a, b = A.loc[ids, "transport_system_target"], B.loc[ids, "transport_system_target"]
cats = ["아니오", "예", "불명"]; T = pd.crosstab(a, b).reindex(index=cats, columns=cats, fill_value=0)
print(T.to_string()); p = T.values/T.values.sum(); po = np.trace(p); pe = (p.sum(1)*p.sum(0)).sum()
print(f"일치율 {po:.2f} | kappa {(po-pe)/(1-pe):.2f}")
d = pd.DataFrame({"A": a, "B": b, "rA": A.loc[ids, "reason"], "rB": B.loc[ids, "reason"]}); print(d[d.A != d.B].to_string())
for f in ("tte_sample_for_coding.csv", "others_sample_for_coding.csv"):
    D = pd.read_csv(f, dtype=str).fillna(""); D["llmA"] = D.pid.map(A.transport_system_target).fillna(""); D["llmB"] = D.pid.map(B.transport_system_target).fillna("")
    D.to_csv(f.replace(".csv", "_llm.csv"), index=False, encoding="utf-8-sig")
    k = "stratum" if "stratum" in D else "venue_short"; x = D[D.llmA != ""]
    print(f, "\n", pd.crosstab(x[k], x.llmA, normalize="index").round(2).to_string(), "\n", pd.crosstab(x[k], x.llmB, normalize="index").round(2).to_string())
