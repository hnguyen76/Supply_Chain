"""Reproducible supply chain risk analysis for the CSV datasets."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd


DATASET_FILES = {
    "trade": "trade_flows.csv",
    "shipping": "shipping_rates.csv",
    "ports": "port_congestion.csv",
    "industry": "industry_exposure.csv",
    "events": "disruption_events.csv",
}


def load_data(dataset_dir: Path) -> dict[str, pd.DataFrame]:
    missing = [name for name in DATASET_FILES.values() if not (dataset_dir / name).exists()]
    if missing:
        raise FileNotFoundError(f"Missing dataset files: {', '.join(missing)}")

    return {
        key: pd.read_csv(dataset_dir / filename)
        for key, filename in DATASET_FILES.items()
    }


def section(title: str) -> None:
    print(f"\n{'=' * 80}\n{title}\n{'=' * 80}")


def money(value: float) -> str:
    return f"USD {value:,.2f}B"


def percentage(value: float) -> str:
    return f"{value:.2%}"


def dataset_inventory(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    records = []
    for key, df in data.items():
        year_range = ""
        if "year" in df:
            year_range = f"{int(df['year'].min())}-{int(df['year'].max())}"
        records.append(
            {
                "dataset": key,
                "rows": len(df),
                "columns": len(df.columns),
                "period": year_range,
                "duplicate_rows": int(df.duplicated().sum()),
                "missing_cells": int(df.isna().sum().sum()),
            }
        )
    return pd.DataFrame(records)


def analyze_trade(trade: pd.DataFrame, top_n: int) -> None:
    section("Trade Flow Concentration")
    annual_trade = trade.groupby("year", as_index=True)["trade_value_bn_usd"].sum()
    start_year = int(annual_trade.index.min())
    end_year = int(annual_trade.index.max())
    cagr = (annual_trade.loc[end_year] / annual_trade.loc[start_year]) ** (
        1 / (end_year - start_year)
    ) - 1

    print(f"Tracked trade value {start_year}: {money(annual_trade.loc[start_year])}")
    print(f"Tracked trade value {end_year}: {money(annual_trade.loc[end_year])}")
    print(f"CAGR: {percentage(cagr)}")

    latest = trade[trade["year"] == end_year].copy()
    latest["corridor"] = latest["exporter"] + " -> " + latest["importer"]

    print("\nTop trade corridors:")
    print(
        latest.sort_values("trade_value_bn_usd", ascending=False)
        .loc[
            :,
            [
                "corridor",
                "trade_category",
                "trade_value_bn_usd",
                "effective_tariff_rate_pct",
                "concentration_risk",
            ],
        ]
        .head(top_n)
        .to_string(index=False)
    )

    print("\nHighest concentration-risk corridors:")
    print(
        latest.sort_values("concentration_risk", ascending=False)
        .loc[:, ["corridor", "trade_category", "trade_value_bn_usd", "concentration_risk"]]
        .head(top_n)
        .to_string(index=False)
    )


def analyze_shipping(shipping: pd.DataFrame) -> None:
    section("Shipping Rate And Delivery Stress")
    metrics = [
        "baltic_dry_index",
        "container_rate_usd_40ft",
        "air_cargo_rate_usd_kg",
        "supply_chain_pressure_index",
        "on_time_delivery_pct",
    ]
    rows = []
    for metric in metrics:
        max_idx = shipping[metric].idxmax()
        min_idx = shipping[metric].idxmin()
        rows.append(
            {
                "metric": metric,
                "peak_date": shipping.loc[max_idx, "date"],
                "peak_value": shipping.loc[max_idx, metric],
                "trough_date": shipping.loc[min_idx, "date"],
                "trough_value": shipping.loc[min_idx, metric],
            }
        )
    print(pd.DataFrame(rows).to_string(index=False))

    print("\nRecent annual averages:")
    print(
        shipping[shipping["year"].isin([2019, 2020, 2021, 2022, 2023, 2024])]
        .groupby("year")[
            [
                "container_rate_usd_40ft",
                "supply_chain_pressure_index",
                "on_time_delivery_pct",
            ]
        ]
        .mean()
        .round(3)
        .to_string()
    )


def analyze_ports(ports: pd.DataFrame, top_n: int) -> None:
    section("Port Congestion")
    print("Annual congestion profile:")
    print(
        ports.groupby("year")[
            [
                "congestion_index",
                "avg_wait_days",
                "vessels_at_anchor",
                "berth_delay_hrs",
                "port_utilization_pct",
            ]
        ]
        .mean()
        .round(3)
        .to_string()
    )

    print("\nHighest average congestion by port:")
    print(
        ports.groupby(["port", "country", "region"])[
            ["congestion_index", "avg_wait_days", "berth_delay_hrs"]
        ]
        .mean()
        .sort_values("congestion_index", ascending=False)
        .head(top_n)
        .round(3)
        .to_string()
    )


def analyze_industry(industry: pd.DataFrame, top_n: int) -> None:
    section("Industry Exposure")
    latest_year = int(industry["year"].max())
    latest = industry[industry["year"] == latest_year].copy()

    print(f"Top industry vulnerability scores in {latest_year}:")
    print(
        latest.sort_values("overall_vulnerability", ascending=False)
        .loc[
            :,
            [
                "industry",
                "overall_vulnerability",
                "inventory_days",
                "supplier_concentration_hhi",
                "just_in_time_dependency",
                "nearshoring_score_2024",
            ],
        ]
        .head(top_n)
        .to_string(index=False)
    )

    print("\nCorrelation with overall vulnerability:")
    corr = latest[
        [
            "overall_vulnerability",
            "supplier_concentration_hhi",
            "just_in_time_dependency",
            "inventory_days",
            "nearshoring_score_2024",
        ]
    ].corr()["overall_vulnerability"]
    print(corr.round(3).to_string())


def analyze_events(events: pd.DataFrame, top_n: int) -> None:
    section("Disruption Events")
    print("Events by severity:")
    print(events["severity"].value_counts().to_string())

    print("\nEvents by disruption type:")
    print(events["disruption_type"].value_counts().head(top_n).to_string())

    print("\nLongest recovery tails:")
    print(
        events.sort_values(
            ["recovery_months", "trade_volume_impact_pct"],
            ascending=[False, True],
        )
        .loc[
            :,
            [
                "date",
                "event_name",
                "disruption_type",
                "severity",
                "duration_days",
                "trade_volume_impact_pct",
                "recovery_months",
            ],
        ]
        .head(top_n)
        .to_string(index=False)
    )


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=Path("dataset"),
        help="Directory containing the CSV dataset files.",
    )
    parser.add_argument("--top-n", type=int, default=10, help="Number of rows in top-N tables.")
    args = parser.parse_args()

    data = load_data(args.dataset_dir)

    section("Dataset Inventory")
    print(dataset_inventory(data).to_string(index=False))
    analyze_trade(data["trade"], args.top_n)
    analyze_shipping(data["shipping"])
    analyze_ports(data["ports"], args.top_n)
    analyze_industry(data["industry"], args.top_n)
    analyze_events(data["events"], args.top_n)


if __name__ == "__main__":
    main()
