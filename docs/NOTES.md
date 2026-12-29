- code/paper1/y11_ab.py and docs/changepoint/Y11_*: only the trend-null (N3a/N3b)
  and power analyses are used in this paper. The country-level part belongs to
  a separate analysis and its outputs are not included.
- Change-point recovery rates reported in the paper: journal-stratified bootstrap
  (B=200), code/paper1/y12_a.py, tables/changepoint/Y12/.
- tables/changepoint/S5/regime_break_bootstrap.csv is an earlier, different
  bootstrap (about 500 replicates) and is not the source of those rates.
- Scripts expect the original project folder layout; paths may need editing.
