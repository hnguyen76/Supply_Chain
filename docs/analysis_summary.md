# Supply Chain Risk Analytics - Professional Summary

## Scope

This analysis reviews five related CSV panels covering trade flows, freight and delivery stress, port congestion, industry exposure, and named disruption events. The core operating datasets cover 2000-2024, with the disruption event file extending to 2025.

## 1. Trade Flow Concentration

Tracked corridor trade value increased from USD 3.41T in 2000 to USD 5.43T in 2024, representing a 1.95% CAGR. Total tracked trade value across all rows is USD 119.35T.

The 2024 trade base is concentrated in North American integrated corridors and major manufacturing relationships:

| Rank | Corridor | Category | 2024 value | Concentration risk |
|---:|---|---|---:|---:|
| 1 | USA -> Canada | integrated | USD 564.52B | 0.312 |
| 2 | Canada -> USA | integrated | USD 547.82B | 0.341 |
| 3 | Mexico -> USA | manufacturing | USD 508.35B | 0.100 |
| 4 | USA -> Mexico | integrated | USD 413.85B | 0.100 |
| 5 | USA -> EU | services_goods | USD 360.36B | 0.228 |
| 6 | EU -> USA | services_goods | USD 334.55B | 0.474 |

The largest 2024 category is integrated trade at USD 1.61T, followed by manufacturing at USD 1.54T and services_goods at USD 694.91B.

Highest concentration-risk lanes in 2024 include Egypt -> EU, Taiwan -> USA, South Africa -> China, Taiwan -> China, and Japan -> USA. These lanes should be prioritized for sourcing redundancy, contingency planning, or supplier mapping.

## 2. Freight Market Stress

Shipping stress peaks align with the pandemic-era logistics shock:

| Metric | Peak | Trough |
|---|---:|---:|
| Baltic Dry Index | 9,930 in 2007-12 | 300 in 2008-09 |
| Container rate per 40ft | USD 12,560 in 2021-12 | USD 1,570 in 2002-06 |
| Air cargo rate per kg | USD 8.79 in 2021-02 | USD 2.00 in 2023-11 |
| Supply chain pressure index | 2.92 in 2021-09 | 0.50 in 2000-01 |
| On-time delivery | 98.0% in 2001-08 | 68.7% in 2021-12 |

Average container rates rose from USD 2,824 in 2019 to USD 9,852 in 2021, before normalizing to USD 2,898 in 2023 and USD 3,508 in 2024. The 2024 level remains above the 2019 baseline, suggesting partial normalization rather than a full return to pre-pandemic conditions.

## 3. Port Congestion

Port congestion is most acute in 2021:

| Year | Avg congestion index | Avg wait days | Avg vessels at anchor | Avg berth delay hours |
|---:|---:|---:|---:|---:|
| 2019 | 1.02 | 16.02 | 7.57 | 192.27 |
| 2020 | 2.02 | 31.80 | 16.00 | 381.50 |
| 2021 | 4.75 | 75.58 | 37.70 | 906.85 |
| 2022 | 2.55 | 43.27 | 20.99 | 519.20 |
| 2023 | 1.40 | 21.80 | 10.64 | 261.26 |
| 2024 | 1.55 | 23.20 | 11.30 | 278.65 |

Across 2019-2024, Shanghai has the highest average congestion index at 2.55 and the highest average wait days at 115.68. Other structurally congested ports include Felixstowe, Hamburg, Antwerp, Rotterdam, Ningbo, New York, Colombo, Guangzhou, and Qingdao.

For 2024, the highest average congestion ports are Felixstowe, Hamburg, Rotterdam, Antwerp, Guangzhou, Dubai (Jebel Ali), Ningbo, and Singapore.

## 4. Industry Exposure

The top 2024 vulnerability scores are:

| Rank | Industry | Overall vulnerability | Inventory days | Supplier HHI | JIT dependency | Nearshoring score |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Automotive | 7.87 | 21 | 0.193 | 0.733 | 0.623 |
| 2 | Semiconductors | 7.61 | 43 | 0.406 | 0.501 | 0.515 |
| 3 | Consumer Electronics | 7.12 | 48 | 0.390 | 0.509 | 0.485 |
| 4 | Energy & Chemicals | 6.99 | 27 | 0.220 | 0.268 | 0.394 |
| 5 | Aerospace & Defense | 6.50 | 183 | 0.322 | 0.160 | 0.569 |

In the 2024 industry cross-section, vulnerability is positively correlated with just-in-time dependency (0.666) and nearshoring score (0.648), and negatively correlated with inventory days (-0.626). This suggests the most vulnerable industries are also those with leaner buffers and stronger incentives to regionalize supply.

## 5. Disruption Events

The event file contains 58 named disruptions:

| Severity | Event count |
|---|---:|
| High | 28 |
| Medium | 15 |
| Extreme | 15 |

The most common disruption types are geopolitical, natural, tariff, pandemic, financial, demand, and logistics. Extreme events have the longest average recovery profile among high-impact shocks, with average recovery of 9.53 months.

Longest recovery-tail events include semiconductor reshoring policy changes, export control tightening, US-China trade-war escalations, the global semiconductor shortage, nearshoring acceleration, Brexit uncertainty, and sanctions-related shocks.

## 6. Data Quality Observations

- No duplicate rows were found in the provided files.
- Missing values are limited to first-period growth fields: `yoy_growth_pct`, `bdi_mom_change_pct`, and `container_yoy_pct`.
- `port_congestion.csv`, `industry_exposure.csv`, and `disruption_events.csv` have no missing values in the loaded dataset.
- The dataset lacks source metadata, refresh cadence, and licensing. Add these before using the repository for production, commercial, or policy-grade analysis.

## Strategic Recommendations

1. Prioritize mitigation plans for high-value and high-concentration lanes, especially semiconductor, energy, and strategic manufacturing corridors.
2. Track freight normalization against 2019 baselines rather than pandemic peaks, because 2024 costs remain above the pre-shock period.
3. Treat port congestion as a network risk, not just a port-level issue. Persistent congestion in Shanghai, European gateways, and key North American gateways can compound across upstream suppliers.
4. Build industry playbooks around inventory policy, supplier diversification, and nearshoring feasibility, with Automotive and Semiconductors as first-priority sectors.
5. Add provenance and source documentation before presenting this analysis as decision-grade external intelligence.
