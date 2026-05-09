# Data Dictionary

## `trade_flows.csv`

Grain: one row per year, exporter, importer, and trade category. Period: 2000-2024. Rows: 1,250.

| Column | Definition |
|---|---|
| `year` | Calendar year. |
| `exporter` | Exporting country or region. |
| `importer` | Importing country or region. |
| `trade_category` | Trade lane category or sector grouping. |
| `key_goods` | Key goods represented in the corridor. |
| `trade_value_bn_usd` | Trade value in billions of US dollars. |
| `yoy_growth_pct` | Year-over-year trade value growth percentage. Missing for first year of each series. |
| `effective_tariff_rate_pct` | Effective tariff rate percentage applied to the corridor. |
| `trade_active` | Binary flag indicating whether the trade lane is active. |
| `supply_chain_integrated` | Binary flag indicating whether the corridor is integrated into cross-border supply chains. |
| `concentration_risk` | Modeled concentration-risk score. Higher values indicate greater concentration risk. |

## `shipping_rates.csv`

Grain: one row per month. Period: 2000-01 to 2024-12. Rows: 300.

| Column | Definition |
|---|---|
| `date` | Month in `YYYY-MM` format. |
| `year` | Calendar year. |
| `month` | Calendar month number. |
| `baltic_dry_index` | Baltic Dry Index level. |
| `container_rate_usd_40ft` | Container freight rate in US dollars per 40ft container. |
| `air_cargo_rate_usd_kg` | Air cargo rate in US dollars per kilogram. |
| `bdi_mom_change_pct` | Month-over-month percentage change in Baltic Dry Index. Missing in the first month. |
| `container_yoy_pct` | Year-over-year percentage change in container rate. Missing during the first 12 months. |
| `tanker_rate_aframax_usd_day` | Aframax tanker rate in US dollars per day. |
| `bulk_carrier_handysize_usd_day` | Handysize bulk carrier rate in US dollars per day. |
| `supply_chain_pressure_index` | Modeled supply chain pressure index. Higher values indicate greater stress. |
| `on_time_delivery_pct` | Share of deliveries completed on time. |

## `port_congestion.csv`

Grain: one row per week and port. Period: 2019-01-07 to 2024-12-30. Rows: 6,260.

| Column | Definition |
|---|---|
| `week_start` | Week start date. |
| `year` | Calendar year. |
| `port` | Port name. |
| `country` | Country where the port is located. |
| `region` | Regional grouping. |
| `throughput_teu_mn` | Throughput in million TEU. |
| `vessels_at_anchor` | Number of vessels waiting at anchor. |
| `avg_wait_days` | Average vessel wait time in days. |
| `congestion_index` | Modeled congestion index. Higher values indicate worse congestion. |
| `port_utilization_pct` | Port utilization percentage expressed as a decimal share. |
| `berth_delay_hrs` | Berth delay in hours. |

## `industry_exposure.csv`

Grain: one row per year and industry. Period: 2000-2024. Rows: 250.

| Column | Definition |
|---|---|
| `year` | Calendar year. |
| `industry` | Industry name. |
| `pandemic_exposure` | Exposure score for pandemic-related disruption. |
| `geopolitical_exposure` | Exposure score for geopolitical disruption. |
| `natural_disaster_exposure` | Exposure score for natural-disaster disruption. |
| `tariff_exposure` | Exposure score for tariff and trade-policy disruption. |
| `logistics_exposure` | Exposure score for logistics disruption. |
| `energy_exposure` | Exposure score for energy market disruption. |
| `labor_exposure` | Exposure score for labor disruption. |
| `cyber_exposure` | Exposure score for cyber disruption. |
| `overall_vulnerability` | Composite vulnerability score. |
| `inventory_days` | Inventory coverage in days. |
| `supplier_concentration_hhi` | Supplier concentration score based on HHI-style concentration. |
| `just_in_time_dependency` | Dependency score for just-in-time operating model. |
| `nearshoring_score_2024` | Nearshoring potential or pressure score for 2024. |

## `disruption_events.csv`

Grain: one row per named disruption event. Period: 2001-2025. Rows: 58.

| Column | Definition |
|---|---|
| `date` | Event start date. |
| `year` | Calendar year of event start. |
| `event_name` | Named disruption event. |
| `disruption_type` | Event type, such as pandemic, geopolitical, tariff, logistics, or natural. |
| `region_affected` | Primary affected region. |
| `duration_days` | Duration of event in days. |
| `bdi_shock_pct` | Shock to Baltic Dry Index, expressed as a percentage. |
| `freight_rate_shock_pct` | Shock to freight rates, expressed as a percentage. |
| `severity` | Severity classification. |
| `gdp_impact_pct` | GDP impact estimate, expressed as a percentage. |
| `trade_volume_impact_pct` | Trade volume impact estimate, expressed as a percentage. |
| `recovery_months` | Estimated recovery time in months. |
| `is_pandemic` | Binary flag for pandemic events. |
| `is_geopolitical` | Binary flag for geopolitical events. |
| `is_natural` | Binary flag for natural-disaster events. |
| `is_financial` | Binary flag for financial events. |
| `straits_affected` | Binary flag indicating whether strategic straits were affected. |
| `port_closure` | Binary flag indicating whether ports were closed. |
