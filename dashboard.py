
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from streamlit_autorefresh import st_autorefresh


# ==========================================
# CONFIGURATION
# ==========================================

CSV_FILE = Path(__file__).with_name(
    "simulated_telemetry.csv"
)

st.set_page_config(
    page_title="Rail Vehicle Monitor",
    page_icon="🚆",
    layout="wide"
)

# Refresh dashboard every second
st_autorefresh(
    interval=1000,
    key="telemetry_refresh"
)


# ==========================================
# HEADER
# ==========================================

st.title("Rail Vehicle Condition Monitor")

st.caption(
    "ESP32 Embedded Systems | Condition Monitoring"
)

st.divider()


# ==========================================
# LOAD TELEMETRY
# ==========================================

if not CSV_FILE.exists():

    st.error("Telemetry file not found.")
    st.stop()

try:

    df = pd.read_csv(CSV_FILE)

except (pd.errors.EmptyDataError, PermissionError):

    st.warning("Waiting for telemetry data...")
    st.stop()


if df.empty:

    st.warning("No telemetry data available.")
    st.stop()


df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce"
)

latest = df.iloc[-1]


# ==========================================
# CURRENT SYSTEM STATUS
# ==========================================

temperature = latest["temperature_c"]

state = str(latest["state"])

sensor_ok = bool(latest["sensor_ok"])

doors_closed = bool(latest["doors_closed"])

motor_enabled = bool(latest["motor_enabled"])


# ==========================================
# METRICS
# ==========================================

col1, col2, col3, col4 = st.columns(4)


with col1:

    if pd.notna(temperature):

        st.metric(
            "Temperature",
            f"{temperature:.2f} °C"
        )

    else:

        st.metric("Temperature", "N/A")


with col2:

    st.metric(
        "System State",
        state
    )


with col3:

    st.metric(
        "Sensor",
        "ONLINE" if sensor_ok else "FAULT"
    )


with col4:

    st.metric(
        "Motor",
        "ENABLED" if motor_enabled else "BLOCKED"
    )


st.divider()


# ==========================================
# TEMPERATURE CHART
# ==========================================

st.subheader("Temperature Monitoring")

chart_data = df.dropna(
    subset=["temperature_c", "timestamp"]
)

if not chart_data.empty:

    fig = px.line(
        chart_data,
        x="timestamp",
        y="temperature_c",
        markers=True,
        title="Motor Temperature History"
    )

    fig.add_hline(
        y=35.0,
        line_dash="dash",
        annotation_text="Warning threshold"
    )

    fig.update_layout(
        xaxis_title="Time",
        yaxis_title="Temperature (°C)",
        height=400
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


st.divider()


# ==========================================
# VEHICLE SUBSYSTEM
# ==========================================

st.subheader("Vehicle Subsystem Status")

col1, col2, col3 = st.columns(3)

with col1:

    st.write(
        "Doors:",
        "CLOSED" if doors_closed else "OPEN"
    )

with col2:

    st.write(
        "Motor request:",
        "ACTIVE" if bool(latest["motor_requested"])
        else "INACTIVE"
    )

with col3:

    st.write(
        "Reason:",
        latest["reason"]
    )


# ==========================================
# ALARM HISTORY
# ==========================================

st.divider()

st.subheader("Alarm History")

alarms = df[
    df["state"].isin(["WARNING", "FAULT"])
]

if alarms.empty:

    st.success("No alarms detected.")

else:

    st.dataframe(
        alarms[
            [
                "timestamp",
                "temperature_c",
                "state",
                "reason"
            ]
        ].tail(20).iloc[::-1],
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# SYSTEM INFORMATION
# ==========================================

st.divider()

st.caption(
    f"Device: {latest['device_id']} | "
    f"Samples collected: {len(df)} | "
    f"Data source: CSV telemetry simulator"
)
