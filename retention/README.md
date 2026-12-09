# Customer Retention Economics

Independent portfolio study by Arielly Lucato | ALLC. Historical UK retail data, including wholesale customers; not a client engagement.

## Reproduce the benchmark

Download the original Online Retail II workbook from [UCI](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (Daqing Chen, 2012, CC BY 4.0, DOI: 10.24432/C5CG6D). From this directory, install dependencies and export both sheets with Excel serial dates:

```sh
python -m pip install -r requirements.txt
python - <<'PY'
import pandas as pd
for i, df in enumerate(pd.read_excel("online_retail_II.xlsx", sheet_name=None).values(), 1):
    df["InvoiceDate"] = (pd.to_datetime(df["InvoiceDate"]) - pd.Timestamp("1899-12-30")) / pd.Timedelta(days=1)
    df.to_csv(f"year{i}.csv", index=False)
PY
python benchmark.py year1.csv year2.csv > results.json
```

The benchmark compares recency, RFM, purchase cadence and value-weighted recency at three historical snapshots, with 80 accounts per queue. Eligibility requires at least three distinct purchase days in the trailing 365 days and gross purchase value at or above the 75th percentile. Ties retain the original ascending customer-ID order through stable sorting.

Gross contraction sums positive account-level declines only. Net decline is prior minus forward gross purchase value, including increases. Both compare 90-day windows one year apart. Aggregate queue metrics may include repeat customers across snapshots. RFM has the highest AUC; cadence captures the largest net decline among the tested queues. Neither result establishes causal lift or statistically significant superiority.

The original workbook-input retention_check.py is a separate illustrative sample, not the audited benchmark. Exact duplicate removal and merchandise-code filtering are analytical assumptions. Historical gross purchase values are not profit or recoverable revenue. No customer data is distributed here.

The benchmark was previously executed on the full dataset; the workbook-to-CSV recipe above has not been independently rerun in this publication step.
