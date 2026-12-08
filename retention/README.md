# Customer retention economics

Selected reproducibility sample using [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), historical UK retail transactions (2009–2011), including wholesale customers.

Download and extract the original workbook from UCI. Run from this directory:

```sh
python -m pip install -r requirements.txt
python retention_check.py online_retail_II.xlsx
```

The script demonstrates transaction filtering, gross and negative transaction totals, customer purchase cadence, a historical 90-day return window and Wilson confidence intervals. It does not establish causal effects, profit or incremental revenue. Exact duplicate removal and merchandise-code filtering are analytical assumptions. The workbook-input adaptation has not yet been rerun against the original dataset. This is a selected methodological sample, not a reproduction of the full consulting report.
