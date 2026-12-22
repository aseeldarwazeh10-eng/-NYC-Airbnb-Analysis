import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="NYC Airbnb Analytics", page_icon="🏙️", layout="wide")
NAVY, BLUE, TEAL = "#142D4E", "#3478A8", "#65A6A1"

@st.cache_data(show_spinner="Loading Airbnb dataset...")
def load_data():
    path = Path(__file__).parent / "nyc_airbnb_cleaned.csv"
    if not path.exists():
        raise FileNotFoundError("Place nyc_airbnb_cleaned.csv beside app.py")
    data = pd.read_csv(path, low_memory=False)
    rename = {
        "neighbourhood_group_cleansed": "neighbourhood_group",
        "neighbourhood_group_cleaned": "neighbourhood_group",
        "neighbourhood_cleansed": "neighbourhood",
        "neighbourhood_cleaned": "neighbourhood",
    }
    for old, new in rename.items():
        if old in data.columns and new not in data.columns:
            data.rename(columns={old: new}, inplace=True)
    for col in ["price", "number_of_reviews", "minimum_nights", "availability_365", "review_scores_rating"]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce")
    return data

st.title("🏙️ NYC Airbnb Analytics Dashboard")
st.caption("Explore listing patterns, prices, room types and availability across New York City.")
try:
    df = load_data()
except Exception as exc:
    st.error(f"Dataset loading error: {exc}")
    st.stop()

st.sidebar.header("Dashboard filters")
areas = sorted(df["neighbourhood_group"].dropna().astype(str).unique()) if "neighbourhood_group" in df else []
rooms = sorted(df["room_type"].dropna().astype(str).unique()) if "room_type" in df else []
selected_areas = st.sidebar.multiselect("Neighbourhood group", areas, default=areas)
selected_rooms = st.sidebar.multiselect("Room type", rooms, default=rooms)
filtered = df.copy()
if "neighbourhood_group" in filtered and selected_areas:
    filtered = filtered[filtered.neighbourhood_group.astype(str).isin(selected_areas)]
if "room_type" in filtered and selected_rooms:
    filtered = filtered[filtered.room_type.astype(str).isin(selected_rooms)]
if "price" in filtered and filtered.price.notna().any():
    lo, hi = float(filtered.price.min()), float(filtered.price.max())
    if lo < hi:
        price_range = st.sidebar.slider("Nightly price range ($)", lo, hi, (lo, hi))
        filtered = filtered[filtered.price.between(*price_range)]

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total listings", f"{len(filtered):,}")
k2.metric("Average price", f"${filtered.price.mean():,.2f}" if "price" in filtered else "N/A")
k3.metric("Total reviews", f"{filtered.number_of_reviews.fillna(0).sum():,.0f}" if "number_of_reviews" in filtered else "N/A")
k4.metric("Average rating", f"{filtered.review_scores_rating.mean():.2f}/5" if "review_scores_rating" in filtered and filtered.review_scores_rating.notna().any() else "N/A")

t1, t2, t3 = st.tabs(["Overview", "Price analysis", "Availability & data"])
with t1:
    a, b = st.columns(2)
    if "room_type" in filtered:
        d = filtered.room_type.value_counts().rename_axis("Room type").reset_index(name="Listings")
        a.plotly_chart(px.bar(d, x="Room type", y="Listings", title="Listings by room type", color_discrete_sequence=[NAVY]), use_container_width=True)
    if "neighbourhood_group" in filtered:
        d = filtered.neighbourhood_group.value_counts().rename_axis("Area").reset_index(name="Listings")
        b.plotly_chart(px.bar(d, x="Area", y="Listings", title="Listings by neighbourhood group", color="Area"), use_container_width=True)
    if {"neighbourhood_group", "room_type"}.issubset(filtered.columns):
        d = filtered.groupby(["neighbourhood_group", "room_type"]).size().reset_index(name="Listings")
        st.plotly_chart(px.bar(d, x="room_type", y="Listings", color="neighbourhood_group", barmode="stack", title="Room type mix by neighbourhood group"), use_container_width=True)
with t2:
    if {"neighbourhood_group", "price"}.issubset(filtered.columns):
        d = filtered.dropna(subset=["price"]).groupby("neighbourhood_group", as_index=False).price.mean()
        st.plotly_chart(px.bar(d, x="neighbourhood_group", y="price", title="Average nightly price by area", color_discrete_sequence=[NAVY]), use_container_width=True)
    if {"room_type", "price"}.issubset(filtered.columns):
        st.plotly_chart(px.box(filtered.dropna(subset=["price"]), x="room_type", y="price", title="Price distribution by room type", points="outliers"), use_container_width=True)
    if "price" in filtered:
        st.plotly_chart(px.histogram(filtered.dropna(subset=["price"]), x="price", nbins=40, title="Nightly price distribution", color_discrete_sequence=[TEAL]), use_container_width=True)
with t3:
    if "availability_365" in filtered:
        st.plotly_chart(px.histogram(filtered.dropna(subset=["availability_365"]), x="availability_365", nbins=30, title="Availability over the next 365 days", color_discrete_sequence=[NAVY]), use_container_width=True)
    if "minimum_nights" in filtered:
        cap = filtered.minimum_nights.dropna().quantile(.95) if filtered.minimum_nights.notna().any() else 0
        d = filtered.loc[filtered.minimum_nights.between(0, cap), "minimum_nights"].value_counts().sort_index()
        st.bar_chart(d, use_container_width=True)
    st.subheader("Filtered data preview")
    st.dataframe(filtered.head(500), use_container_width=True)

st.caption("Source: supplied cleaned NYC Airbnb dataset. Missing prices are retained and excluded from price averages.")
