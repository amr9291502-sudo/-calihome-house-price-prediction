import streamlit as st
import pandas as pd
from sklearn.datasets import fetch_california_housing

st.set_page_config(page_title="Market Map | CaliHome", page_icon="🗺️", layout="wide")

st.title("California Housing Market Map")
st.caption("Explore the geographic distribution of California housing data.")

@st.cache_data(show_spinner="Loading California housing data...")
def load_data():
    dataset = fetch_california_housing(as_frame=True)
    df = dataset.frame.copy()
    df = df.rename(columns={"Latitude": "latitude", "Longitude": "longitude",
                            "MedHouseVal": "Median House Value"})
    df["Median House Value"] = df["Median House Value"] * 100000
    return df

try:
    data = load_data()
except Exception as exc:
    st.error("The map data could not be loaded. Please refresh the page and try again.")
    st.caption("The California Housing dataset is retrieved from scikit-learn's public dataset source.")
    st.stop()

st.markdown("Use the filters to explore areas by estimated median house value.")
low, high = float(data["Median House Value"].min()), float(data["Median House Value"].max())
price_range = st.slider(
    "Median house value range (USD)",
    min_value=int(low), max_value=int(high),
    value=(int(low), int(high)), step=10000,
    format="$%d"
)
filtered = data[data["Median House Value"].between(*price_range)]

c1, c2, c3 = st.columns(3)
c1.metric("Locations shown", f"{len(filtered):,}")
c2.metric("Average median value", f"${filtered['Median House Value'].mean():,.0f}" if len(filtered) else "—")
c3.metric("Median value", f"${filtered['Median House Value'].median():,.0f}" if len(filtered) else "—")

if filtered.empty:
    st.info("No locations match this price range. Adjust the slider.")
else:
    # Keep the map responsive while retaining a representative spread of locations.
    points = filtered.sample(n=min(5000, len(filtered)), random_state=42)
    st.map(points, latitude="latitude", longitude="longitude", size=8)
    st.caption(f"Showing {len(points):,} sampled locations from {len(filtered):,} matching records. Each point represents a census block group, not an individual property.")

with st.expander("About this map"):
    st.write(
        "This map uses the public California Housing dataset included with scikit-learn. "
        "The displayed value is the dataset's median house value, converted from units of "
        "$100,000 to US dollars. Locations represent census block groups."
    )
