import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objs as go

st.set_page_config(page_title="World Web Traffic")
st.title("World Web Traffic Distribution")


@st.cache_data
def load_data():
    df = pd.read_csv(
        "C:\\Users\\VICTUS\\Desktop\\Global_1000_websites_traffic_wide.csv"
    )

    parts = []
    for i in range(1, 6):

        t = df[
            ["website", "category", "date", f"country_{i}", f"traffic_share_{i}_pct"]
        ].copy()
        t.columns = ["website", "category", "date", "country_name", "total_share"]
        parts.append(t)
    return pd.concat(parts, ignore_index=True).dropna()


long_df = load_data()

st.sidebar.header("Filters")
dates = sorted(long_df["date"].unique())
date = st.sidebar.selectbox("Month", ["All"] + dates)
cats = st.sidebar.multiselect("Category", sorted(long_df["category"].unique()))

f = long_df
if date != "All":
    f = f[f["date"] == date]
if cats:
    f = f[f["category"].isin(cats)]

if f.empty:
    st.warning("There's no option to filter results by the selected category.")
    st.stop()


by_country = (
    f.groupby("country_name", as_index=False)["total_share"]
    .sum()
    .sort_values("total_share", ascending=False)
)

cat_totals = f.groupby(["country_name", "category"], as_index=False)[
    "total_share"
].sum()
idx = cat_totals.groupby("country_name")["total_share"].idxmax()
top_cat = cat_totals.loc[idx, ["country_name", "category"]].rename(
    columns={"category": "top_category"}
)
by_country = by_country.merge(top_cat, on="country_name")

tab1, tab2 = st.tabs(
    [
        "World Map",
        "Country-Bar Chart",
    ]
)
with tab1:
    fig = px.choropleth(
        by_country,
        locations="country_name",
        locationmode="country names",
        color="total_share",
        color_continuous_scale="Dense",
        fitbounds="locations",
        hover_name="country_name",
        hover_data=["top_category"],
    )

    fig.update_geos(
        projection_type="orthographic",
        projection_rotation=dict(lon=0, lat=0, roll=0),
        projection=dict(minscale=0.5, maxscale=5),
        center=dict(lon=0, lat=0),
    )

    fig.update_layout(height=500, margin={"r": 0, "t": 0, "l": 0, "b": 0})

    st.plotly_chart(fig, use_container_width=True)


with tab2:
    df_plot = by_country.head(73).copy()
    df_plot["rank"] =range(1,len(df_plot)+1)
    fig = px.bar(
        df_plot,
        x="country_name",
        y="total_share",
        text="rank",
        log_y=True,
    )

    fig.update_traces(
        textposition="outside",
        textangle=-90,
        textfont_size=20,
        cliponaxis=False,
        hovertemplate=(
            "Country-Name: %{x}<br>"
            "Total-Share: %{y}<br>"
            "Rank: %{text}<extra></extra>"
        ),
    )

    fig.update_xaxes(
        title=None,
        tickmode="linear",
        tickangle=-90,
        tickfont_size=10,
        automargin=True,
    )

    fig.update_yaxes(
        title=None,
        tickformat="s",
    )

    fig.update_layout(
        showlegend=False,
        uniformtext_minsize=7,
        uniformtext_mode="show",
        bargap=0.5,
    )

    st.plotly_chart(fig, use_container_width=True)