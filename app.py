
import os
import gdown
import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="NYC Airbnb Analysis",
    page_icon="🏙️",
    layout="wide"
)

# -----------------------------------
# CUSTOM DESIGN
# -----------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0E1117;
    color: white;
}
h1, h2, h3 {
    color: #FFFFFF;
}
[data-testid="stMetric"] {
    background-color: #142D4E;
    padding: 18px;
    border-radius: 12px;
}
[data-testid="stMetricLabel"] {
    color: #D6E4F0;
}
[data-testid="stMetricValue"] {
    color: white;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------------
# DOWNLOAD DATA FROM GOOGLE DRIVE
# -----------------------------------

FILE_ID = "1lxm8Ix8rJNmtSuaIZlinPA7Ywx9IBBJT"
FILE_PATH = "nyc_airbnb_cleaned.csv"

@st.cache_data
def load_data():

    if not os.path.exists(FILE_PATH):
        url = f"https://drive.google.com/uc?id={FILE_ID}"

        downloaded_file = gdown.download(
            url,
            FILE_PATH,
            quiet=False,
            fuzzy=True
        )

        if downloaded_file is None:
            raise RuntimeError("Could not download the dataset.")

    df = pd.read_csv(FILE_PATH)

    return df


# -----------------------------------
# LOAD AND PREPARE DATA
# -----------------------------------

try:
    df = load_data()

except Exception as e:
    st.error("Unable to load the dataset.")
    st.write("Please check Google Drive sharing permissions.")
    st.exception(e)
    st.stop()


# Rename columns for easier use
df.columns = df.columns.str.strip()

df = df.rename(columns={
    "neighbourhood_group_cleansed": "neighbourhood_group",
    "neighbourhood_cleansed": "neighbourhood",
    "room_type": "room_type",
    "number_of_reviews": "number_of_reviews",
    "minimum_nights": "minimum_nights",
    "availability_365": "availability_365",
    "review_scores_rating": "review_scores_rating"
})

# Convert numeric columns
numeric_columns = [
    "price",
    "number_of_reviews",
    "minimum_nights",
    "availability_365",
    "review_scores_rating"
]

for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace("$", "", regex=False)
            .str.replace(",", "", regex=False),
            errors="coerce"
        )


# -----------------------------------
# HEADER
# -----------------------------------

st.title("🏙️ NYC Airbnb Data Analysis")

st.markdown("""
Explore Airbnb listings in New York City through interactive
visualizations and data analysis.
""")

st.divider()


# -----------------------------------
# SIDEBAR FILTERS
# -----------------------------------

st.sidebar.title("🔎 Data Filters")

filtered_df = df.copy()

if "neighbourhood_group" in df.columns:

    neighbourhoods = sorted(
        df["neighbourhood_group"].dropna().unique().tolist()
    )

    selected_neighbourhoods = st.sidebar.multiselect(
        "Select Neighbourhood Group",
        neighbourhoods,
        default=neighbourhoods
    )

    filtered_df = filtered_df[
        filtered_df["neighbourhood_group"].isin(
            selected_neighbourhoods
        )
    ]


if "room_type" in df.columns:

    room_types = sorted(
        df["room_type"].dropna().unique().tolist()
    )

    selected_rooms = st.sidebar.multiselect(
        "Select Room Type",
        room_types,
        default=room_types
    )

    filtered_df = filtered_df[
        filtered_df["room_type"].isin(selected_rooms)
    ]


if "price" in df.columns:

    valid_prices = df["price"].dropna()

    if not valid_prices.empty:

        min_price = float(valid_prices.min())
        max_price = float(valid_prices.max())

        if min_price < max_price:

            price_range = st.sidebar.slider(
                "Select Price Range ($)",
                min_value=min_price,
                max_value=max_price,
                value=(min_price, max_price)
            )

            filtered_df = filtered_df[
                filtered_df["price"].between(
                    price_range[0],
                    price_range[1]
                )
            ]


st.sidebar.markdown("---")
st.sidebar.info("Use the filters to explore the dataset.")


# -----------------------------------
# KPI METRICS
# -----------------------------------

total_listings = len(filtered_df)

average_price = (
    filtered_df["price"].mean()
    if "price" in filtered_df.columns
    else 0
)

total_reviews = (
    filtered_df["number_of_reviews"].sum()
    if "number_of_reviews" in filtered_df.columns
    else 0
)

average_rating = (
    filtered_df["review_scores_rating"].mean()
    if "review_scores_rating" in filtered_df.columns
    else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Listings", f"{total_listings:,.0f}")
col2.metric("Average Price", f"${average_price:,.2f}")
col3.metric("Total Reviews", f"{total_reviews:,.0f}")
col4.metric(
    "Average Rating",
    f"{average_rating:.2f}" if pd.notna(average_rating) else "N/A"
)

st.divider()


# -----------------------------------
# PAGE NAVIGATION
# -----------------------------------

tab1, tab2, tab3 = st.tabs([
    "📊 Overview",
    "💰 Price Analysis",
    "🏠 Availability & Details"
])


# -----------------------------------
# TAB 1: OVERVIEW
# -----------------------------------

with tab1:

    st.header("Listings Overview")

    col1, col2 = st.columns(2)

    with col1:

        if "room_type" in filtered_df.columns:

            room_data = (
                filtered_df["room_type"]
                .value_counts()
                .reset_index()
            )

            room_data.columns = ["Room Type", "Listings"]

            fig = px.bar(
                room_data,
                x="Room Type",
                y="Listings",
                color="Room Type",
                title="Listings by Room Type",
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

    with col2:

        if "neighbourhood_group" in filtered_df.columns:

            area_data = (
                filtered_df["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            area_data.columns = [
                "Neighbourhood Group",
                "Listings"
            ]

            fig = px.pie(
                area_data,
                names="Neighbourhood Group",
                values="Listings",
                title="Listings by Neighbourhood Group",
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

    if (
        "neighbourhood_group" in filtered_df.columns
        and "room_type" in filtered_df.columns
    ):

        st.subheader("Room Types Across Neighbourhoods")

        fig = px.histogram(
            filtered_df,
            x="neighbourhood_group",
            color="room_type",
            barmode="group",
            title="Room Type Distribution by Area",
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)


# -----------------------------------
# TAB 2: PRICE ANALYSIS
# -----------------------------------

with tab2:

    st.header("Price Analysis")

    if "price" in filtered_df.columns:

        col1, col2 = st.columns(2)

        with col1:

            if "neighbourhood_group" in filtered_df.columns:

                price_area = (
                    filtered_df.groupby("neighbourhood_group")["price"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    price_area,
                    x="neighbourhood_group",
                    y="price",
                    color="neighbourhood_group",
                    title="Average Price by Neighbourhood",
                    labels={
                        "price": "Average Price ($)",
                        "neighbourhood_group": "Neighbourhood"
                    },
                    template="plotly_dark"
                )

                st.plotly_chart(fig, use_container_width=True)

        with col2:

            fig = px.histogram(
                filtered_df,
                x="price",
                nbins=40,
                title="Price Distribution",
                labels={"price": "Price ($)"},
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

        if "room_type" in filtered_df.columns:

            room_price = (
                filtered_df.groupby("room_type")["price"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                room_price,
                x="room_type",
                y="price",
                color="room_type",
                title="Average Price by Room Type",
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning("Price information is not available.")


# -----------------------------------
# TAB 3: AVAILABILITY & DETAILS
# -----------------------------------

with tab3:

    st.header("Availability & Listing Details")

    col1, col2 = st.columns(2)

    with col1:

        if "availability_365" in filtered_df.columns:

            fig = px.histogram(
                filtered_df,
                x="availability_365",
                nbins=30,
                title="Availability Throughout the Year",
                labels={
                    "availability_365": "Available Days"
                },
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

    with col2:

        if "minimum_nights" in filtered_df.columns:

            fig = px.histogram(
                filtered_df,
                x="minimum_nights",
                nbins=30,
                title="Minimum Nights Distribution",
                labels={
                    "minimum_nights": "Minimum Nights"
                },
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

    st.subheader("Dataset Preview")

    st.dataframe(
        filtered_df.head(100),
        use_container_width=True
    )

    st.caption(
        f"Showing {min(100, len(filtered_df))} of "
        f"{len(filtered_df):,} filtered listings."
    )


# -----------------------------------
# FOOTER
# -----------------------------------

st.divider()

st.markdown("""
<div style="text-align:center; color:gray;">
NYC Airbnb Data Analysis | Python • Streamlit • Plotly
</div>
""", unsafe_allow_html=True)

