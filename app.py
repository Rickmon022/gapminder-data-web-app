import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Gapminder World Development Explorer",
    layout="wide"
)

@st.cache_data
def load_data():
    data = pd.read_csv("exp10_gapminder.csv")
    data["year"] = data["year"].astype(int)
    return data

df = load_data()

st.title("Gapminder World Development Explorer")
st.caption("Explore life expectancy, GDP per capita and population across countries from 1952 to 2007.")

# Sidebar filters
st.sidebar.header("Filters")
continents = sorted(df["continent"].dropna().unique().tolist())
selected_continents = st.sidebar.multiselect(
    "Select continent(s)", continents, default=continents
)

available = df[df["continent"].isin(selected_continents)]
years = sorted(df["year"].unique().tolist())
selected_year = st.sidebar.select_slider(
    "Select year", options=years, value=years[-1]
)

country_query = st.sidebar.text_input("Search country", "")
if country_query.strip():
    available = available[
        available["country"].str.contains(country_query.strip(), case=False, na=False)
    ]

current = available[available["year"] == selected_year].copy()

# KPI cards
st.subheader(f"Overview for {selected_year}")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Countries", f"{current['country'].nunique():,}")
k2.metric(
    "Average life expectancy",
    f"{current['lifeExp'].mean():.1f} years" if not current.empty else "N/A"
)
k3.metric(
    "Total population",
    f"{current['pop'].sum():,.0f}" if not current.empty else "N/A"
)
k4.metric(
    "Median GDP per capita",
    f"${current['gdpPercap'].median():,.0f}" if not current.empty else "N/A"
)

if current.empty:
    st.warning("No records match the selected filters. Change the continent or country search.")
    st.stop()

# Bubble chart
st.subheader("GDP per capita vs Life Expectancy")
st.caption("Bubble size represents population; colour represents continent. GDP per capita uses a logarithmic scale.")
fig_bubble = px.scatter(
    current,
    x="gdpPercap",
    y="lifeExp",
    size="pop",
    color="continent",
    hover_name="country",
    size_max=55,
    log_x=True,
    labels={
        "gdpPercap": "GDP per capita (US$; log scale)",
        "lifeExp": "Life expectancy (years)",
        "pop": "Population"
    },
    title=f"Country development indicators in {selected_year}"
)
st.plotly_chart(fig_bubble, use_container_width=True)

# Trend lines
st.subheader("Country Trends Over Time")
trend_metric = st.selectbox(
    "Choose metric",
    ["lifeExp", "gdpPercap", "pop"],
    format_func=lambda x: {
        "lifeExp": "Life expectancy (years)",
        "gdpPercap": "GDP per capita (US$)",
        "pop": "Population"
    }[x]
)
trend_continent_data = df[df["continent"].isin(selected_continents)]
trend_country_options = sorted(trend_continent_data["country"].unique().tolist())
if country_query.strip():
    trend_country_options = [
        c for c in trend_country_options
        if country_query.strip().lower() in c.lower()
    ]
default_countries = trend_country_options[:min(5, len(trend_country_options))]
selected_countries = st.multiselect(
    "Choose countries for trend comparison",
    trend_country_options,
    default=default_countries
)
if selected_countries:
    trend_data = trend_continent_data[
        trend_continent_data["country"].isin(selected_countries)
    ]
    fig_trend = px.line(
        trend_data,
        x="year",
        y=trend_metric,
        color="country",
        markers=True,
        labels={
            "year": "Year",
            "lifeExp": "Life expectancy (years)",
            "gdpPercap": "GDP per capita (US$)",
            "pop": "Population"
        },
        title=f"{trend_metric} from 1952 to 2007"
    )
    st.plotly_chart(fig_trend, use_container_width=True)
else:
    st.info("Select at least one country to display trend lines.")

# Top-N ranking
st.subheader(f"Top Countries in {selected_year}")
rank_col1, rank_col2 = st.columns(2)
with rank_col1:
    ranking_metric = st.selectbox(
        "Rank countries by",
        ["pop", "lifeExp", "gdpPercap"],
        format_func=lambda x: {
            "pop": "Population",
            "lifeExp": "Life expectancy",
            "gdpPercap": "GDP per capita"
        }[x]
    )
with rank_col2:
    top_n = st.slider("Number of countries (N)", min_value=5, max_value=20, value=10)

top_data = current.nlargest(top_n, ranking_metric).sort_values(ranking_metric)
fig_top = px.bar(
    top_data,
    x=ranking_metric,
    y="country",
    orientation="h",
    color="continent",
    labels={
        "pop": "Population",
        "lifeExp": "Life expectancy (years)",
        "gdpPercap": "GDP per capita (US$)",
        "country": "Country"
    },
    title=f"Top {top_n} countries by selected metric"
)
st.plotly_chart(fig_top, use_container_width=True)

# Data table and download
st.subheader("Filtered Data")
st.dataframe(
    current[["country", "continent", "year", "lifeExp", "gdpPercap", "pop"]]
    .sort_values("country"),
    use_container_width=True,
    hide_index=True
)
csv_data = current.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered data as CSV",
    data=csv_data,
    file_name=f"gapminder_{selected_year}_filtered.csv",
    mime="text/csv"
)

# Additional analysis for assignment questions
with st.expander("Additional analysis for the report questions"):
    st.markdown("**Life expectancy gain by continent (1952–2007)**")
    first_last = df[df["year"].isin([1952, 2007])]
    pivot_life = first_last.pivot_table(
        index="continent", columns="year", values="lifeExp", aggfunc="mean"
    )
    if 1952 in pivot_life.columns and 2007 in pivot_life.columns:
        pivot_life["Gain"] = pivot_life[2007] - pivot_life[1952]
    st.dataframe(pivot_life, use_container_width=True)

    st.markdown("**Most populous countries in 1952 and 2007**")
    for yr in [1952, 2007]:
        st.write(f"Top 10 in {yr}")
        st.dataframe(
            df[df["year"] == yr].nlargest(10, "pop")[
                ["country", "continent", "pop"]
            ],
            use_container_width=True,
            hide_index=True
        )

    st.markdown("**Countries with high GDP per capita but below-average life expectancy**")
    selected_for_analysis = df[df["year"] == selected_year].copy()
    mean_life = selected_for_analysis["lifeExp"].mean()
    high_gdp_low_life = selected_for_analysis[
        (selected_for_analysis["gdpPercap"] >
         selected_for_analysis["gdpPercap"].mean()) &
        (selected_for_analysis["lifeExp"] < mean_life)
    ].sort_values("gdpPercap", ascending=False)
    st.write(
        f"High GDP means above the selected year's average GDP per capita "
        f"(${selected_for_analysis['gdpPercap'].mean():,.0f}); below-average "
        f"life expectancy means below {mean_life:.1f} years."
    )
    st.dataframe(
        high_gdp_low_life[["country", "continent", "lifeExp", "gdpPercap"]],
        use_container_width=True,
        hide_index=True
    )

st.sidebar.markdown("---")
st.sidebar.caption("Data source: Gapminder World Development Dataset")
