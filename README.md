# Supply Chain Risk Analytics
https://hnguyen76.github.io/Supply_Chain/dashboard/index.html

Professional analytics repository for studying global supply chain stress across trade flows, freight markets, port congestion, industry exposure, and disruption events.

The project is designed to answer practical questions such as:

- Which trade corridors carry the most value and concentration risk?
- When did freight and delivery stress peak?
- Which ports and regions show the most persistent congestion?
- Which industries are most exposed to supply chain shocks in 2024?
- What historical events created the longest recovery tails?

## Executive Takeaways

- Tracked trade value rose from USD 3.41T in 2000 to USD 5.43T in 2024, a 1.95% CAGR across the modeled corridors.
- The largest 2024 corridors are USA -> Canada (USD 564.52B), Canada -> USA (USD 547.82B), and Mexico -> USA (USD 508.35B).
- Container rates peaked at USD 12,560 per 40ft container in 2021-12, while the supply chain pressure index peaked at 2.92 in 2021-09.
- On-time delivery bottomed at 68.7% in 2021-12, then recovered to an 88.3% average in 2024.
- Port congestion was most severe in 2021, with average congestion index of 4.75 versus 1.02 in 2019 and 1.55 in 2024.
- The highest 2024 industry vulnerability scores are Automotive (7.87), Semiconductors (7.61), and Consumer Electronics (7.12).
- The disruption event file extends to 2025, while the core trade, freight, port, and industry panels run through 2024.

## Repository Structure

```text
.
|-- dataset/
|   |-- disruption_events.csv
|   |-- industry_exposure.csv
|   |-- port_congestion.csv
|   |-- shipping_rates.csv
|   `-- trade_flows.csv
|-- dashboard/
|   `-- index.html
|-- docs/
|   |-- analysis_summary.md
|   `-- data_dictionary.md
|-- scripts/
|   |-- analyze_supply_chain.py
|   `-- build_dashboard.py
|-- .gitignore
|-- README.md
`-- requirements.txt
```

## Dataset Inventory

| File | Rows | Period | Grain | Description |
|---|---:|---|---|---|
| `trade_flows.csv` | 1,250 | 2000-2024 | Annual corridor | Bilateral trade values, categories, tariffs, integration flags, and concentration risk. |
| `shipping_rates.csv` | 300 | 2000-01 to 2024-12 | Monthly | Freight, air cargo, tanker, dry bulk, pressure index, and delivery performance metrics. |
| `port_congestion.csv` | 6,260 | 2019-01-07 to 2024-12-30 | Weekly port | Port throughput, vessel queues, wait times, congestion, utilization, and berth delays. |
| `industry_exposure.csv` | 250 | 2000-2024 | Annual industry | Exposure scores by shock type plus inventory, supplier concentration, JIT dependency, and nearshoring score. |
| `disruption_events.csv` | 58 | 2001-2025 | Event | Named disruptions with duration, shock size, severity, impact, recovery, and event flags. |

## Quick Start

Create an environment and run the reproducible analysis script:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts\analyze_supply_chain.py
python scripts\build_dashboard.py
```

On macOS or Linux:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/analyze_supply_chain.py
python scripts/build_dashboard.py
```

## Dashboard

The repository includes a generated static dashboard at [dashboard/index.html](dashboard/index.html). It can be opened directly in a browser or hosted with GitHub Pages.

Rebuild the dashboard after editing the CSV files:

```powershell
python scripts\build_dashboard.py
```

The dashboard layer includes:

- Executive KPI cards for tracked trade value, freight rates, pressure, port congestion, industry vulnerability, and disruption severity.
- SVG charts for trade value trend, container freight rates, pressure index, and port congestion.
- Ranked tables for largest trade corridors, highest concentration-risk corridors, and longest recovery events.
- A data quality snapshot covering row counts, duplicate rows, and missing cells.

## Analysis Notes

- Full professional analysis: [docs/analysis_summary.md](docs/analysis_summary.md)
- Data dictionary: [docs/data_dictionary.md](docs/data_dictionary.md)
- Static dashboard: [dashboard/index.html](dashboard/index.html)
- The CSV files do not include source metadata or license information. Treat conclusions as analytical outputs from the provided dataset, and verify source provenance before using them for production decisions.
- Missing values in first-period growth fields are expected because no prior period exists for comparison.

## Suggested Next Steps

- Add source metadata and licensing once the original data provenance is confirmed.
- Add unit tests around data quality checks if this repository becomes part of a pipeline.
