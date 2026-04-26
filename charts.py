"""All Plotly chart builders for the Energy Dashboard."""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

ENERGY_COLORS = {
    "Coal":         "#6b7280",
    "Oil & Gas":    "#f59e0b",
    "Nuclear":      "#8b5cf6",
    "Hydro":        "#3b82f6",
    "Wind & Solar": "#10b981",
}
REGION_COLORS = px.colors.qualitative.Bold
DARK = "plotly_dark"
FONT = "Inter, sans-serif"
RENEWABLE = ["Hydro", "Wind & Solar"]
FOSSIL   = ["Coal", "Oil & Gas"]


def _base_layout(fig, title="", height=420):
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#e2e8f0", family=FONT)),
        paper_bgcolor="rgba(15,20,40,0)",
        plot_bgcolor="rgba(15,20,40,0)",
        font=dict(family=FONT, color="#cbd5e1"),
        height=height,
        margin=dict(l=10, r=10, t=50, b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
    )
    return fig


# ── 1. Choropleth world map ────────────────────────────────────────────────
def choropleth_map(df: pd.DataFrame, year: int, energy_type: str = "All") -> go.Figure:
    sub = df[df["year"] == year]
    if energy_type != "All":
        sub = sub[sub["energy_type"] == energy_type]
    agg = sub.groupby(["country","iso_code"], as_index=False)["consumption_twh"].sum()
    fig = px.choropleth(
        agg, locations="iso_code", color="consumption_twh",
        hover_name="country",
        color_continuous_scale=["#0f172a","#1e3a5f","#0ea5e9","#38bdf8","#bae6fd"],
        labels={"consumption_twh": "TWh"},
        template=DARK,
    )
    fig.update_geos(showframe=False, showcoastlines=True,
                    coastlinecolor="#334155", bgcolor="rgba(0,0,0,0)",
                    landcolor="#1e293b", oceancolor="#0c1929",
                    showlakes=True, lakecolor="#0c1929")
    fig.update_coloraxes(colorbar=dict(tickfont=dict(color="#94a3b8"), title="TWh"))
    _base_layout(fig, f"Global Energy Consumption — {year}", height=460)
    return fig


# ── 2. Regional stacked bar ────────────────────────────────────────────────
def regional_bar(df: pd.DataFrame, year: int, energy_type: str = "All") -> go.Figure:
    sub = df[df["year"] == year]
    if energy_type != "All":
        sub = sub[sub["energy_type"] == energy_type]
    agg = sub.groupby(["region","energy_type"], as_index=False)["consumption_twh"].sum()
    fig = px.bar(agg, x="region", y="consumption_twh", color="energy_type",
                 color_discrete_map=ENERGY_COLORS,
                 labels={"consumption_twh":"TWh","energy_type":"Source"},
                 template=DARK, barmode="stack")
    fig.update_traces(marker_line_width=0)
    _base_layout(fig, f"Energy by Region ({year})", height=380)
    return fig


# ── 3. Country stacked-area trend ──────────────────────────────────────────
def country_area_chart(df: pd.DataFrame, countries: list, energy_type: str = "All") -> go.Figure:
    sub = df[df["country"].isin(countries)]
    if energy_type != "All":
        sub = sub[sub["energy_type"] == energy_type]
    agg = sub.groupby(["year","energy_type"], as_index=False)["consumption_twh"].sum()
    fig = px.area(agg, x="year", y="consumption_twh", color="energy_type",
                  color_discrete_map=ENERGY_COLORS,
                  labels={"consumption_twh":"TWh","energy_type":"Source"},
                  template=DARK)
    fig.update_traces(line=dict(width=1))
    _base_layout(fig, "Energy Consumption Over Time", height=380)
    return fig


# ── 4. Energy-mix grouped bar ──────────────────────────────────────────────
def energy_mix_bar(df: pd.DataFrame, countries: list, year: int) -> go.Figure:
    sub = df[(df["country"].isin(countries)) & (df["year"] == year)]
    agg = sub.groupby(["country","energy_type"], as_index=False)["consumption_twh"].sum()
    fig = px.bar(agg, x="country", y="consumption_twh", color="energy_type",
                 barmode="group", color_discrete_map=ENERGY_COLORS,
                 labels={"consumption_twh":"TWh","energy_type":"Source"},
                 template=DARK)
    fig.update_traces(marker_line_width=0)
    _base_layout(fig, f"Energy Mix by Country ({year})", height=380)
    return fig


# ── 5. Donut chart ─────────────────────────────────────────────────────────
def donut_chart(df: pd.DataFrame, country: str, year: int) -> go.Figure:
    sub = df[(df["country"] == country) & (df["year"] == year)]
    agg = sub.groupby("energy_type", as_index=False)["consumption_twh"].sum()
    fig = go.Figure(go.Pie(
        labels=agg["energy_type"], values=agg["consumption_twh"],
        hole=0.55,
        marker=dict(colors=[ENERGY_COLORS[e] for e in agg["energy_type"]],
                    line=dict(color="#0f172a", width=2)),
        textinfo="label+percent", hovertemplate="%{label}: %{value:.1f} TWh<extra></extra>",
    ))
    _base_layout(fig, f"{country} — {year}", height=360)
    return fig


# ── 6. Multi-line trend ────────────────────────────────────────────────────
def trend_lines(df: pd.DataFrame, countries: list) -> go.Figure:
    sub = df[df["country"].isin(countries)]
    agg = sub.groupby(["country","year"], as_index=False)["consumption_twh"].sum()
    palette = px.colors.qualitative.Bold
    fig = go.Figure()
    for i, c in enumerate(countries):
        d = agg[agg["country"] == c]
        fig.add_trace(go.Scatter(
            x=d["year"], y=d["consumption_twh"], name=c, mode="lines+markers",
            line=dict(width=2.5, color=palette[i % len(palette)]),
            marker=dict(size=5),
            hovertemplate=f"<b>{c}</b><br>Year: %{{x}}<br>%{{y:.0f}} TWh<extra></extra>",
        ))
    _base_layout(fig, "Country Consumption Trends (2000–2024)", height=400)
    fig.update_xaxes(showgrid=True, gridcolor="#1e3a5f")
    fig.update_yaxes(showgrid=True, gridcolor="#1e3a5f")
    return fig


# ── 7. YoY Growth heatmap ──────────────────────────────────────────────────
def growth_heatmap(df: pd.DataFrame, top_n: int = 20) -> go.Figure:
    agg = df.groupby(["country","year"], as_index=False)["consumption_twh"].sum()
    pivot = agg.pivot(index="country", columns="year", values="consumption_twh")
    growth = pivot.pct_change(axis=1) * 100
    # Pick top_n countries by mean consumption
    mean_cons = agg.groupby("country")["consumption_twh"].mean().nlargest(top_n).index
    growth = growth.loc[mean_cons].iloc[:, 1:]   # drop first NaN col
    fig = go.Figure(go.Heatmap(
        z=growth.values, x=growth.columns.tolist(), y=growth.index.tolist(),
        colorscale=[
            [0.0,"#7f1d1d"],[0.3,"#991b1b"],[0.45,"#1e3a5f"],
            [0.55,"#1e3a5f"],[0.7,"#065f46"],[1.0,"#10b981"],
        ],
        zmid=0, zmin=-15, zmax=15,
        colorbar=dict(title="YoY %", tickfont=dict(color="#94a3b8")),
        hovertemplate="<b>%{y}</b><br>Year: %{x}<br>Growth: %{z:.1f}%<extra></extra>",
    ))
    _base_layout(fig, f"Year-on-Year Growth Rate — Top {top_n} Countries", height=520)
    return fig


# ── 8. Renewable vs Fossil stacked bar ────────────────────────────────────
def renewable_vs_fossil(df: pd.DataFrame, year_range: tuple) -> go.Figure:
    sub = df[(df["year"] >= year_range[0]) & (df["year"] <= year_range[1])]
    sub = sub.copy()
    sub["category"] = sub["energy_type"].apply(
        lambda x: "Renewable" if x in RENEWABLE else ("Nuclear" if x == "Nuclear" else "Fossil"))
    agg = sub.groupby(["region","category"], as_index=False)["consumption_twh"].sum()
    cat_colors = {"Fossil":"#f59e0b","Nuclear":"#8b5cf6","Renewable":"#10b981"}
    fig = px.bar(agg, x="region", y="consumption_twh", color="category",
                 color_discrete_map=cat_colors, barmode="stack",
                 labels={"consumption_twh":"TWh","category":"Category"},
                 template=DARK)
    fig.update_traces(marker_line_width=0)
    _base_layout(fig, f"Renewable vs Fossil by Region ({year_range[0]}–{year_range[1]})", height=400)
    return fig


# ── 9. GDP vs Per-capita scatter ───────────────────────────────────────────
def gdp_scatter(df: pd.DataFrame, year: int) -> go.Figure:
    sub = df[df["year"] == year]
    # Compute renewable share per country
    total = sub.groupby("country")["consumption_twh"].sum().reset_index(name="total")
    ren   = sub[sub["energy_type"].isin(RENEWABLE)].groupby("country")["consumption_twh"].sum().reset_index(name="ren")
    meta  = sub[["country","region","gdp_billion_usd","per_capita_kwh"]].drop_duplicates("country")
    merged = total.merge(ren, on="country", how="left").merge(meta, on="country")
    merged["ren_share"] = (merged["ren"] / merged["total"] * 100).round(1)
    fig = px.scatter(merged, x="gdp_billion_usd", y="per_capita_kwh",
                     size="total", color="ren_share", hover_name="country",
                     color_continuous_scale=["#f59e0b","#3b82f6","#10b981"],
                     labels={"gdp_billion_usd":"GDP (B USD)",
                             "per_capita_kwh":"Per Capita (kWh)",
                             "ren_share":"Renewable %"},
                     template=DARK, size_max=55)
    fig.update_coloraxes(colorbar=dict(title="Ren %", tickfont=dict(color="#94a3b8")))
    _base_layout(fig, f"GDP vs Per-Capita Energy Consumption ({year})", height=420)
    fig.update_xaxes(type="log", showgrid=True, gridcolor="#1e3a5f")
    fig.update_yaxes(showgrid=True, gridcolor="#1e3a5f")
    return fig


# ── 10. Renewable share gauge ──────────────────────────────────────────────
def renewable_gauge(value: float, year: int) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        delta={"reference": 20, "suffix": "%"},
        number={"suffix": "%", "font": {"size": 40, "color": "#e2e8f0"}},
        gauge={
            "axis": {"range": [0, 60], "tickcolor": "#94a3b8"},
            "bar":  {"color": "#10b981", "thickness": 0.25},
            "bgcolor": "#1e293b",
            "borderwidth": 0,
            "steps": [
                {"range": [0,  20], "color": "#1e293b"},
                {"range": [20, 40], "color": "#1e3a5f"},
                {"range": [40, 60], "color": "#065f46"},
            ],
            "threshold": {"line": {"color": "#f59e0b","width":4}, "value": value},
        },
        title={"text": f"Global Renewable Share ({year})", "font": {"color": "#94a3b8", "size": 14}},
    ))
    _base_layout(fig, height=320)
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
    return fig


# ── 11. Ranking horizontal bar ─────────────────────────────────────────────
def ranking_bar(df: pd.DataFrame, metric: str = "total", top_n: int = 15,
                year: int = 2023) -> go.Figure:
    sub = df[df["year"] == year]
    total = sub.groupby("country")["consumption_twh"].sum().reset_index(name="total")
    ren   = sub[sub["energy_type"].isin(RENEWABLE)].groupby("country")["consumption_twh"].sum().reset_index(name="ren")
    merged = total.merge(ren, on="country", how="left")
    merged["ren_pct"] = (merged["ren"] / merged["total"] * 100).round(1)
    pc = sub[["country","per_capita_kwh"]].drop_duplicates("country")
    merged = merged.merge(pc, on="country")
    col_map = {"total":"total","renewable_pct":"ren_pct","per_capita":"per_capita_kwh"}
    col = col_map.get(metric, "total")
    ascending = metric == "renewable_pct"
    ranked = merged.nlargest(top_n, col) if not ascending else merged.nsmallest(top_n, col)
    ranked = ranked.sort_values(col, ascending=True)
    label_map = {"total":"Total Consumption (TWh)",
                 "renewable_pct":"Renewable Share (%)",
                 "per_capita":"Per Capita (kWh)"}
    fig = px.bar(ranked, x=col, y="country", orientation="h",
                 color=col, color_continuous_scale=["#1e3a5f","#0ea5e9","#38bdf8"],
                 labels={col: label_map.get(metric, col)},
                 template=DARK)
    fig.update_traces(marker_line_width=0)
    fig.update_coloraxes(showscale=False)
    _base_layout(fig, f"Top {top_n} Countries — {label_map.get(metric,'')} ({year})", height=520)
    return fig


# ── 12. Renewable share over time (line) ───────────────────────────────────
def renewable_trend_line(df: pd.DataFrame, regions: list) -> go.Figure:
    sub = df if not regions else df[df["region"].isin(regions)]
    total = sub.groupby(["region","year"])["consumption_twh"].sum().reset_index(name="total")
    ren   = sub[sub["energy_type"].isin(RENEWABLE)].groupby(["region","year"])["consumption_twh"].sum().reset_index(name="ren")
    m = total.merge(ren, on=["region","year"])
    m["ren_pct"] = (m["ren"] / m["total"] * 100).round(2)
    palette = px.colors.qualitative.Bold
    fig = go.Figure()
    for i, reg in enumerate(m["region"].unique()):
        d = m[m["region"] == reg]
        fig.add_trace(go.Scatter(x=d["year"], y=d["ren_pct"], name=reg,
                                 mode="lines+markers",
                                 line=dict(width=2.5, color=palette[i % len(palette)]),
                                 marker=dict(size=5)))
    fig.update_xaxes(showgrid=True, gridcolor="#1e3a5f")
    fig.update_yaxes(showgrid=True, gridcolor="#1e3a5f", ticksuffix="%")
    _base_layout(fig, "Renewable Energy Share by Region Over Time", height=400)
    return fig
