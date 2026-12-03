import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------------------------------------------------------------------
# Page Setup
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Sensor Temperature Dashboard", page_icon="🌡️", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "sensor_data.csv"

# ---------------------------------------------------------------------------
# 1. Load Data
# ---------------------------------------------------------------------------
@st.cache_data
def load_sensor_data(path: Path) -> pd.DataFrame:
    # Read data
    df = pd.read_csv(path)
    
    # Convert types
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    df["Sensor_ID"] = df["Sensor_ID"].astype(str)
    df["Temperature"] = pd.to_numeric(df["Temperature"])
    
    # Sort by time
    df = df.sort_values("Timestamp").reset_index(drop=True)
    return df

try:
    df = load_sensor_data(DATA_PATH)
except Exception as e:
    st.error(f"Error loading data/sensor_data.csv. Please make sure the file is uploaded. Details: {e}")
    st.stop()

# ---------------------------------------------------------------------------
# 2. Sidebar Filters
# ---------------------------------------------------------------------------
st.sidebar.header("Dashboard Filters")

# Sensor Selection
all_sensors = sorted(df["Sensor_ID"].unique())
selected_sensors = st.sidebar.multiselect("Select Sensors", all_sensors, default=all_sensors)

# Temperature Threshold Filter
min_temp = float(df["Temperature"].min())
max_temp = float(df["Temperature"].max())
temp_range = st.sidebar.slider(
    "Temperature range (°C)",
    min_value=min_temp,
    max_value=max_temp,
    value=(min_temp, max_temp)
)

# Apply filters
df_filtered = df[
    df["Sensor_ID"].isin(selected_sensors) &
    df["Temperature"].between(temp_range[0], temp_range[1])
]

# ---------------------------------------------------------------------------
# 3. Main Page Content
# ---------------------------------------------------------------------------
st.title("🌡️ Sensor Temperature Dashboard")
st.write("Real-time visual analysis of temperature telemetry from IoT sensor nodes.")

if df_filtered.empty:
    st.warning("No sensor measurements match the selected filters. Please expand your selection.")
    st.stop()

# --- KPI Row ---
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Average Temperature", f"{df_filtered['Temperature'].mean():.2f} °C")
with col2:
    st.metric("Max Temperature", f"{df_filtered['Temperature'].max():.2f} °C")
with col3:
    st.metric("Min Temperature", f"{df_filtered['Temperature'].min():.2f} °C")
with col4:
    st.metric("Total Readings", f"{len(df_filtered):,}")

st.divider()

# --- Layout: Charts ---
tab_charts, tab_dist, tab_raw = st.tabs(["📈 Time Series Analysis", "📊 Temperature Distribution", "📋 Raw Dataset"])

with tab_charts:
    st.subheader("Temperature Trends Over Time")
    fig_line = px.line(
        df_filtered,
        x="Timestamp",
        y="Temperature",
        color="Sensor_ID",
        title="Sensor Temperature Readings Over Time",
        labels={"Timestamp": "Time of Reading", "Temperature": "Temperature (°C)", "Sensor_ID": "Sensor ID"},
        markers=True
    )
    st.plotly_chart(fig_line, use_container_width=True)

with tab_dist:
    st.subheader("Temperature Spread & Distribution")
    col_hist, col_box = st.columns(2)
    
    with col_hist:
        fig_hist = px.histogram(
            df_filtered,
            x="Temperature",
            color="Sensor_ID",
            nbins=30,
            title="Frequency of Recorded Temperatures",
            labels={"Temperature": "Temperature (°C)"}
        )
        st.plotly_chart(fig_hist, use_container_width=True)
        
    with col_box:
        fig_box = px.box(
            df_filtered,
            x="Sensor_ID",
            y="Temperature",
            color="Sensor_ID",
            title="Temperature Distribution per Sensor Node",
            labels={"Sensor_ID": "Sensor", "Temperature": "Temperature (°C)"}
        )
        st.plotly_chart(fig_box, use_container_width=True)

with tab_raw:
    st.subheader("Filterable Data Log")
    st.dataframe(df_filtered, hide_index=True, use_container_width=True)
    st.download_button(
        "Download Selected Data (CSV)",
        data=df_filtered.to_csv(index=False).encode("utf-8"),
        file_name="sensor_filtered.csv",
        mime="text/csv"
    )

# --- Analyst Narrative / Description Section ---
st.divider()
st.subheader("🔍 Data Analyst Commentary & Insights")
st.markdown(f"""
This interactive dashboard provides deep visibility into the climate or equipment environment monitored by **{len(selected_sensors)} sensor(s)**.

### Key Takeaways:
- **Thermal Performance**: The system's average temperature resides at **{df_filtered['Temperature'].mean():.2f} °C**.
- **Anomaly & Extremes**: The highest detected temperature peak is **{df_filtered['Temperature'].max():.2f} °C**, which may indicate brief heat spikes, while the lowest reading dips to **{df_filtered['Temperature'].min():.2f} °C**.
- **Consistency**: Use the *Temperature Distribution* tab above to inspect stability. Sensors showing tightly-packed boxes represent stable environments, whereas broad boxes signal areas experiencing high thermal fluctuations.
""")
