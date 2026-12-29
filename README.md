# Reading shifts in the transport policy evidence base

## Contents

- [Summary](#summary)
- [Research questions](#research-questions)
- [Data](#data)
- [Policy-linked research domains](#policy-linked-research-domains)
- [Methods](#methods)
- [Main results](#main-results)
- [Robustness and validation](#robustness-and-validation)
- [Using the results for monitoring](#using-the-results-for-monitoring)
- [Scope conditions](#scope-conditions)
- [Repository layout](#repository-layout)
- [Quick start](#quick-start)
- [Figure map](#figure-map)
- [Table map](#table-map)
- [Data dictionary](#data-dictionary)
- [Script reference](#script-reference)
- [Provenance](#provenance)
- [Full file tree](#full-file-tree)

## Summary

Transport policy draws on research spanning safety, efficiency, infrastructure, environment, energy
and equity. This study asks how the research shares of 12 policy-linked domains changed during
2000–2025, and through which publication pathways each change was recorded. Similar increases in
aggregate shares can arise through different pathways: electrification and energy (+9.50 pp) grew
mainly through newly observed journals (7.01 pp), whereas new mobility and accessibility (+7.27 pp)
grew mainly within existing journals (5.48 pp).

The study contributes (1) pathway evidence for 12 domains, (2) an explicit scope of interpretation
across temporal form, journal set and attribution unit, and (3) a three-check monitoring protocol.

## Research questions

| | Question | Dimension |
|---|---|---|
| RQ1 | How did domain shares change, and is the change better read as a shift at a specific time or as a gradual trend? | Time |
| RQ2 | How much of each change is recorded within existing journals, through reweighting among them, or through newly observed journals? | Organization |
| RQ3 | How does the reading of scholarly contribution differ across author, author × journal group and author × journal units? | Individual |

## Data

### Sample flow

| Stage | Papers | Definition |
|---|---|---|
| Collected | 111,685 | OpenAlex records of the 34 journals |
| After cleaning | 111,416 | 269 contaminated records excluded by a frozen rule |
| Analysis window 2000–2025 | 91,794 | Year filter |
| Topic assigned | 76,984 (83.9%) | Embedding-based topic |
| Domain decomposition | 76,605 | Pre-cleaning file (77,030 with topic), topic 49 excluded |
| Baseline turnover sample | 255,354 author–paper rows; 93,763 authors | High-ambiguity names excluded |

2025 is a partial year.

### Journals

Sixteen journals appear in both comparison windows (2000–06 and 2019–25), 18 are newly observed in
the late window, and 14 are represented throughout (fixed-14). Entry means first observation in the
data, which may differ from the founding year. Record counts are before cleaning.

| Journal | Records | First observed | Founded | In fixed-14 |
|---|---|---|---|---|
| TRR | 22,804 | 2000 | 1963 | yes |
| T-ITS | 10,604 | 2000 | 2000 | yes |
| AAP | 6,926 | 2000 | 1969 | yes |
| TR-C | 4,541 | 2000 | 1993 | yes |
| TR-D | 4,414 | 2000 | 1996 | yes |
| TR-A | 4,223 | 2000 | 1979 | yes |
| TR-E | 3,744 | 2000 | 1997 | yes |
| T-TE | 3,733 | 2015 | 2015 |  |
| JTG | 3,490 | 2000 | 1993 | yes |
| TR-F | 3,414 | 2000 | 1998 | yes |
| TranspPol | 3,376 | 2000 | 1993 | yes |
| TR-B | 2,883 | 2000 | 1979 | yes |
| CACIE | 1,960 | 2000 | 1986 | yes |
| T-IV | 1,952 | 2016 | 2016 |  |
| TRIP | 1,633 | 2019 | 2019 |  |
| TransSci | 1,386 | 2000 | 1967 | yes |
| RTBM | 1,236 | 2011 | 2011 |  |
| TranspRev | 1,140 | 2000 | 1981 | yes |
| TBS | 1,116 | 2014 | 2014 |  |
| IJST | 983 | 2007 | 2007 |  |
| VT Mag | 970 | 2006 | 2006 |  |
| ITS Mag | 777 | 2009 | 2009 |  |
| ETRR | 731 | 2008 | 2009 |  |
| JTTE | 675 | 2014 | 2014 |  |
| IJTST | 659 | 2012 | 2012 |  |
| JPT | 618 | 2000 | 1996 |  |
| eTransp | 458 | 2019 | 2019 |  |
| OJ-ITS | 362 | 2020 | 2020 |  |
| AMAR | 275 | 2013 | 2014 |  |
| GEIT | 223 | 2022 | 2022 |  |
| RailEng | 204 | 2020 | 2013 |  |
| CommTR | 181 | 2021 | 2021 |  |
| JUM | 167 | 2021 | 2021 |  |
| JICV | 138 | 2018 | 2018 |  |

## Policy-linked research domains

Topics come from MiniBatchKMeans (K = 150, `n_init` = 3, seed 0, batch size 4096) on SPECTER2
(`allenai/specter2_base`, 768 dimensions) embeddings of title and abstract (or title alone),
distributed by Transport Atlas. 149 topics are observed in the window. Topic 49, a composite
cluster, is excluded from the domain analysis, leaving 148 topics in 12 domains. The grouping was
built after inspecting results and is therefore treated as interpretive (exploratory status).

| Code | Domain | Policy issue | Topics (n) | Topic IDs |
|---|---|---|---|---|
| A | Electrification & energy | Energy, environment | 11 | 88, 125, 45, 120, 39, 12, 54, 115, 55, 85, 148 |
| B | EV charging & adoption | Energy, infrastructure, environment | 4 | 50, 1, 44, 118 |
| C | Automated & connected | Efficiency, safety | 13 | 66, 133, 77, 37, 131, 17, 21, 57, 122, 68, 112, 91, 51 |
| D | AI sensing, comms & security | Efficiency, safety | 15 | 29, 15, 139, 127, 149, 5, 99, 20, 58, 38, 53, 130, 28, 105, 113 |
| E | Data-driven prediction | Efficiency | 6 | 69, 22, 9, 42, 7, 110 |
| F | New mobility & accessibility | Equity and accessibility | 9 | 123, 33, 48, 8, 4, 129, 36, 76, 144 |
| G | Behavior, demand & policy | Demand management, policy evaluation | 18 | 47, 75, 87, 100, 143, 101, 73, 94, 59, 97, 27, 140, 3, 0, 92, 16, 116, 23 |
| H | Safety & driver | Safety | 19 | 30, 52, 11, 145, 35, 138, 64, 63, 117, 132, 86, 83, 40, 108, 135, 61, 67, 78, 2 |
| I | Traffic flow, signals & networks | Efficiency | 11 | 107, 10, 137, 104, 119, 13, 141, 46, 90, 56, 147 |
| J | Freight, maritime, air & rail | Economic development | 14 | 79, 95, 81, 98, 121, 41, 124, 62, 65, 111, 74, 128, 70, 80 |
| K | Infrastructure & materials | Infrastructure | 21 | 84, 106, 26, 31, 43, 136, 14, 6, 96, 60, 146, 93, 102, 103, 109, 89, 32, 126, 25, 72, 24 |
| L | Resilience, environment & pandemic | Environment | 7 | 134, 82, 34, 19, 114, 142, 71 |

## Methods

### Temporal change (RQ1)

Yearly topic distributions are compared with the Jensen–Shannon divergence. Break years come from
contiguity-constrained clustering of square-root-transformed distributions (minimum segment 3 years,
candidate years 2003–2023, penalty c = 1, sensitivity c ∈ {0.5, 1, 2}). Two properties are read
separately: **location stability** (how often resampling recovers a break within ±1 year) and
**form** (whether the change is distinguishable from null models with gradual trends, N0–N3b).
The prespecified criterion for a discrete break requires p < 0.05 against both N1 and N2.

### Journal pathways (RQ2)

The share change of domain *d* uses midpoint weighting (Griliches and Regev, 1995):

$$\Delta S_d=\sum_{v\in C}\bar T_v\,\Delta S_{v,d}+\sum_{v\in C}\Delta T_v\,(\bar S_{v,d}-\bar S_d)+\sum_{v\in N}T_{1,v}\,(S_{1,v,d}-\bar S_d)$$

*C* is the set of journals present in both windows, *N* the newly observed journals, *T* a journal's
share of all papers, *S* a domain share; bars denote two-window means and subscript 1 the late
window. The terms are within-journal change, reweighting and new-journal entry. A dominant pathway is
**stable** if retained in at least 90% of resamples and **open** below 70%.

### Author attribution (RQ3)

Continuing-author movement is measured as the excess over a window-label permutation null. Turnover
is decomposed into within, between, entry and exit terms, plus a venue term at units that include
journals. Each paper gives each of its *n* authors mass 1/*n*. Component shares are
$\pi_c=a_c/\sum_{c'}a_{c'}$ with $a_c=\lVert \mathrm{comp}_c\rVert^2$; they describe magnitude, not
direction. Authors are identified by name, excluding 1,431 high-ambiguity names at baseline.

### Analysis status

Results carry one of three labels: **F** (rule fixed before seeing results), **P** (fixed after
prior results but before the computation) and **E** (exploratory).

## Main results

Values in this section come from the files in `tables/`, rounded for reading.

### Annual domain shares (%, single years)

| Domain | 2000 | 2006 | 2012 | 2019 | 2025 |
|---|---|---|---|---|---|
| Electrification & energy | 0.1 | 0.6 | 0.7 | 4.2 | 12.0 |
| EV charging & adoption | 0.5 | 0.7 | 1.9 | 4.3 | 5.5 |
| Automated & connected | 0.9 | 1.7 | 3.2 | 9.2 | 14.0 |
| AI sensing, comms & security | 1.2 | 2.0 | 4.0 | 7.1 | 10.9 |
| Data-driven prediction | 3.2 | 2.9 | 3.2 | 6.5 | 6.1 |
| New mobility & accessibility | 1.7 | 3.2 | 5.4 | 9.5 | 9.7 |
| Behavior, demand & policy | 15.8 | 20.8 | 19.5 | 14.6 | 10.1 |
| Safety & driver | 15.1 | 18.4 | 21.3 | 14.8 | 9.6 |
| Traffic flow, signals & networks | 17.9 | 16.0 | 12.8 | 7.4 | 2.6 |
| Freight, maritime, air & rail | 6.8 | 6.4 | 10.0 | 10.7 | 9.8 |
| Infrastructure & materials | 34.4 | 23.4 | 12.9 | 7.1 | 4.7 |
| Resilience, environment & pandemic | 2.3 | 3.9 | 5.0 | 4.5 | 4.9 |

### Journal-cluster shares (%)

| Period | General & engineering (incl. TRR) | Safety & driver | Policy & behavior | Operations & optimization | ITS & intelligent vehicles | Electrification |
|---|---|---|---|---|---|---|
| 2000–06 | 61.2 | 10.7 | 15.4 | 8.3 | 4.0 | 0.3 |
| 2007–12 | 44.0 | 14.5 | 20.6 | 9.2 | 9.6 | 2.2 |
| 2013–18 | 28.6 | 14.9 | 26.7 | 10.3 | 17.1 | 2.5 |
| 2019–25 | 17.4 | 9.4 | 27.7 | 7.9 | 27.9 | 9.6 |

### Three pathways, 2000–06 to 2019–25 (pp)

| Code | Domain | Total | Within-journal | Reweighting | New-journal entry |
|---|---|---|---|---|---|
| A | Electrification & energy | +9.50 | +0.58 | +1.91 | +7.01 |
| B | EV charging & adoption | +3.65 | +2.27 | +0.84 | +0.53 |
| C | Automated & connected | +11.27 | +5.53 | +4.06 | +1.69 |
| D | AI sensing, comms & security | +9.37 | +2.28 | +6.73 | +0.36 |
| E | Data-driven prediction | +3.15 | +3.25 | +0.09 | −0.20 |
| F | New mobility & accessibility | +7.27 | +5.48 | +1.14 | +0.66 |
| G | Behavior, demand & policy | −7.91 | −5.62 | −0.97 | −1.32 |
| H | Safety & driver | −5.46 | −1.36 | −2.27 | −1.83 |
| I | Traffic flow, signals & networks | −12.03 | −8.15 | −1.66 | −2.22 |
| J | Freight, maritime, air & rail | +1.01 | −0.64 | +2.78 | −1.12 |
| K | Infrastructure & materials | −22.03 | −5.29 | −13.13 | −3.61 |
| L | Resilience, environment & pandemic | +2.20 | +1.66 | +0.49 | +0.05 |

Summed over absolute contributions, the pathway shares are 0.43 within-journal, 0.37 reweighting and
0.21 new-journal entry. Components may not add to totals because of rounding.

### Change-point location

| Series | Break years (c = 1) | 2020 recovered within ±1 year | 2020 recovered exactly |
|---|---|---|---|
| All journals | 2012, 2020 | 0.945 | 0.835 |
| Fixed-14 | 2008, 2015, 2020 | 0.995 | 0.785 |
| Within-journal | 2009, 2015, 2020 | 0.970 | 0.805 |

Recovery uses a journal-stratified bootstrap (B = 200). The period near 2020 is a stable reference
point common to all three series.

### Change-point form

| Null model | Series | p (structure strength R) | p (maximum jump) |
|---|---|---|---|
| N0 identical distribution | All journals | 0.002 | 0.002 |
| N0 identical distribution | Fixed-14 | 0.002 | 0.002 |
| N0 identical distribution | Within-journal | 0.002 | 0.002 |
| N1 within-journal year shuffling | All journals | 0.002 | 0.002 |
| N1 within-journal year shuffling | Fixed-14 | 0.002 | 0.002 |
| N1 within-journal year shuffling | Within-journal | 0.002 | 0.002 |
| N2 linear trend | All journals | 0.944 | 0.004 |
| N2 linear trend | Fixed-14 | 0.399 | 0.603 |
| N2 linear trend | Within-journal | 0.697 | 0.687 |
| N3a quadratic trend | All journals | 0.351 | 0.002 |
| N3a quadratic trend | Fixed-14 | 0.770 | 0.204 |
| N3a quadratic trend | Within-journal | 0.745 | 0.956 |
| N3b cubic trend | All journals | 0.200 | 0.002 |
| N3b cubic trend | Fixed-14 | 0.695 | 0.124 |
| N3b cubic trend | Within-journal | 0.281 | 0.992 |

The overall form is read as consistent with a gradual trend. 0.002 is the smallest attainable
p-value with 500 replicates.

### Attribution units (5-year windows, baseline name group)

| Component | Author | Author × journal group | Author × journal | Range, 36 specifications |
|---|---|---|---|---|
| Venue | 0.000 | 0.074 | 0.431 | 0.000–0.461 |
| Within | 0.207 | 0.174 | 0.102 | 0.045–0.225 |
| Between | 0.098 | 0.079 | 0.015 | 0.006–0.116 |
| Entry | 0.456 | 0.417 | 0.259 | 0.259–0.490 |
| Exit | 0.239 | 0.256 | 0.194 | 0.180–0.346 |

The venue component is zero at the author unit by definition. Reporting the unit together with
component shares keeps an accounting difference distinct from a difference in researcher behavior.

## Robustness and validation

### Specification grid (16 specifications)

| TRR | Early window | Late window | Within | Reweighting | Entry | Electrification entry share | AI sensing reweighting share | Infrastructure change (pp) |
|---|---|---|---|---|---|---|---|---|
| included | 2000-2006 | 2019-2025 | 0.43 | 0.37 | 0.21 | 0.74 | 0.72 | −22.03 |
| included | 2000-2006 | 2019-2024 | 0.43 | 0.36 | 0.21 | 0.73 | 0.71 | −21.89 |
| included | 2000-2009 | 2019-2025 | 0.43 | 0.37 | 0.20 | 0.76 | 0.73 | −18.64 |
| included | 2000-2009 | 2019-2024 | 0.43 | 0.36 | 0.21 | 0.75 | 0.72 | −18.51 |
| included | 2003-2009 | 2019-2025 | 0.43 | 0.37 | 0.21 | 0.76 | 0.72 | −16.69 |
| included | 2003-2009 | 2019-2024 | 0.43 | 0.36 | 0.21 | 0.76 | 0.71 | −16.56 |
| included | 2010-2014 | 2019-2025 | 0.46 | 0.29 | 0.25 | 0.82 | 0.58 | −8.19 |
| included | 2010-2014 | 2019-2024 | 0.46 | 0.28 | 0.26 | 0.82 | 0.56 | −8.06 |
| excluded | 2000-2006 | 2019-2024 | 0.45 | 0.33 | 0.23 | 0.74 | 0.79 | −1.19 |
| excluded | 2000-2006 | 2019-2025 | 0.45 | 0.32 | 0.22 | 0.74 | 0.80 | −1.16 |
| excluded | 2000-2009 | 2019-2024 | 0.45 | 0.32 | 0.23 | 0.76 | 0.80 | −0.76 |
| excluded | 2000-2009 | 2019-2025 | 0.46 | 0.31 | 0.23 | 0.76 | 0.79 | −0.74 |
| excluded | 2003-2009 | 2019-2024 | 0.45 | 0.32 | 0.24 | 0.77 | 0.80 | −0.48 |
| excluded | 2003-2009 | 2019-2025 | 0.46 | 0.31 | 0.23 | 0.77 | 0.77 | −0.45 |
| excluded | 2010-2014 | 2019-2024 | 0.47 | 0.25 | 0.28 | 0.83 | 0.59 | −0.36 |
| excluded | 2010-2014 | 2019-2025 | 0.48 | 0.25 | 0.27 | 0.83 | 0.61 | −0.33 |

### Dominant-pathway retention (as reported in the manuscript, Table S14)

| Domain | Pathway | Paper level | Journal level | Reading |
|---|---|---|---|---|
| New mobility | Within | 1.00 | 1.00 | Stable |
| Traffic flow | Within | 1.00 | 1.00 | Stable |
| EV charging | Within | 1.00 | 0.98 | Stable |
| Data-driven prediction | Within | 1.00 | 0.95 | Stable |
| Behavior, demand & policy | Within | 1.00 | 0.92 | Stable |
| Electrification | Entry | 1.00 | 0.91 | Direction stable |
| Automated & connected | Within | 0.99 | 0.82 | Intermediate |
| Infrastructure | Reweighting | 1.00 | 0.69 | Open |
| Resilience | Within | 1.00 | 0.64 | Open |
| AI sensing | Reweighting | 1.00 | 0.61 | Open |
| Safety & driver | Reweighting | 0.91 | 0.56 | Open |

`code/sens_boot.py` computes these values from the paper-level file.

### Recovery simulations (expected values)

| scenario | delta_A | within_A | reweight_A | entry_A | delta_K | share_within | share_rew | share_entry |
|---|---|---|---|---|---|---|---|---|
| null (nothing planted) | -0.000 | -0.000 | -0.000 | 0.000 | -0.000 | – | – | – |
| W_within | 0.966 | 1.136 | -0.044 | -0.126 | -6.355 | 0.870 | 0.034 | 0.096 |
| R_reweight | 0.075 | -0.000 | 0.085 | -0.010 | -1.222 | 0.000 | 0.897 | 0.103 |
| N_entry | 0.718 | -0.000 | 0.093 | 0.625 | -3.324 | 0.000 | 0.130 | 0.870 |
| C_coverage | -0.011 | -0.000 | -0.009 | -0.001 | -0.334 | 0.000 | 0.870 | 0.130 |
| WRN_all | 1.822 | 1.167 | 0.174 | 0.481 | -10.546 | 0.677 | 0.142 | 0.181 |

### Content check

Sample: 60 electrification-domain papers of IEEE Transactions on Transportation Electrification
(T-TE), stratified by embedding proximity, and 10 each from four other newly observed journals.

| Measure (manuscript values) | Value |
|---|---|
| T-TE papers explicitly targeting transport systems, expert consensus | 40.0% (95% Wilson 28.6–52.6%) |
| Same, LLM coder A / coder B (titles) | 36.7% / 41.7% |
| Agreement, expert–expert | κ = 0.84 |
| Agreement, expert consensus–LLM coders | κ = 0.72–0.78 |
| Agreement, LLM coder A–coder B | κ = 0.89 |

The LLM coder outputs are in `docs/coding/`.

## Using the results for monitoring

| Check | Report | Example decision rule |
|---|---|---|
| Temporal change | Location stability, trend-null comparison, detectable jump size | If ±1-year recovery ≥ 0.9, call the location stable and report the trend-null result alongside |
| Journal composition | Three pathway contributions by period and journal set, with journal-level resampling | If entry ≥ 60% of the change, sample-check transport relevance; if within-journal ≥ 50%, examine topic composition; no pathway shares if change < 2 pp |
| Attribution | All three units, with mobility checks | Report component shares with their specification range and define the venue component |

The thresholds are application examples and can be adapted to other corpora and purposes.

## Scope conditions

- Results are conditional on the 34 journals and OpenAlex coverage; journal entry can reflect both field expansion and database coverage.
- Domain grouping is interpretive, and topic boundaries vary under reclustering (adjusted Rand index 0.29–0.35).
- Decompositions are accounting descriptions of research supply; policy effects would call for comparison groups or event-study designs.
- Jumps near 2008 and 2012 fall outside the detectable range in two series.
- Author identification is name-based; long-run identifier linkage is a natural extension.
- Content coding covers 100 sampled papers; simulations address the specified mechanisms.

## Repository layout

| Path | Contents |
|---|---|
| `code/` | Analysis and figure-generation scripts |
| `code/paper1/` | Staged analysis scripts |
| `tables/` | Aggregated, de-identified result tables |
| `docs/` | Prespecifications, specification hashes, LLM coding outputs, journal list |
| `figures/` | Manuscript Figures 3, 5 and 6 (PNG, PDF) |

## Quick start

Python 3.12.3 was used for the analysis. All commands start at the repository root.

### Windows (CMD)

```bat
git clone https://github.com/Anonymous-Git-1021/transport-evidence-base.git
cd transport-evidence-base
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
set PYTHONUTF8=1
set MPLBACKEND=Agg
```

`PYTHONUTF8=1` matters on non-UTF-8 locales because several scripts contain Korean text.

Figures 3, 5 and 6 (these overwrite the files in `figures/`):

```bat
python code\make_fig3.py
python code\make_fig5.py
python code\make_fig6.py
```

Other figures and the recovery simulations, written to a separate `out\` folder so that
the released tables stay unchanged:

```bat
mkdir out
copy tables\*.csv out\
copy code\sim_recovery.py out\
copy code\sim_recovery2.py out\
cd out
python ..\code\figs_v2.py
python ..\code\speccurve_v4.py
python ..\code\make_figs.py
python sim_recovery.py
python sim_recovery2.py
cd ..
```

`figs_v2.py` saves the plots for Fig. 2(a) and Fig. 4, then stops with `FileNotFoundError`
at Fig. 2(b), which needs the paper-level file that is not shared. This is expected.

### macOS / Linux

Use `source .venv/bin/activate`, `export PYTHONUTF8=1 MPLBACKEND=Agg`, `cp`, and forward slashes.

## Figure map

| Manuscript figure | Script | Input | Output |
|---|---|---|---|
| Fig. 2(a) domain shares | `code/figs_v2.py` | `tables/dom_share_by_year.csv` | `fig1_domain_share.png` |
| Fig. 2(b) journal clusters | `code/figs_v2.py` | paper-level file (not shared) | plotted values: `tables/fig3_data.csv` |
| Fig. 3 change point | `code/make_fig3.py` | `tables/changepoint/` | `figures/fig3.*` |
| Fig. 4 pathways | `code/figs_v2.py` | `tables/dom_decomp4.csv` | `fig2_pathways.png` |
| Fig. 5 electrification | `code/make_fig5.py` | values set in script | `figures/fig5.*` |
| Fig. 6 attribution units | `code/make_fig6.py` | values set in script | `figures/fig6.*` |
| Fig. S1, S3 | `code/make_figs.py` | values set in script | `Figure_S1.*`, `Figure_S3.*` |
| Fig. S2 specification curve | `code/speccurve_v4.py` | `tables/speccurve_table.csv` | `fig5_speccurve_v4.*` |

Output file names follow the working history and differ from manuscript numbering.
Label rounding and styling may differ from the typeset figures.

## Table map

| Manuscript item | File(s) |
|---|---|
| Table 2, Fig. 4: three-pathway decomposition | `tables/dom_decomp4.csv` |
| Annual domain shares (Section 4.1) | `tables/dom_share_by_year.csv` |
| Table S3: journal list | `tables/journal_founding.csv`, `docs/journal_list.csv` |
| Tables S6–S7: LLM coder outputs | `docs/coding/` |
| Table S8: null models N0–N2 | `tables/changepoint/S5/regime_nulls.csv` |
| Table S8: trend nulls N3a, N3b | `tables/changepoint/20_Y_sens10/s11_null_N3.csv` |
| Table S8: location recovery | `tables/changepoint/Y12/s12_bootstrap_summary.csv` |
| Detectable jump size and power | `tables/changepoint/20_Y_sens10/` |
| Tables S16–S17: specification grid | `tables/sens_grid.csv`, `tables/sens_2010.csv`, `tables/speccurve_table.csv` |
| Table S20: attribution units | `tables/analysis_data/final/R3/M1_multiverse.csv` |
| Table S24: mechanism subsets | `tables/analysis_data/final/R3/M2_subset_feasibility.csv` |
| Section S6: embedding distances | `tables/m3d_matched.csv` |
| Section 4.7: organizational simulations | `tables/sim_recovery_*.csv` |

Some column names, domain labels and code comments are in Korean. Domain codes A–L follow the
order of Table 1 in the manuscript.

## Data dictionary

CSV files are UTF-8 with a byte-order mark in most cases. Korean headers you will meet:
`단위` unit, `위험군` name-ambiguity group, `창` window, `규칙` rule, `값` value, `기준` criterion,
`포함` included, `제외` excluded. Units: `a` author, `ag` author × journal group, `av` author × journal.

| File | Data rows | Contents |
|---|---|---|
| `tables/dom_decomp4.csv` | 12 | Three-pathway decomposition per domain (`delta_pp`, `within`, `reweight_common`, `new_journal_entry`, `exit`, `check`) |
| `tables/dom_decomp.csv` | 12 | Earlier two-term version (within vs. between including entry), plus the fixed-16 change |
| `tables/dom_share_by_year.csv` | 26 | Annual domain shares (%), 2000–2025 |
| `tables/fig3_data.csv` | 4 | Journal-cluster shares by period (Fig. 2b) |
| `tables/journal_founding.csv` | 34 | Journal records, first observed year, founding year and source URL |
| `tables/founding_split.csv` | 6 | Entry term split by journal founding category |
| `tables/sens_grid.csv` | 12 | Pathway shares over the 12 prefixed specifications |
| `tables/sens_2010.csv` | 8 | 2010–14 early-window specifications with their 2000–06 references |
| `tables/speccurve_table.csv` | 16 | The 16 specifications combined (input of Fig. S2) |
| `tables/sim_recovery_expected.csv` | 6 | Recovery simulation, expected values per planted mechanism |
| `tables/sim_recovery_sampled.csv` | 6 | Recovery simulation with sampling noise (mean and 95% interval) |
| `tables/sim_recovery_dose.csv` | 16 | Recovery simulation by dose |
| `tables/m2m4_topics.csv` | 149 | Topic-level early/late shares, trend slopes, within/between split |
| `tables/m2_topics_adj.csv` | 149 | Topic table with keywords, leading venues and adjusted trend type |
| `tables/m3_journals.csv` | 34 | Journal position, breadth and self-drift in embedding space |
| `tables/m3_dist_late.csv` | 31 | Late-window journal-to-journal distance matrix |
| `tables/m3_pca_late.csv` | 31 | Two principal components of journal positions |
| `tables/m3b_drift.csv` | 14 | Journal centroid drift relative to a random-split floor |
| `tables/m3d_matched.csv` | 7 | Size-matched change in journal-pair distances with 95% intervals |
| `tables/m5_transition.csv` | 12 | Main-domain transitions of continuing authors |
| `tables/m5b_all.csv` | 12 | Domain change by author status, all journals |
| `tables/m5b_common.csv` | 12 | Domain change by author status, common journals |
| `tables/m6_cohort_domains.csv` | 5 | Domain mix by author cohort in the late window |
| `tables/analysis_data/final/A/U1_sensitivity.csv` | 4 | Sensitivity of the first aggregate metric (point and bootstrap) |
| `tables/analysis_data/final/A/abs_contrib_ci.csv` | 18 | Intervals for absolute component contributions |
| `tables/analysis_data/final/A/abs_contrib_rolling.csv` | 17 | Component contributions over rolling windows |
| `tables/analysis_data/final/A/break_tests.csv` | 12 | Break tests against linear and quadratic trends |
| `tables/analysis_data/final/A/robustness_ID.csv` | 3 | Components by identification method (OpenAlex ID vs. name) |
| `tables/analysis_data/final/A/robustness_U1.csv` | 8 | Robustness of the first aggregate metric across settings |
| `tables/analysis_data/final/A/slice_covid_high.csv` | 6 | Components for high pandemic-exposure topics |
| `tables/analysis_data/final/A/slice_emerging.csv` | 12 | Components for emerging topics |
| `tables/analysis_data/final/A/topic_dep_vs_prox.csv` | 50 | Topic-level dependence versus proximity measures |
| `tables/analysis_data/final/A/verdict_A.csv` | 5 | Rule-by-rule readings for this block |
| `tables/analysis_data/final/R3/M1_multiverse.csv` | 36 | Component shares over 36 specifications |
| `tables/analysis_data/final/R3/M1_ranges.csv` | 6 | Min, median, max and range per component |
| `tables/analysis_data/final/R3/M2_eps_sensitivity.csv` | 8 | Sensitivity of identified sets to the tolerance |
| `tables/analysis_data/final/R3/M2_identified_union.csv` | 3 | Union of identified share and parameter ranges |
| `tables/analysis_data/final/R3/M2_subset_feasibility.csv` | 4 | Minimum tolerance by mechanism subset (Table S24) |
| `tables/analysis_data/final/R3/M3_identification_map.csv` | 4 | Quantity, range, required assumption and identification status |
| `tables/analysis_data/final/R3/M4_topic_composition.csv` | 2 | Pure-composition and venue shares by topic set |
| `tables/analysis_data/final/R3/S0_injection_check.csv` | 3 | Check of planted-signal cross and squared terms |
| `tables/analysis_data/final/R3/verdict_R3.csv` | 7 | Rule-by-rule readings for this block |

| Folder under `tables/changepoint/` | Contents |
|---|---|
| `20_Y_sens10/` | Trend-null (N3a, N3b) results, power grid and minimum detectable jump |
| `S5/` | Detected breaks, null models (with replicates), bootstrap, split-half, artifact exclusion, segment descriptions, event alignment |
| `Y12/` | Journal-stratified bootstrap (summary and replicates) and leave-one-journal-out |
| `inputs/` | Yearly series and ordering of topics and journals used for detection |

## Script reference

Scripts that need paper- or author-level files (`analysis_data/final/F1_papers.csv`, `F2_author_paper.csv`,
`F7_oa_author_ids.csv`) or Transport Atlas embeddings run only where those inputs are available.

### Domains and pathways

| Script | Purpose |
|---|---|
| `domains.py` | Topic-to-domain map, annual shares, two-term decomposition |
| `domains2.py` | Three-pathway decomposition, TRR internal mix, pandemic title terms |
| `domains3.py` | Additional decomposition using a 40-topic representation |
| `lit_compare.py` | Journal concentration (HHI), similarity, TR-A-only domain mix |

### Specification grid and resampling

| Script | Purpose |
|---|---|
| `sens_boot.py` | Specification grid; paper- and journal-level resampling (B = 300); dominant-pathway retention (console output) |
| `sens_2010.py` | 2010–14 early-window specifications |
| `founding_split.py` | Entry term by journal founding year |
| `speccurve.py`, `speccurve_fig.py`, `speccurve_v2.py – v4.py` | Successive versions of the specification-curve figure |
| `patch_v3.py`, `patch_v4.py` | Edits that generate v3 and v4 from the previous version |

### Topics and embeddings

| Script | Purpose |
|---|---|
| `m1_label.py` | Keyword labels per topic |
| `m2m4_topics.py` | Topic trends with bootstrap (B = 300) and journal-composition split |
| `m2fix.py` | Adjusted trend types |
| `m3_embed.py` | Field-centroid shift decomposition and journal positions |
| `m3b_embed.py` | Journal drift and clusters |
| `m3c_embed.py` | Journal-pair distance changes (B = 60) |
| `m3d_embed.py` | Size-matched journal-pair distances (B = 200) |

### Authors and identification

| Script | Purpose |
|---|---|
| `m5_people.py` | Cohort domain mix and domain transitions |
| `m5b_people.py` | Author-status decomposition, all vs. common journals |
| `b1b2.py` | Author- vs. paper-level bootstrap; permutation excess movement |
| `id_ratio.py` | OpenAlex-ID vs. name-based excess movement |
| `ipw_b1.py` | Inverse probability weighting for topic missingness |
| `c1_venue_cf.py`, `c1b_venue_cf.py` | Fixed-journal-share counterfactuals (prefixed and post hoc contrasts) |

### Simulation and content coding

| Script | Purpose |
|---|---|
| `sim_recovery.py` | Planted within, mass-shift, new-journal and coverage mechanisms |
| `sim_recovery2.py` | Dominant-journal mass reduction and wider undercoverage |
| `sample_tte.py`, `sample_others.py` | Draw the coding samples |
| `compare_llm.py` | Agreement between the two LLM coders |
| `tally_tte.py` | Tally of coding results |
| `check.py` | Data and journal-metadata checks (queries Crossref) |

### Figures and exposure placebo

| Script | Purpose |
|---|---|
| `figs.py`, `figs2.py`, `figs_v2.py` | Domain-share, pathway, cluster and author plots |
| `make_fig3.py`, `make_fig5.py`, `make_fig6.py`, `make_figs.py` | Manuscript figures |
| `placebo_fx14.py`, `paper_covid_prereg/placebo_fx14.py` | Pre-period placebo for the pandemic-exposure design |

### `paper1/`: measurement and change points

| Script | Purpose |
|---|---|
| `s2_measurement.py`, `02_S2/s2_measurement.py` | Measurement corrections (identical copies) |
| `s4_main.py`, `s4_1_keywords.py`, `s4_6_rotation.py`, `s4_6b_floor_check.py`, `s4_close.py` | Topic dynamics, keywords, yearly divergence and noise floor (some are recovered copies, as marked in their headers) |
| `s5_phi.py`, `s5_0_freeze.py`, `s5_lib.py`, `s5_detect.py`, `s5_close.py` | Penalty estimation, rule freeze, shared functions, detection, segment description |
| `y11_ab.py` | Quadratic and cubic trend nulls and power curves |
| `y12_a.py` | Journal-stratified bootstrap and leave-one-journal-out |

### `paper1/`: turnover and post-hoc checks

| Script | Purpose |
|---|---|
| `s6_0_freeze.py`, `s6_lib.py`, `s6_run.py`, `s6_close.py` | Turnover decomposition: freeze, shared functions, main run, wrap-up |
| `y13_a.py` | Equal 5-year windows and journal-stratified bootstrap |
| `pa_common.py`, `pa_extra.py` | Shared helpers for post-hoc analyses |
| `pa_a1_v2_run.py` | Detectability rerun |
| `pa_a2a.py`, `pa_a2b.py`, `pa_a2c.py` | Split-name exclusion, entry definitions, cluster bootstrap |
| `pa_b2.py`, `pa_b2b.py` | Sample size, journal mix and pandemic topics in the 2020 change |
| `pa_b3a.py – pa_b3c.py` | Definitions of emerging topics |
| `pa_b4.py – pa_b4d.py`, `pa_b5.py` | Topic-quality filters and stability |
| `pa_b6a.py`, `pa_b6a_fetch2.py`, `pa_b6b.py` | Name ambiguity checks (ORCID, manual pairs) |
| `pa_b7a.py – pa_b7c.py` | Effect of missing embeddings |
| `pa_a4.py` | History table of freezes and corrections |

### `paper1/`: analyses outside this manuscript

| Script | Purpose |
|---|---|
| `s7_run.py`, `y_advanced_analysis.py`, `y2_sensitivity.py – y6_robust.py`, `y8_journal.py – y10_priority.py`, `pa_a3.py`, `pa_b8a.py`, `pa_b8b.py`, `pa_b9a.py`, `pa_b9b.py`, `pa_c1.py`, `pa_c2.py` | Country-level and other exploratory analyses; their outputs are not part of the reported results |

## Provenance

| Item | Value |
|---|---|
| Submission tag | `paper-submit-2026-12` |
| Spec hash: change point, exposure, relatedness (`C/`) | `db34c413e4ec` |
| Spec hash: author attribution, identifiers (`A/`) | `6db6dbdc8f89` |
| Spec hash: recovery simulation R (`R/`) | `96d7ecb0747f` |
| Spec hash: recovery simulation R2 (`R2/`) | `fa4f7618b00d` |
| Spec hash: identifiable sets (`R3/`) | `6da754103df9` |
| `F1_papers.csv` SHA-256 | `9340e0369cb9a1f7b040fe949f57f69058867d459178dd4ea348e0f45283e288` |
| `F2_author_paper.csv` SHA-256 | `ff6920dcdcfbcf85a1af4f14b6b484b7ef0981963d91d01e30df911a0b825f08` |
| Environment | Python 3.12.3; see `requirements.txt` |

Hash files are in `docs/analysis_data/final/*/SPEC_HASH.txt`.

## Full file tree

<details>
<summary>All 196 tracked files</summary>

```text
transport-evidence-base/
├── code/
│   ├── paper1/
│   │   ├── 02_S2/
│   │   │   └── s2_measurement.py
│   │   ├── pa_a1_v2_run.py
│   │   ├── pa_a2a.py
│   │   ├── pa_a2b.py
│   │   ├── pa_a2c.py
│   │   ├── pa_a3.py
│   │   ├── pa_a4.py
│   │   ├── pa_b2.py
│   │   ├── pa_b2b.py
│   │   ├── pa_b3a.py
│   │   ├── pa_b3b.py
│   │   ├── pa_b3c.py
│   │   ├── pa_b4.py
│   │   ├── pa_b4b.py
│   │   ├── pa_b4c.py
│   │   ├── pa_b4d.py
│   │   ├── pa_b5.py
│   │   ├── pa_b6a.py
│   │   ├── pa_b6a_fetch2.py
│   │   ├── pa_b6b.py
│   │   ├── pa_b7a.py
│   │   ├── pa_b7b.py
│   │   ├── pa_b7c.py
│   │   ├── pa_b8a.py
│   │   ├── pa_b8b.py
│   │   ├── pa_b9a.py
│   │   ├── pa_b9b.py
│   │   ├── pa_c1.py
│   │   ├── pa_c2.py
│   │   ├── pa_common.py
│   │   ├── pa_extra.py
│   │   ├── s2_measurement.py
│   │   ├── s4_1_keywords.py
│   │   ├── s4_6_rotation.py
│   │   ├── s4_6b_floor_check.py
│   │   ├── s4_close.py
│   │   ├── s4_main.py
│   │   ├── s5_0_freeze.py
│   │   ├── s5_close.py
│   │   ├── s5_detect.py
│   │   ├── s5_lib.py
│   │   ├── s5_phi.py
│   │   ├── s6_0_freeze.py
│   │   ├── s6_close.py
│   │   ├── s6_lib.py
│   │   ├── s6_run.py
│   │   ├── s7_run.py
│   │   ├── y10_priority.py
│   │   ├── y11_ab.py
│   │   ├── y12_a.py
│   │   ├── y13_a.py
│   │   ├── y2_sensitivity.py
│   │   ├── y3_posthoc.py
│   │   ├── y4_decompose.py
│   │   ├── y5_newauthor.py
│   │   ├── y6_robust.py
│   │   ├── y8_journal.py
│   │   ├── y9_endog.py
│   │   └── y_advanced_analysis.py
│   ├── paper_covid_prereg/
│   │   └── placebo_fx14.py
│   ├── b1b2.py
│   ├── c1_venue_cf.py
│   ├── c1b_venue_cf.py
│   ├── check.py
│   ├── compare_llm.py
│   ├── domains.py
│   ├── domains2.py
│   ├── domains3.py
│   ├── figs.py
│   ├── figs2.py
│   ├── figs_v2.py
│   ├── founding_split.py
│   ├── id_ratio.py
│   ├── ipw_b1.py
│   ├── lit_compare.py
│   ├── m1_label.py
│   ├── m2fix.py
│   ├── m2m4_topics.py
│   ├── m3_embed.py
│   ├── m3b_embed.py
│   ├── m3c_embed.py
│   ├── m3d_embed.py
│   ├── m5_people.py
│   ├── m5b_people.py
│   ├── make_fig3.py
│   ├── make_fig5.py
│   ├── make_fig6.py
│   ├── make_figs.py
│   ├── patch_v3.py
│   ├── patch_v4.py
│   ├── placebo_fx14.py
│   ├── sample_others.py
│   ├── sample_tte.py
│   ├── sens_2010.py
│   ├── sens_boot.py
│   ├── sim_recovery.py
│   ├── sim_recovery2.py
│   ├── speccurve.py
│   ├── speccurve_fig.py
│   ├── speccurve_v2.py
│   ├── speccurve_v3.py
│   ├── speccurve_v4.py
│   └── tally_tte.py
├── docs/
│   ├── analysis_data/
│   │   └── final/
│   │       ├── A/
│   │       │   └── SPEC_HASH.txt
│   │       ├── C/
│   │       │   └── SPEC_HASH.txt
│   │       ├── R/
│   │       │   └── SPEC_HASH.txt
│   │       ├── R2/
│   │       │   └── SPEC_HASH.txt
│   │       └── R3/
│   │           └── SPEC_HASH.txt
│   ├── changepoint/
│   │   ├── CHANGELOG_S5.md
│   │   ├── S5_0_PREREG.json
│   │   ├── S5_meta.json
│   │   ├── S5_phi.json
│   │   ├── Y11_meta.json
│   │   ├── Y11_POSTHOC_SPEC.json
│   │   └── Y12_POSTHOC_SPEC.json
│   ├── coding/
│   │   ├── coderA_out.csv
│   │   ├── coderB_out.csv
│   │   ├── others_sample_for_coding_llm.csv
│   │   └── tte_sample_for_coding_llm.csv
│   ├── paper_covid_prereg/
│   │   └── PREREG_covid_v1.md
│   ├── journal_list.csv
│   └── NOTES.md
├── figures/
│   ├── fig3.pdf
│   ├── fig3.png
│   ├── fig5.pdf
│   ├── fig5.png
│   ├── fig6.pdf
│   └── fig6.png
├── tables/
│   ├── analysis_data/
│   │   └── final/
│   │       ├── A/
│   │       │   ├── abs_contrib_ci.csv
│   │       │   ├── abs_contrib_rolling.csv
│   │       │   ├── break_tests.csv
│   │       │   ├── robustness_ID.csv
│   │       │   ├── robustness_U1.csv
│   │       │   ├── slice_covid_high.csv
│   │       │   ├── slice_emerging.csv
│   │       │   ├── topic_dep_vs_prox.csv
│   │       │   ├── U1_sensitivity.csv
│   │       │   └── verdict_A.csv
│   │       └── R3/
│   │           ├── M1_multiverse.csv
│   │           ├── M1_ranges.csv
│   │           ├── M2_eps_sensitivity.csv
│   │           ├── M2_identified_union.csv
│   │           ├── M2_subset_feasibility.csv
│   │           ├── M3_identification_map.csv
│   │           ├── M4_topic_composition.csv
│   │           ├── S0_injection_check.csv
│   │           └── verdict_R3.csv
│   ├── changepoint/
│   │   ├── 20_Y_sens10/
│   │   │   ├── s11_delta80.csv
│   │   │   ├── s11_null_N3.csv
│   │   │   ├── s11_power_grid.csv
│   │   │   └── s11_power_reading_delta1.csv
│   │   ├── inputs/
│   │   │   ├── topics_order.csv
│   │   │   ├── venues_order.csv
│   │   │   └── yearly_series_for_S5.csv
│   │   ├── S5/
│   │   │   ├── Agrade_break_positions.csv
│   │   │   ├── artifact_exclusion_redetect.csv
│   │   │   ├── event_alignment.csv
│   │   │   ├── regime_break_bootstrap.csv
│   │   │   ├── regime_breaks.csv
│   │   │   ├── regime_nulls.csv
│   │   │   ├── regime_nulls_reps.csv
│   │   │   ├── regime_types.csv
│   │   │   ├── regime_univariate.csv
│   │   │   ├── segment_description.csv
│   │   │   ├── segment_top_topics.csv
│   │   │   ├── segment_transitions_Agrade.csv
│   │   │   └── split_half.csv
│   │   └── Y12/
│   │       ├── s12_bootstrap_reps.csv
│   │       ├── s12_bootstrap_summary.csv
│   │       └── s12_leave_one_venue_out.csv
│   ├── dom_decomp.csv
│   ├── dom_decomp4.csv
│   ├── dom_share_by_year.csv
│   ├── fig3_data.csv
│   ├── founding_split.csv
│   ├── journal_founding.csv
│   ├── m2_topics_adj.csv
│   ├── m2m4_topics.csv
│   ├── m3_dist_late.csv
│   ├── m3_journals.csv
│   ├── m3_pca_late.csv
│   ├── m3b_drift.csv
│   ├── m3d_matched.csv
│   ├── m5_transition.csv
│   ├── m5b_all.csv
│   ├── m5b_common.csv
│   ├── m6_cohort_domains.csv
│   ├── sens_2010.csv
│   ├── sens_grid.csv
│   ├── sim_recovery_dose.csv
│   ├── sim_recovery_expected.csv
│   ├── sim_recovery_sampled.csv
│   └── speccurve_table.csv
├── .gitignore
├── README.md
└── requirements.txt
```

</details>
