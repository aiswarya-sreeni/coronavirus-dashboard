# Streamlit version of the Coronavirus Forecasting Dashboard
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(page_title="Coronavirus Forecasting Dashboard", layout="wide")

DATA_DIR = Path(__file__).parent / "data"
COLORS = {"actual": "#4C78A8", "prediction": "#F58518"}
METRICS = ["Deaths", "Cases", "Deaths per Million", "Cases per Million"]


@st.cache_data
def load_data():
    summary = pd.read_csv(
        DATA_DIR / "summary.csv", index_col="group", parse_dates=["date"]
    )
    all_data = pd.read_csv(
        DATA_DIR / "all_data.csv",
        index_col=["group", "area", "date"],
        parse_dates=["date"],
    ).sort_index()
    return summary, all_data


SUMMARY, ALL_DATA = load_data()
LAST_DATE = SUMMARY["date"].iloc[0]


def make_graph(df, area, view):
    """Deaths and cases plots for one area: Cumulative, Daily or Weekly"""
    columns = ["Deaths", "Cases"]
    if view != "Cumulative":
        columns = ["Daily Deaths", "Daily Cases"]

    parts = {
        "actual": df.loc[:LAST_DATE],
        "prediction": df.loc[LAST_DATE + pd.Timedelta("1D"):],
    }
    if view == "Weekly":
        offset = "W-" + LAST_DATE.strftime("%a").upper()
        parts = {k: v.resample(offset)[columns].sum() for k, v in parts.items()}

    fig = make_subplots(rows=2, cols=1, subplot_titles=["Deaths", "Cases"])
    for row, column in enumerate(columns, start=1):
        for name, part in parts.items():
            common = dict(
                x=part.index,
                y=part[column],
                name=name,
                showlegend=row == 1,
                marker={"color": COLORS[name]},
            )
            if view == "Daily":
                trace = go.Bar(**common)
            else:
                trace = go.Scatter(mode="lines+markers", **common)
            fig.add_trace(trace, row=row, col=1)

    fig.update_layout(
        title={"text": area, "x": 0.5},
        height=450,
        margin={"t": 70, "l": 10, "r": 10, "b": 10},
        legend={"orientation": "h"},
    )
    return fig


def make_map(df, group, metric):
    """Choropleth map of the world or the US states"""
    df = df.query("population > .5")
    fig = go.Figure(
        go.Choropleth(
            locations=df["code"],
            z=df[metric],
            zmin=0,
            locationmode=None if group == "world" else "USA-states",
            colorscale="orrd",
            marker_line_width=0.5,
            text=df["area"],
            hovertemplate="<b>%{text}</b><br>%{z:,.0f}<extra></extra>",
        )
    )
    fig.update_geos(
        projection_type="robinson" if group == "world" else "albers usa",
        showframe=False,
    )
    fig.update_layout(height=420, margin={"t": 0, "l": 0, "r": 0, "b": 0})
    return fig


# ---------------- Page layout ----------------
st.title("Coronavirus Forecasting Dashboard")
st.caption(f"Data updated through {LAST_DATE:%B %d, %Y}")

# Summary cards
world = SUMMARY.loc["world"]
world_all = ALL_DATA.loc["world"]
last_pred_date = world_all.index.get_level_values("date").max()
predicted = world_all.xs(last_pred_date, level="date")[["Deaths", "Cases"]].sum()

cards = st.columns(4)
cards[0].metric("Worldwide Deaths", f"{world['Deaths'].sum():,.0f}")
cards[1].metric("Worldwide Cases", f"{world['Cases'].sum():,.0f}")
cards[2].metric(f"Deaths by {last_pred_date:%b %d, %Y}", f"{predicted['Deaths']:,.0f}")
cards[3].metric(f"Cases by {last_pred_date:%b %d, %Y}", f"{predicted['Cases']:,.0f}")

left, right = st.columns([1, 1.2])

with left:
    choice = st.radio("Region", ["World", "US States"], horizontal=True)
    group = "world" if choice == "World" else "usa"
    label = "Country" if group == "world" else "State"

    summary = SUMMARY.loc[group].sort_values("Deaths", ascending=False)
    table = summary[["area"] + METRICS].reset_index(drop=True)
    st.caption("Tick the box beside a row to see its graphs.")
    event = st.dataframe(
        table.rename(columns={"area": label}).style.format(
            "{:,.0f}", subset=METRICS
        ),
        hide_index=True,
        height=900,
        on_select="rerun",
        selection_mode="single-row",
        key=f"table-{group}",
    )
    rows = event.selection.rows
    area = table["area"].iloc[rows[0] if rows else 0]

with right:
    view = st.radio("Graph", ["Cumulative", "Daily", "Weekly"], horizontal=True)
    st.plotly_chart(make_graph(ALL_DATA.loc[(group, area)], area, view))
    metric = st.radio("Map colour", METRICS, horizontal=True)
    st.plotly_chart(make_map(summary, group, metric))
