# Data

Dated exports and processed tables behind the terminology and scope analysis of the review, together with the code that converts the raw exports into the processed tables.

```
data/
├── 03_Google_Trends/
│   ├── Raw_Data/              Original Google Trends CSV exports (worldwide and United States)
│   │   └── Continuation/      Continuation exports for Physical AI, world models, robotics, agents, and evaluation terms
│   ├── Processed_Data/        Weekly interest, window metrics, momentum, anchor diagnostics, related queries, manifests
│   └── Analysis_Code/         analyze_trends.py, analyze_continuation.py
├── 04_Bibliometrics/
│   ├── Raw_Data/              OpenAlex responses with their request records (filters, parameters, timestamps)
│   ├── Processed_Data/        Annual counts by phrase, theme counts, query overlap, citation snapshot
│   └── Analysis_Code/         collect_openalex.py
└── review/
    ├── Version_audit.csv      Edition decision and cited year for every work (input to Figure 3)
    └── Citation_Reconciliation.csv
```

## Google Trends

- **Retrieved:** December 2, 2026.
- **Property:** Web Search, all categories, worldwide and United States.
- **Interval:** November 1, 2022 to December 2, 2026, weekly resolution; continuation windows include 12-month and long-range exports.
- **Handling of censored values:** Google Trends reports `<1` for very low interest. The analysis keeps the raw value (`index_raw`) and uses a midpoint of 0.5 (`index_midpoint`, `index_value`) only for summaries. Weeks partly outside the query interval are excluded.
- **Scale:** each export is normalized by Google to its own maximum within the request. Values are comparable within an export, not across exports, except where the anchor diagnostics in `Anchor_Diagnostics.csv` support rescaling.
- **Manifests:** `Export_Manifest.csv` and `Continuation_Export_Manifest.csv` record the SHA-256 hash, geography, interval, and source URL of every raw file.

## OpenAlex

- **Retrieved:** December 2, 2026.
- **Query:** `title_and_abstract.search` phrase filters, publication dates from January 1, 2019 to December 2, 2026, types article, preprint, and review, grouped by publication year.
- **Request records:** each `*.request.json` file stores the exact URL, filters, parameters, HTTP status, and timestamp of the corresponding response file.
- **Interpretation:** counts for 2026 cover a partial year. Phrase queries overlap and should not be summed.

## Reproduce the processed tables

```bash
python data/03_Google_Trends/Analysis_Code/analyze_trends.py
python data/03_Google_Trends/Analysis_Code/analyze_continuation.py
```

Both scripts regenerate the files in `Processed_Data/` from `Raw_Data/`; the outputs are identical to the archived tables. `collect_openalex.py` re-queries the live OpenAlex API, so new results reflect the index at the time of the request. An optional API key can be supplied through the `OPENALEX_API_KEY` environment variable.
