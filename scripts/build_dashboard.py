"""Build a static HTML dashboard from the supply chain CSV datasets."""

from __future__ import annotations

import argparse
import sys
from html import escape
from pathlib import Path
from typing import Callable, Iterable

import pandas as pd


DATASET_FILES = {
    "trade": "trade_flows.csv",
    "shipping": "shipping_rates.csv",
    "ports": "port_congestion.csv",
    "industry": "industry_exposure.csv",
    "events": "disruption_events.csv",
}

COLORS = {
    "teal": "#087f8c",
    "blue": "#2f6fbd",
    "amber": "#c77700",
    "red": "#b84545",
    "green": "#2f7d32",
    "ink": "#172026",
    "muted": "#65717f",
    "grid": "#dfe6ee",
}


def load_data(dataset_dir: Path) -> dict[str, pd.DataFrame]:
    missing = [name for name in DATASET_FILES.values() if not (dataset_dir / name).exists()]
    if missing:
        raise FileNotFoundError(f"Missing dataset files: {', '.join(missing)}")

    return {
        key: pd.read_csv(dataset_dir / filename)
        for key, filename in DATASET_FILES.items()
    }


def fmt_billions(value: float) -> str:
    if abs(value) >= 1_000:
        return f"USD {value / 1_000:,.2f}T"
    return f"USD {value:,.2f}B"


def fmt_dollars(value: float) -> str:
    return f"USD {value:,.0f}"


def fmt_number(value: float, digits: int = 2) -> str:
    return f"{value:,.{digits}f}"


def fmt_pct(value: float) -> str:
    return f"{value:.1%}"


def fmt_pct_points(value: float) -> str:
    return f"{value:.1f}%"


def clean_label(value: object, max_len: int = 34) -> str:
    text = str(value)
    if len(text) <= max_len:
        return text
    return text[: max_len - 3].rstrip() + "..."


def safe_id(text: str) -> str:
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in text).strip("-")


def svg_text(x: float, y: float, text: object, class_name: str = "", anchor: str = "start") -> str:
    cls = f' class="{class_name}"' if class_name else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{cls}>'
        f"{escape(str(text))}</text>"
    )


def line_chart(
    labels: list[str],
    series: list[dict[str, object]],
    *,
    y_formatter: Callable[[float], str] = lambda value: f"{value:,.0f}",
    force_zero: bool = False,
    height: int = 290,
) -> str:
    width = 900
    left = 68
    right = 24
    top = 26
    bottom = 46
    plot_w = width - left - right
    plot_h = height - top - bottom
    values = [
        float(value)
        for item in series
        for value in item["values"]  # type: ignore[index]
        if pd.notna(value)
    ]
    y_min = min(values)
    y_max = max(values)
    if force_zero and y_min > 0:
        y_min = 0.0
    if y_min == y_max:
        y_min -= 1.0
        y_max += 1.0
    padding = (y_max - y_min) * 0.08
    if not force_zero:
        y_min -= padding
    y_max += padding

    def x_at(index: int) -> float:
        if len(labels) == 1:
            return left + plot_w / 2
        return left + (index / (len(labels) - 1)) * plot_w

    def y_at(value: float) -> float:
        return top + ((y_max - value) / (y_max - y_min)) * plot_h

    ticks = []
    for idx in range(5):
        value = y_min + ((y_max - y_min) / 4) * idx
        y = y_at(value)
        ticks.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" class="grid-line" />'
        )
        ticks.append(svg_text(left - 12, y + 4, y_formatter(value), "axis-label", "end"))

    label_indexes = {0, len(labels) - 1, len(labels) // 2}
    if len(labels) <= 8:
        label_indexes = set(range(len(labels)))
    x_labels = [
        svg_text(x_at(idx), height - 16, labels[idx], "axis-label", "middle")
        for idx in sorted(label_indexes)
    ]

    polylines = []
    last_points = []
    for item in series:
        values_for_series = [float(value) for value in item["values"]]  # type: ignore[index]
        points = " ".join(
            f"{x_at(idx):.1f},{y_at(value):.1f}"
            for idx, value in enumerate(values_for_series)
            if pd.notna(value)
        )
        color = str(item["color"])
        polylines.append(
            f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3" '
            'stroke-linecap="round" stroke-linejoin="round" />'
        )
        last_value = values_for_series[-1]
        last_points.append(
            f'<circle cx="{x_at(len(labels) - 1):.1f}" cy="{y_at(last_value):.1f}" '
            f'r="4.5" fill="{color}" />'
        )

    legend = "".join(
        '<span class="legend-item">'
        f'<span class="legend-swatch" style="background:{escape(str(item["color"]))}"></span>'
        f'{escape(str(item["name"]))}</span>'
        for item in series
    )

    return f"""
    <div class="chart-legend">{legend}</div>
    <svg class="line-chart" viewBox="0 0 {width} {height}" role="img" aria-label="Line chart">
      <rect x="0" y="0" width="{width}" height="{height}" fill="transparent" />
      {''.join(ticks)}
      <line x1="{left}" y1="{height - bottom}" x2="{width - right}" y2="{height - bottom}" class="axis-line" />
      <line x1="{left}" y1="{top}" x2="{left}" y2="{height - bottom}" class="axis-line" />
      {''.join(x_labels)}
      {''.join(polylines)}
      {''.join(last_points)}
    </svg>
    """


def horizontal_bar_chart(
    rows: Iterable[dict[str, object]],
    *,
    label_key: str,
    value_key: str,
    value_formatter: Callable[[float], str],
    colors: list[str],
    max_label_len: int = 28,
) -> str:
    row_list = list(rows)
    max_value = max(float(row[value_key]) for row in row_list) if row_list else 1.0
    bars = []
    for idx, row in enumerate(row_list):
        value = float(row[value_key])
        pct = 0 if max_value == 0 else (value / max_value) * 100
        color = colors[idx % len(colors)]
        label = clean_label(row[label_key], max_label_len)
        bars.append(
            f"""
            <div class="bar-row">
              <div class="bar-label" title="{escape(str(row[label_key]))}">{escape(label)}</div>
              <div class="bar-track">
                <span class="bar-fill" style="width:{pct:.2f}%; background:{color}"></span>
              </div>
              <div class="bar-value">{escape(value_formatter(value))}</div>
            </div>
            """
        )
    return f'<div class="bar-chart">{"".join(bars)}</div>'


def metric_card(label: str, value: str, note: str, tone: str) -> str:
    return f"""
    <article class="metric metric-{safe_id(tone)}">
      <p>{escape(label)}</p>
      <strong>{escape(value)}</strong>
      <span>{escape(note)}</span>
    </article>
    """


def table_html(
    rows: Iterable[dict[str, object]],
    columns: list[tuple[str, str, Callable[[object], str]]],
) -> str:
    header = "".join(f"<th>{escape(label)}</th>" for _, label, _ in columns)
    body_rows = []
    for row in rows:
        cells = []
        for key, _, formatter in columns:
            cells.append(f"<td>{escape(formatter(row[key]))}</td>")
        body_rows.append(f"<tr>{''.join(cells)}</tr>")
    return f"""
    <div class="table-scroll">
      <table>
        <thead><tr>{header}</tr></thead>
        <tbody>{''.join(body_rows)}</tbody>
      </table>
    </div>
    """


def build_context(data: dict[str, pd.DataFrame]) -> dict[str, object]:
    trade = data["trade"]
    shipping = data["shipping"]
    ports = data["ports"]
    industry = data["industry"]
    events = data["events"]

    annual_trade = trade.groupby("year")["trade_value_bn_usd"].sum().sort_index()
    trade_start = int(annual_trade.index.min())
    trade_end = int(annual_trade.index.max())
    trade_cagr = (annual_trade.loc[trade_end] / annual_trade.loc[trade_start]) ** (
        1 / (trade_end - trade_start)
    ) - 1

    latest_trade = trade[trade["year"] == trade_end].copy()
    latest_trade["corridor"] = latest_trade["exporter"] + " -> " + latest_trade["importer"]
    top_trade = latest_trade.sort_values("trade_value_bn_usd", ascending=False).head(8)
    risk_trade = latest_trade.sort_values("concentration_risk", ascending=False).head(8)

    shipping_recent = (
        shipping[shipping["year"].between(2019, 2024)]
        .groupby("year")[
            ["container_rate_usd_40ft", "supply_chain_pressure_index", "on_time_delivery_pct"]
        ]
        .mean()
        .sort_index()
    )
    container_peak = shipping.loc[shipping["container_rate_usd_40ft"].idxmax()]
    pressure_peak = shipping.loc[shipping["supply_chain_pressure_index"].idxmax()]
    on_time_trough = shipping.loc[shipping["on_time_delivery_pct"].idxmin()]

    annual_ports = (
        ports.groupby("year")[
            ["congestion_index", "avg_wait_days", "vessels_at_anchor", "berth_delay_hrs"]
        ]
        .mean()
        .sort_index()
    )
    latest_port_year = int(ports["year"].max())
    port_2024 = (
        ports[ports["year"] == latest_port_year]
        .groupby(["port", "country", "region"], as_index=False)[
            ["congestion_index", "avg_wait_days", "berth_delay_hrs"]
        ]
        .mean()
        .sort_values("congestion_index", ascending=False)
        .head(8)
    )

    latest_industry_year = int(industry["year"].max())
    latest_industry = (
        industry[industry["year"] == latest_industry_year]
        .sort_values("overall_vulnerability", ascending=False)
        .copy()
    )
    top_industry = latest_industry.head(10)
    vulnerability_corr = latest_industry[
        [
            "overall_vulnerability",
            "supplier_concentration_hhi",
            "just_in_time_dependency",
            "inventory_days",
            "nearshoring_score_2024",
        ]
    ].corr()["overall_vulnerability"]

    event_counts = events["severity"].value_counts().rename_axis("severity").reset_index(name="count")
    event_counts = event_counts.sort_values("count", ascending=False)
    longest_recovery = events.sort_values(
        ["recovery_months", "trade_volume_impact_pct"],
        ascending=[False, True],
    ).head(8)

    return {
        "trade_start": trade_start,
        "trade_end": trade_end,
        "trade_cagr": trade_cagr,
        "annual_trade": annual_trade,
        "top_trade": top_trade,
        "risk_trade": risk_trade,
        "shipping_recent": shipping_recent,
        "container_peak": container_peak,
        "pressure_peak": pressure_peak,
        "on_time_trough": on_time_trough,
        "annual_ports": annual_ports,
        "latest_port_year": latest_port_year,
        "port_2024": port_2024,
        "latest_industry_year": latest_industry_year,
        "top_industry": top_industry,
        "vulnerability_corr": vulnerability_corr,
        "event_counts": event_counts,
        "longest_recovery": longest_recovery,
        "events": events,
        "trade": trade,
        "shipping": shipping,
        "ports": ports,
        "industry": industry,
    }


def render_dashboard(context: dict[str, object]) -> str:
    annual_trade: pd.Series = context["annual_trade"]  # type: ignore[assignment]
    shipping_recent: pd.DataFrame = context["shipping_recent"]  # type: ignore[assignment]
    annual_ports: pd.DataFrame = context["annual_ports"]  # type: ignore[assignment]
    top_industry: pd.DataFrame = context["top_industry"]  # type: ignore[assignment]
    port_2024: pd.DataFrame = context["port_2024"]  # type: ignore[assignment]
    top_trade: pd.DataFrame = context["top_trade"]  # type: ignore[assignment]
    risk_trade: pd.DataFrame = context["risk_trade"]  # type: ignore[assignment]
    event_counts: pd.DataFrame = context["event_counts"]  # type: ignore[assignment]
    longest_recovery: pd.DataFrame = context["longest_recovery"]  # type: ignore[assignment]
    vulnerability_corr: pd.Series = context["vulnerability_corr"]  # type: ignore[assignment]
    container_peak: pd.Series = context["container_peak"]  # type: ignore[assignment]
    pressure_peak: pd.Series = context["pressure_peak"]  # type: ignore[assignment]
    on_time_trough: pd.Series = context["on_time_trough"]  # type: ignore[assignment]
    events: pd.DataFrame = context["events"]  # type: ignore[assignment]
    trade: pd.DataFrame = context["trade"]  # type: ignore[assignment]

    trade_chart = line_chart(
        [str(year) for year in annual_trade.index],
        [
            {
                "name": "Tracked trade value",
                "values": annual_trade.tolist(),
                "color": COLORS["teal"],
            }
        ],
        y_formatter=lambda value: f"{value / 1_000:.1f}T",
        force_zero=True,
    )

    freight_chart = line_chart(
        [str(year) for year in shipping_recent.index],
        [
            {
                "name": "Container rate per 40ft",
                "values": shipping_recent["container_rate_usd_40ft"].tolist(),
                "color": COLORS["amber"],
            }
        ],
        y_formatter=lambda value: f"{value / 1_000:.1f}k",
        force_zero=True,
    )

    pressure_chart = line_chart(
        [str(year) for year in shipping_recent.index],
        [
            {
                "name": "Supply chain pressure",
                "values": shipping_recent["supply_chain_pressure_index"].tolist(),
                "color": COLORS["red"],
            }
        ],
        y_formatter=lambda value: f"{value:.1f}",
        force_zero=True,
    )

    port_chart = line_chart(
        [str(year) for year in annual_ports.index],
        [
            {
                "name": "Congestion index",
                "values": annual_ports["congestion_index"].tolist(),
                "color": COLORS["blue"],
            }
        ],
        y_formatter=lambda value: f"{value:.1f}",
        force_zero=True,
    )

    industry_bars = horizontal_bar_chart(
        top_industry.to_dict("records"),
        label_key="industry",
        value_key="overall_vulnerability",
        value_formatter=lambda value: fmt_number(value, 2),
        colors=[COLORS["red"], COLORS["amber"], COLORS["teal"], COLORS["blue"], COLORS["green"]],
    )

    port_bars = horizontal_bar_chart(
        port_2024.assign(port_label=port_2024["port"] + ", " + port_2024["country"]).to_dict(
            "records"
        ),
        label_key="port_label",
        value_key="congestion_index",
        value_formatter=lambda value: fmt_number(value, 2),
        colors=[COLORS["blue"], COLORS["teal"], COLORS["amber"], COLORS["red"], COLORS["green"]],
    )

    event_bars = horizontal_bar_chart(
        event_counts.to_dict("records"),
        label_key="severity",
        value_key="count",
        value_formatter=lambda value: f"{value:.0f}",
        colors=[COLORS["red"], COLORS["amber"], COLORS["teal"]],
        max_label_len=16,
    )

    top_trade_table = table_html(
        top_trade.to_dict("records"),
        [
            ("corridor", "Corridor", str),
            ("trade_category", "Category", str),
            ("trade_value_bn_usd", "Value", lambda value: fmt_billions(float(value))),
            ("effective_tariff_rate_pct", "Tariff", lambda value: fmt_pct_points(float(value))),
            ("concentration_risk", "Risk", lambda value: fmt_number(float(value), 3)),
        ],
    )

    risk_trade_table = table_html(
        risk_trade.to_dict("records"),
        [
            ("corridor", "Corridor", str),
            ("trade_category", "Category", str),
            ("trade_value_bn_usd", "Value", lambda value: fmt_billions(float(value))),
            ("concentration_risk", "Risk", lambda value: fmt_number(float(value), 3)),
        ],
    )

    event_table = table_html(
        longest_recovery.to_dict("records"),
        [
            ("date", "Date", str),
            ("event_name", "Event", str),
            ("severity", "Severity", str),
            ("duration_days", "Days", lambda value: f"{float(value):,.0f}"),
            ("recovery_months", "Recovery", lambda value: f"{float(value):,.0f} mo"),
        ],
    )

    data_quality_table = table_html(
        [
            {
                "dataset": name,
                "rows": len(df),
                "columns": len(df.columns),
                "duplicates": int(df.duplicated().sum()),
                "missing": int(df.isna().sum().sum()),
            }
            for name, df in [
                ("trade_flows", context["trade"]),
                ("shipping_rates", context["shipping"]),
                ("port_congestion", context["ports"]),
                ("industry_exposure", context["industry"]),
                ("disruption_events", context["events"]),
            ]
        ],
        [
            ("dataset", "Dataset", str),
            ("rows", "Rows", lambda value: f"{float(value):,.0f}"),
            ("columns", "Cols", lambda value: f"{float(value):,.0f}"),
            ("duplicates", "Dupes", lambda value: f"{float(value):,.0f}"),
            ("missing", "Missing", lambda value: f"{float(value):,.0f}"),
        ],
    )

    trade_latest_value = annual_trade.loc[context["trade_end"]]  # type: ignore[index]
    trade_start_value = annual_trade.loc[context["trade_start"]]  # type: ignore[index]
    latest_shipping = shipping_recent.loc[2024]
    port_2024_index = annual_ports.loc[context["latest_port_year"], "congestion_index"]  # type: ignore[index]
    port_peak_year = int(annual_ports["congestion_index"].idxmax())
    top_industry_row = top_industry.iloc[0]
    extreme_events = int((events["severity"] == "extreme").sum())
    active_lanes = int(trade[trade["year"] == context["trade_end"]]["trade_active"].sum())  # type: ignore[index]

    metrics = "".join(
        [
            metric_card(
                f"Tracked trade value {context['trade_end']}",
                fmt_billions(float(trade_latest_value)),
                f"{fmt_pct(float(context['trade_cagr']))} CAGR from {context['trade_start']}",
                "teal",
            ),
            metric_card(
                "Container rate average 2024",
                fmt_dollars(float(latest_shipping["container_rate_usd_40ft"])),
                f"Peak {fmt_dollars(float(container_peak['container_rate_usd_40ft']))} in {container_peak['date']}",
                "amber",
            ),
            metric_card(
                "Supply chain pressure peak",
                fmt_number(float(pressure_peak["supply_chain_pressure_index"]), 2),
                f"{pressure_peak['date']} pressure index high",
                "red",
            ),
            metric_card(
                f"Port congestion {context['latest_port_year']}",
                fmt_number(float(port_2024_index), 2),
                f"Peak annual average {port_peak_year}: {fmt_number(float(annual_ports.loc[port_peak_year, 'congestion_index']), 2)}",
                "blue",
            ),
            metric_card(
                f"Top vulnerable industry {context['latest_industry_year']}",
                str(top_industry_row["industry"]),
                f"Score {fmt_number(float(top_industry_row['overall_vulnerability']), 2)}",
                "green",
            ),
            metric_card(
                "Extreme disruptions",
                f"{extreme_events}",
                f"{len(events)} total events through {int(events['year'].max())}",
                "red",
            ),
        ]
    )

    trade_growth_note = (
        f"Tracked trade increased from {fmt_billions(float(trade_start_value))} "
        f"to {fmt_billions(float(trade_latest_value))}."
    )
    delivery_note = (
        f"On-time delivery trough: {fmt_pct(float(on_time_trough['on_time_delivery_pct']))} "
        f"in {on_time_trough['date']}."
    )
    corr_jit = vulnerability_corr["just_in_time_dependency"]
    corr_inventory = vulnerability_corr["inventory_days"]

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Supply Chain Risk Dashboard</title>
  <style>
    :root {{
      --bg: #f6f8fa;
      --surface: #ffffff;
      --ink: #172026;
      --muted: #65717f;
      --border: #dfe6ee;
      --teal: {COLORS['teal']};
      --blue: {COLORS['blue']};
      --amber: {COLORS['amber']};
      --red: {COLORS['red']};
      --green: {COLORS['green']};
    }}

    * {{
      box-sizing: border-box;
    }}

    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      line-height: 1.45;
    }}

    .dashboard {{
      width: min(1440px, 100%);
      margin: 0 auto;
      padding: 28px clamp(16px, 3vw, 40px) 42px;
    }}

    .page-header {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) auto;
      gap: 18px;
      align-items: end;
      padding: 8px 0 22px;
      border-bottom: 1px solid var(--border);
    }}

    .eyebrow {{
      color: var(--teal);
      font-size: 0.78rem;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0;
      margin-bottom: 8px;
    }}

    h1, h2, h3, p {{
      margin: 0;
    }}

    h1 {{
      font-size: clamp(1.9rem, 4vw, 3.8rem);
      line-height: 1.02;
      letter-spacing: 0;
      max-width: 940px;
    }}

    .lede {{
      max-width: 920px;
      color: var(--muted);
      font-size: 1rem;
      margin-top: 12px;
    }}

    .stamp {{
      color: var(--muted);
      border: 1px solid var(--border);
      background: var(--surface);
      border-radius: 8px;
      padding: 10px 12px;
      font-size: 0.86rem;
      white-space: nowrap;
    }}

    .metric-grid {{
      display: grid;
      grid-template-columns: repeat(6, minmax(0, 1fr));
      gap: 12px;
      margin: 22px 0;
    }}

    .metric {{
      min-height: 136px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 4px solid var(--teal);
      border-radius: 8px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
      min-width: 0;
    }}

    .metric p {{
      color: var(--muted);
      font-size: 0.78rem;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0;
    }}

    .metric strong {{
      display: block;
      font-size: clamp(1.15rem, 2.2vw, 1.75rem);
      line-height: 1.08;
      overflow-wrap: anywhere;
    }}

    .metric span {{
      color: var(--muted);
      font-size: 0.84rem;
    }}

    .metric-teal {{ border-top-color: var(--teal); }}
    .metric-blue {{ border-top-color: var(--blue); }}
    .metric-amber {{ border-top-color: var(--amber); }}
    .metric-red {{ border-top-color: var(--red); }}
    .metric-green {{ border-top-color: var(--green); }}

    .panel-grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
      margin-top: 16px;
    }}

    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 18px;
      min-width: 0;
    }}

    .wide {{
      grid-column: 1 / -1;
    }}

    .panel-head {{
      display: flex;
      justify-content: space-between;
      gap: 12px;
      align-items: flex-start;
      margin-bottom: 14px;
    }}

    .panel h2 {{
      font-size: 1.05rem;
      line-height: 1.2;
    }}

    .panel-note {{
      color: var(--muted);
      font-size: 0.88rem;
      max-width: 760px;
      margin-top: 5px;
    }}

    .pill {{
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 4px 8px;
      color: var(--muted);
      font-size: 0.78rem;
      white-space: nowrap;
    }}

    .chart-legend {{
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
      color: var(--muted);
      font-size: 0.85rem;
      margin-bottom: 6px;
    }}

    .legend-item {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}

    .legend-swatch {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      display: inline-block;
    }}

    .line-chart {{
      width: 100%;
      height: auto;
      display: block;
    }}

    .grid-line {{
      stroke: var(--border);
      stroke-width: 1;
    }}

    .axis-line {{
      stroke: #9aa7b4;
      stroke-width: 1;
    }}

    .axis-label {{
      fill: var(--muted);
      font-size: 12px;
    }}

    .bar-chart {{
      display: grid;
      gap: 10px;
    }}

    .bar-row {{
      display: grid;
      grid-template-columns: minmax(120px, 1.1fr) minmax(130px, 2fr) minmax(58px, auto);
      gap: 10px;
      align-items: center;
      min-height: 30px;
    }}

    .bar-label {{
      color: var(--ink);
      font-size: 0.9rem;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}

    .bar-track {{
      height: 12px;
      background: #eef2f5;
      border-radius: 999px;
      overflow: hidden;
    }}

    .bar-fill {{
      display: block;
      height: 100%;
      border-radius: 999px;
    }}

    .bar-value {{
      color: var(--muted);
      font-variant-numeric: tabular-nums;
      font-size: 0.88rem;
      text-align: right;
      white-space: nowrap;
    }}

    .insight-grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
      margin-top: 12px;
    }}

    .insight {{
      border-left: 4px solid var(--teal);
      background: #f9fbfc;
      padding: 12px;
      border-radius: 8px;
    }}

    .insight strong {{
      display: block;
      margin-bottom: 4px;
    }}

    .insight span {{
      color: var(--muted);
      font-size: 0.9rem;
    }}

    .table-scroll {{
      overflow-x: auto;
      border: 1px solid var(--border);
      border-radius: 8px;
    }}

    table {{
      width: 100%;
      min-width: 720px;
      border-collapse: collapse;
      font-size: 0.88rem;
    }}

    th, td {{
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      vertical-align: top;
    }}

    th {{
      background: #f2f5f8;
      color: var(--muted);
      font-size: 0.76rem;
      text-transform: uppercase;
      letter-spacing: 0;
    }}

    tbody tr:last-child td {{
      border-bottom: 0;
    }}

    td {{
      color: var(--ink);
    }}

    footer {{
      color: var(--muted);
      margin-top: 22px;
      padding-top: 18px;
      border-top: 1px solid var(--border);
      font-size: 0.86rem;
    }}

    @media (max-width: 1180px) {{
      .metric-grid {{
        grid-template-columns: repeat(3, minmax(0, 1fr));
      }}
    }}

    @media (max-width: 860px) {{
      .dashboard {{
        padding: 20px 14px 32px;
      }}

      .page-header {{
        grid-template-columns: 1fr;
        align-items: start;
      }}

      .stamp {{
        white-space: normal;
      }}

      .metric-grid,
      .panel-grid,
      .insight-grid {{
        grid-template-columns: 1fr;
      }}

      .bar-row {{
        grid-template-columns: 1fr;
        gap: 5px;
      }}

      .bar-value {{
        text-align: left;
      }}
    }}
  </style>
</head>
<body>
  <main class="dashboard">
    <header class="page-header">
      <div>
        <div class="eyebrow">Supply Chain Risk Analytics</div>
        <h1>Executive Dashboard</h1>
        <p class="lede">Integrated view of corridor value, freight stress, port congestion, industry exposure, and named disruption events.</p>
      </div>
      <div class="stamp">Core data through {context['trade_end']} &bull; Events through {int(events['year'].max())}</div>
    </header>

    <section class="metric-grid" aria-label="Key metrics">
      {metrics}
    </section>

    <section class="panel-grid">
      <article class="panel wide">
        <div class="panel-head">
          <div>
            <h2>Trade Value Trend</h2>
            <p class="panel-note">{escape(trade_growth_note)} Active 2024 lanes: {active_lanes}.</p>
          </div>
          <span class="pill">{context['trade_start']}-{context['trade_end']}</span>
        </div>
        {trade_chart}
      </article>

      <article class="panel">
        <div class="panel-head">
          <div>
            <h2>Container Freight Reset</h2>
            <p class="panel-note">Average annual container rates remain above the 2019 baseline after the 2021 peak.</p>
          </div>
          <span class="pill">USD / 40ft</span>
        </div>
        {freight_chart}
      </article>

      <article class="panel">
        <div class="panel-head">
          <div>
            <h2>Supply Chain Pressure</h2>
            <p class="panel-note">{escape(delivery_note)}</p>
          </div>
          <span class="pill">Index</span>
        </div>
        {pressure_chart}
      </article>

      <article class="panel">
        <div class="panel-head">
          <div>
            <h2>Port Congestion Cycle</h2>
            <p class="panel-note">2021 was the highest-stress year in the port panel, followed by partial normalization.</p>
          </div>
          <span class="pill">Annual avg</span>
        </div>
        {port_chart}
      </article>

      <article class="panel">
        <div class="panel-head">
          <div>
            <h2>Most Congested Ports</h2>
            <p class="panel-note">Average congestion index by port in {context['latest_port_year']}.</p>
          </div>
          <span class="pill">Top 8</span>
        </div>
        {port_bars}
      </article>

      <article class="panel">
        <div class="panel-head">
          <div>
            <h2>Industry Vulnerability</h2>
            <p class="panel-note">Overall vulnerability scores in {context['latest_industry_year']}.</p>
          </div>
          <span class="pill">Top 10</span>
        </div>
        {industry_bars}
      </article>

      <article class="panel">
        <div class="panel-head">
          <div>
            <h2>Event Severity Mix</h2>
            <p class="panel-note">Named disruption events by severity, through {int(events['year'].max())}.</p>
          </div>
          <span class="pill">{len(events)} events</span>
        </div>
        {event_bars}
      </article>

      <article class="panel wide">
        <div class="panel-head">
          <div>
            <h2>Exposure Readout</h2>
            <p class="panel-note">Cross-sectional relationships in the {context['latest_industry_year']} industry panel.</p>
          </div>
          <span class="pill">Correlation</span>
        </div>
        <div class="insight-grid">
          <div class="insight">
            <strong>JIT dependency</strong>
            <span>Correlation with vulnerability: {fmt_number(float(corr_jit), 3)}.</span>
          </div>
          <div class="insight">
            <strong>Inventory buffer</strong>
            <span>Correlation with vulnerability: {fmt_number(float(corr_inventory), 3)}.</span>
          </div>
          <div class="insight">
            <strong>Peak freight shock</strong>
            <span>Container rates reached {fmt_dollars(float(container_peak['container_rate_usd_40ft']))} in {container_peak['date']}.</span>
          </div>
        </div>
      </article>

      <article class="panel">
        <div class="panel-head">
          <div>
            <h2>Largest 2024 Trade Corridors</h2>
            <p class="panel-note">Corridors ranked by tracked trade value.</p>
          </div>
          <span class="pill">Top 8</span>
        </div>
        {top_trade_table}
      </article>

      <article class="panel">
        <div class="panel-head">
          <div>
            <h2>Highest Concentration Risk</h2>
            <p class="panel-note">Corridors ranked by concentration-risk score.</p>
          </div>
          <span class="pill">Top 8</span>
        </div>
        {risk_trade_table}
      </article>

      <article class="panel wide">
        <div class="panel-head">
          <div>
            <h2>Longest Recovery Events</h2>
            <p class="panel-note">Events with the longest estimated recovery windows.</p>
          </div>
          <span class="pill">Recovery months</span>
        </div>
        {event_table}
      </article>

      <article class="panel wide">
        <div class="panel-head">
          <div>
            <h2>Data Quality Snapshot</h2>
            <p class="panel-note">Basic checks from the loaded CSV files.</p>
          </div>
          <span class="pill">CSV audit</span>
        </div>
        {data_quality_table}
      </article>
    </section>

    <footer>
      Dataset source metadata and licensing are not included in this repository. Validate provenance before using the dashboard for production decisions.
    </footer>
  </main>
</body>
</html>
"""


def build_dashboard(dataset_dir: Path, output: Path) -> None:
    data = load_data(dataset_dir)
    context = build_context(data)
    html = render_dashboard(context)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")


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
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("dashboard") / "index.html",
        help="Output path for the generated dashboard HTML.",
    )
    args = parser.parse_args()

    build_dashboard(args.dataset_dir, args.output)
    print(f"Dashboard written to {args.output}")


if __name__ == "__main__":
    main()
