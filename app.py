
import streamlit as st
import pandas as pd

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Zomato Restaurant Insights",
    page_icon="🍽️",
    layout="wide"
)


# ---------------- CUSTOM DASHBOARD DESIGN ----------------
st.markdown("""
<style>
/* Restaurant Details - Table Styling */
[data-testid="stDataFrame"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D5DEE8;
    border-radius: 8px;
}

[data-testid="stDataFrame"] iframe {
    background-color: #FFFFFF !important;
}

[data-testid="stDataFrame"] * {
    color: #16324F !important;
}

/* Section headings */
h2 {
    color: #16324F !important;
    font-weight: 700 !important;
}
</style>
""", unsafe_allow_html=True)


# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    df = pd.read_csv("zomato_cleaned_final.csv")

    df["rate"] = pd.to_numeric(df["rate"], errors="coerce")
    df["votes"] = pd.to_numeric(df["votes"], errors="coerce")
    df["approx_cost(for two people)"] = pd.to_numeric(
        df["approx_cost(for two people)"], errors="coerce"
    )

    return df

df = load_data()

# ---------------- TITLE ----------------
st.title("🍽️ Zomato Restaurant Insights and Analytics")
st.subheader("Bangalore Market Analysis")
st.divider()

# ---------------- KPI METRICS ----------------
c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Restaurants", f"{len(df):,}")
c2.metric("Total Votes", f"{df['votes'].sum():,.0f}")
c3.metric("Average Rating", f"{df['rate'].mean():.2f}/5")
c4.metric(
    "Average Cost for Two",
    f"₹{df['approx_cost(for two people)'].mean():.0f}"
)

st.divider()

# ---------------- FILTERS ----------------
st.subheader("🔎 Filter Restaurants")

f1, f2, f3, f4 = st.columns(4)

with f1:
    locations = ["All"] + sorted(
        df["location"].dropna().astype(str).unique().tolist()
    )
    selected_location = st.selectbox(
        "Location",
        locations,
        key="filter_location"
    )

with f2:
    order_options = ["All"] + sorted(
        df["online_order"].dropna().astype(str).unique().tolist()
    )
    selected_online = st.selectbox(
        "Online Ordering",
        order_options,
        key="filter_online"
    )

with f3:
    table_options = ["All"] + sorted(
        df["book_table"].dropna().astype(str).unique().tolist()
    )
    selected_table = st.selectbox(
        "Table Booking",
        table_options,
        key="filter_table"
    )

with f4:
    types = ["All"] + sorted(
        df["rest_type"].dropna().astype(str).unique().tolist()
    )
    selected_type = st.selectbox(
        "Restaurant Type",
        types,
        key="filter_type"
    )

# ---------------- APPLY FILTERS ----------------
filtered_df = df.copy()

if selected_location != "All":
    filtered_df = filtered_df[
        filtered_df["location"].astype(str) == selected_location
    ]

if selected_online != "All":
    filtered_df = filtered_df[
        filtered_df["online_order"].astype(str) == selected_online
    ]

if selected_table != "All":
    filtered_df = filtered_df[
        filtered_df["book_table"].astype(str) == selected_table
    ]

if selected_type != "All":
    filtered_df = filtered_df[
        filtered_df["rest_type"].astype(str) == selected_type
    ]

st.success(f"Showing {len(filtered_df)} restaurants")

st.divider()

# ---------------- CHARTS ----------------
st.subheader("📊 Restaurant Analysis")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Top Restaurant Locations")
    location_data = filtered_df["location"].value_counts().head(10)
    st.bar_chart(location_data,color="#176B75" ,width="stretch")

with col2:
    st.markdown("### Restaurant Types")
    type_data = filtered_df["rest_type"].value_counts().head(10)
    st.bar_chart(type_data,color="#2A9D8F", width="stretch")

col3, col4 = st.columns(2)

with col3:
    st.markdown("### Average Cost by Location")
    cost_data = (
        filtered_df.groupby("location")[
            "approx_cost(for two people)"
        ].mean().sort_values(ascending=False).head(10)
    )
    st.bar_chart(cost_data,color="#457B9D" ,width="stretch")

with col4:
    st.markdown("### Rating Distribution")
    rating_data = filtered_df["rate"].dropna().round(1)
    st.bar_chart(rating_data.value_counts().sort_index(),color="#E9A23B", width="stretch")

st.divider()

# ---------------- RESTAURANT TABLE ----------------
st.subheader("🍴 Restaurant Details")

search = st.text_input("Search Restaurant Name")

display_df = filtered_df.copy()

if search:
    display_df = display_df[
        display_df["name"].astype(str).str.contains(
            search, case=False, na=False
        )
    ]

columns_to_show = [
    "name",
    "location",
    "rate",
    "votes",
    "rest_type",
    "cuisines",
    "online_order",
    "book_table",
    "approx_cost(for two people)"
]

st.dataframe(
    display_df[columns_to_show],
    width="stretch",
    hide_index=True
)

st.caption("Zomato Restaurant Analytics | Bangalore Market Analysis")

# ---------------- RATING VS COST ANALYSIS ----------------
st.divider()
st.subheader("📈 Rating vs Average Cost Analysis")

rating_cost = (
    filtered_df.dropna(subset=[
        "rate",
        "approx_cost(for two people)"
    ])
    .groupby("rate")["approx_cost(for two people)"]
    .mean()
    .sort_index()
)

st.line_chart(
    rating_cost,
    color="#176B75",
    width="stretch"
)


# ---------------- TOP RATED & AFFORDABLE RESTAURANTS ----------------
st.divider()

st.subheader("⭐ Top Rated & Affordable Restaurants")

affordable_df = filtered_df[
    (filtered_df["rate"] >= 4.0) &
    (filtered_df["approx_cost(for two people)"] <= 500)
].copy()

affordable_df = affordable_df.sort_values(
    by=["rate", "votes"],
    ascending=[False, False]
)

st.write(f"Restaurants matching criteria: {len(affordable_df)}")

st.dataframe(
    affordable_df[
        [
            "name",
            "location",
            "rate",
            "votes",
            "cuisines",
            "approx_cost(for two people)"
        ]
    ].head(10),
    width="stretch",
    hide_index=True
)

