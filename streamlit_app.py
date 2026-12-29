# Streamlit version of the Coronavirus Forecasting Dashboard
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Coronavirus Forecasting Dashboard", layout="wide")

DATA_DIR = Path(__file__).parent / "data"
NAVY, TEAL, BLUE, CYAN, ORANGE = "#0B2C4D", "#14B8A6", "#1D7DF2", "#22D3EE", "#F2711C"
DONUT = ["#0E9F8A", "#1D7DF2", "#F2711C", "#F5B301", "#CBD5E1"]
COMPARE = [TEAL, BLUE, ORANGE, "#F5B301", "#7C3AED"]
METRICS = ["Deaths", "Cases", "Deaths per Million", "Cases per Million"]

CSS = """
<style>
.stApp {background: linear-gradient(135deg, #2F8F5B 0%, #0F766E 40%, #0B2C4D 100%);}
header[data-testid="stHeader"] {background: transparent;}
.block-container {padding-top: 2.5rem; max-width: 1500px;}

section[data-testid="stSidebar"] {background: linear-gradient(180deg, #06454A, #0B2C4D);}
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] label p {color: #FFFFFF;}
span[data-baseweb="tag"] {background: #0E9F8A;}

.title {color: #FFFFFF; font-size: 2rem; font-weight: 800; line-height: 1.2;}
.subtitle {color: #CFFAFE; margin-bottom: .6rem;}

.kpi {border-radius: 16px; padding: 14px 18px 8px; color: #FFFFFF; margin-bottom: 14px;
      box-shadow: 0 8px 20px rgba(0,0,0,.25);}
.kpi-name {font-size: .9rem; font-weight: 600;}
.kpi-value {font-size: 1.8rem; font-weight: 800; text-align: right; white-space: nowrap;}
.kpi svg {width: 100%; height: 36px; display: block;}

div[class*="st-key-card"] {background: #FFFFFF; border-radius: 18px; padding: 16px 18px;
      box-shadow: 0 8px 20px rgba(0,0,0,.25);}
.card-title {color: #0B2C4D; font-weight: 800; font-size: 1.05rem;}

.rank {display: flex; align-items: center; gap: 12px; margin: 18px 0; color: #0B2C4D;}
.badge {width: 42px; height: 42px; border-radius: 50%; color: #FFFFFF; font-weight: 800;
        display: flex; align-items: center; justify-content: center;}
.rank-body {flex: 1;}
.rank-row {display: flex; justify-content: space-between; font-weight: 700;}
.bar {height: 7px; border-radius: 4px; background: #E2E8F0; margin-top: 6px;}
.bar div {height: 7px; border-radius: 4px;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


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
NEXT_DATE = LAST_DATE + pd.Timedelta("1D")


def sparkline(series):
    """Small white trend line drawn inside a summary card"""
    values = series.iloc[::7].tolist() + [series.iloc[-1]]
    low, span = min(values), (max(values) - min(values)) or 1
    points = " ".join(
        f"{i * 200 / (len(values) - 1):.1f},{34 - (v - low) / span * 30:.1f}"
        for i, v in enumerate(values)
    )
    return (
        '<svg viewBox="0 0 200 36" preserveAspectRatio="none">'
        f'<polyline points="{points}" fill="none" stroke="white" '
        'stroke-width="2.5" opacity="0.85"/></svg>'
    )


def kpi_card(column, name, value, series, start, end):
    column.markdown(
        f'<div class="kpi" style="background:linear-gradient(135deg,{start},{end})">'
        f'<div class="kpi-name">{name}</div>'
        f'<div class="kpi-value">{value:,.0f}</div>{sparkline(series)}</div>',
        unsafe_allow_html=True,
    )


def card_title(text):
    st.markdown(f'<div class="card-title">{text}</div>', unsafe_allow_html=True)


def style(fig, height):
    fig.update_layout(
        height=height,
        margin={"t": 10, "l": 45, "r": 10, "b": 30},
        paper_bgcolor="white",
        plot_bgcolor="white",
        font={"color": NAVY},
        legend={"orientation": "h", "y": 1.12, "x": 0},
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E2E8F0")
    return fig


def trend_graph(areas, group, kind, view, color):
    """Actual and forecast values of Deaths or Cases for the chosen areas"""
    column = kind if view == "Cumulative" else f"Daily {kind}"
    compare = len(areas) > 1
    fig = go.Figure()

    for i, area in enumerate(areas):
        df = ALL_DATA.loc[(group, area)]
        parts = {
            "Actual": df.loc[:LAST_DATE, column],
            "Forecast": df.loc[NEXT_DATE:, column],
        }
        if view == "Weekly":
            offset = "W-" + LAST_DATE.strftime("%a").upper()
            parts = {name: part.resample(offset).sum() for name, part in parts.items()}

        for name, part in parts.items():
            forecast = name == "Forecast"
            # One area: forecast is orange. Several: each area keeps its own
            # colour and the forecast is dashed (lines) or faded (bars)
            if compare:
                shade, legend = COMPARE[i], area
            else:
                shade, legend = (ORANGE if forecast else color), name
            common = dict(
                x=part.index, y=part, name=legend, legendgroup=legend,
                showlegend=not (compare and forecast),
            )
            if view == "Daily" or view == "Weekly":
                fig.add_bar(marker_color=shade,
                            marker_opacity=0.45 if compare and forecast else 1,
                            **common)
            else:
                fig.add_scatter(
                    mode="lines",
                    line={"color": shade, "width": 3,
                          "dash": "dot" if compare and forecast else "solid"},
                    fill=None if compare else "tozeroy",
                    **common,
                )
    fig = style(fig, 290)
    fig.update_layout(barmode="group" if compare else "relative")
    return fig


def donut(summary):
    """Share of deaths: the four largest areas and everyone else"""
    top = summary.head(4)
    labels = top["area"].tolist() + ["Others"]
    values = top["Deaths"].tolist() + [summary["Deaths"].iloc[4:].sum()]
    share = top["Deaths"].sum() / summary["Deaths"].sum()
    fig = go.Figure(
        go.Pie(
            labels=labels, values=values, hole=0.62, sort=False,
            marker={"colors": DONUT}, textinfo="percent",
        )
    )
    style(fig, 290)
    fig.update_layout(
        legend={"orientation": "h", "y": -0.05, "x": 0},
        annotations=[{
            "text": f"Top 4<br><b>{share:.0%}</b>", "showarrow": False,
            "font": {"size": 20},
        }],
    )
    return fig


def top_three(summary):
    total = summary["Deaths"].sum()
    largest = summary["Deaths"].iloc[0]
    html = ""
    for i, (row, color) in enumerate(zip(summary.head(3).to_dict("records"), DONUT), 1):
        html += (
            f'<div class="rank"><div class="badge" style="background:{color}">{i}</div>'
            '<div class="rank-body"><div class="rank-row">'
            f'<span>{row["area"]}</span><span>{row["Deaths"]:,.0f}</span></div>'
            f'<div class="bar"><div style="width:{row["Deaths"] / largest:.0%};'
            f'background:{color}"></div></div>'
            f'<small>{row["Deaths"] / total:.1%} of all deaths in this region</small>'
            "</div></div>"
        )
    st.markdown(html, unsafe_allow_html=True)


def make_map(summary, group, metric):
    df = summary.query("population > .5")
    fig = go.Figure(
        go.Choropleth(
            locations=df["code"],
            z=df[metric],
            zmin=0,
            locationmode=None if group == "world" else "USA-states",
            colorscale=[[0, "#E0F7F4"], [0.35, TEAL], [0.7, BLUE], [1, NAVY]],
            marker_line_color="white",
            marker_line_width=0.5,
            text=df["area"],
            hovertemplate="<b>%{text}</b><br>%{z:,.0f}<extra></extra>",
        )
    )
    fig.update_geos(
        projection_type="robinson" if group == "world" else "albers usa",
        showframe=False,
        bgcolor="white",
    )
    return style(fig, 330)


# ---------------- Sidebar controls ----------------
with st.sidebar:
    st.header("COVID-19 Dashboard")
    choice = st.radio("Region", ["World", "US States"])
    group = "world" if choice == "World" else "usa"
    label = "Country" if group == "world" else "State"
    summary = SUMMARY.loc[group].sort_values("Deaths", ascending=False)
    plural = "countries" if group == "world" else "states"
    areas = st.multiselect(
        f"Compare {plural} (up to 5)",
        summary["area"].tolist(),
        default=summary["area"].iloc[:1].tolist(),
        max_selections=5,
        key=f"areas-{group}",
    )
    # Show the top area if the box is emptied
    areas = areas or summary["area"].iloc[:1].tolist()
    view = st.radio("Graph view", ["Cumulative", "Daily", "Weekly"])
    metric = st.radio("Map colour", METRICS)

# ---------------- Header and summary cards ----------------
st.markdown(
    '<div class="title">Coronavirus Forecasting Dashboard</div>'
    f'<div class="subtitle">Data updated through {LAST_DATE:%B %d, %Y}</div>',
    unsafe_allow_html=True,
)

world = SUMMARY.loc["world"]
totals = ALL_DATA.loc["world"].groupby(level="date")[["Deaths", "Cases"]].sum()
end = totals.index.max()

cards = st.columns(4)
kpi_card(cards[0], "Worldwide Deaths", world["Deaths"].sum(),
         totals.loc[:LAST_DATE, "Deaths"], "#06D6F2", "#1D7DF2")
kpi_card(cards[1], "Worldwide Cases", world["Cases"].sum(),
         totals.loc[:LAST_DATE, "Cases"], "#14C98B", "#0E8F8A")
kpi_card(cards[2], f"Forecast Deaths by {end:%b %d, %Y}", totals.loc[end, "Deaths"],
         totals.loc[NEXT_DATE:, "Deaths"], "#2F8BFF", "#5B4FC4")
kpi_card(cards[3], f"Forecast Cases by {end:%b %d, %Y}", totals.loc[end, "Cases"],
         totals.loc[NEXT_DATE:, "Cases"], "#0E9F8A", "#0B5563")

# ---------------- Trends and share ----------------
left, right = st.columns([2.2, 1])
with left:
    with st.container(key="card_trend"):
        card_title(f"{', '.join(areas)}: {view.lower()} trend")
        if len(areas) > 1:
            st.caption("Dotted lines or faded bars show the forecast.")
        for column, kind, color in zip(st.columns(2), ["Cases", "Deaths"], [TEAL, BLUE]):
            column.markdown(f"**{kind}**")
            column.plotly_chart(trend_graph(areas, group, kind, view, color),
                                theme=None, key=f"trend-{kind}")
with right:
    with st.container(key="card_share"):
        card_title("Share of deaths")
        st.markdown("&nbsp;")
        st.plotly_chart(donut(summary), theme=None)

# ---------------- Ranking and map ----------------
left, right = st.columns([1, 1.8])
with left:
    with st.container(key="card_rank", height=410):
        card_title(f"Top 3 by deaths ({choice})")
        top_three(summary)
with right:
    with st.container(key="card_map", height=410):
        card_title(f"{metric} map")
        st.plotly_chart(make_map(summary, group, metric), theme=None)

# ---------------- Full table ----------------
with st.container(key="card_table"):
    card_title(f"All {'countries' if group == 'world' else 'states'}")
    st.dataframe(
        summary[["area"] + METRICS].rename(columns={"area": label}),
        hide_index=True,
        height=420,
        column_config={
            "Deaths": st.column_config.NumberColumn(format="localized"),
            "Cases": st.column_config.NumberColumn(format="localized"),
            "Cases per Million": st.column_config.NumberColumn(format="localized"),
            "Deaths per Million": st.column_config.ProgressColumn(
                format="localized",
                min_value=0,
                max_value=float(summary["Deaths per Million"].max()),
                color=TEAL,
            ),
        },
    )
