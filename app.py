import streamlit as st
import pandas as pd
import fastf1
import matplotlib.pyplot as plt
from pathlib import Path

CACHE_DIR = Path("cache")
CACHE_DIR.mkdir(exist_ok=True)
fastf1.Cache.enable_cache(str(CACHE_DIR))

st.set_page_config(page_title="F1 Race Data Portfolio", page_icon="🏁", layout="wide")
st.title("🏁 F1 Race Data Portfolio")
st.caption("Telemetry and strategy exploration powered by FastF1")

with st.sidebar:
    st.header("Session")
    year = st.selectbox("Season", list(range(2026, 2017, -1)), index=2)
    event = st.text_input("Grand Prix", value="Monaco")
    session_name = st.selectbox("Session", ["R", "Q", "FP1", "FP2", "FP3", "S"], index=0)
    load = st.button("Load session", type="primary")

@st.cache_data(ttl=24 * 60 * 60, show_spinner=False)
def load_session(year, event, session_name):
    session = fastf1.get_session(year, event, session_name)
    session.load(telemetry=True, laps=True, weather=False, messages=False)

    laps = session.laps.copy()
    laps["LapTimeSeconds"] = laps["LapTime"].dt.total_seconds()
    laps = laps[
        laps["LapTimeSeconds"].notna()
        & laps["Team"].notna()
        & laps["Driver"].notna()
    ]
    return session, laps

if load:
    try:
        with st.spinner("Downloading and processing session data..."):
            session, laps = load_session(year, event, session_name)
        st.session_state["session"] = session
        st.session_state["laps"] = laps
        st.success(f"Loaded {year} {event} — {session_name}")
    except Exception as exc:
        st.error(f"Could not load the session: {exc}")

if "laps" not in st.session_state:
    st.info("Choose a session in the sidebar, then click **Load session**.")
    st.stop()

laps = st.session_state["laps"]
session = st.session_state["session"]

st.subheader("Session overview")
metric_columns = st.columns(4)
metric_columns[0].metric("Laps available", f"{len(laps):,}")
metric_columns[1].metric("Drivers", laps["Driver"].nunique())
metric_columns[2].metric("Teams", laps["Team"].nunique())
metric_columns[3].metric("Fastest lap", _ := str(laps["LapTime"].min()).split(".")[0])

tab1, tab2, tab3 = st.tabs(["Lap comparison", "Tyre strategy", "Lap data"])

with tab1:
    driver_options = sorted(laps["Driver"].dropna().unique())
    selected = st.multiselect("Drivers", driver_options, default=driver_options[:2])

    if len(selected) >= 1:
        lap_rows = []
        for driver in selected:
            driver_laps = laps.pick_drivers(driver)
            if not driver_laps.empty:
                lap_rows.append(driver_laps.pick_fastest().get_telemetry().assign(Driver=driver))

        if lap_rows:
            telemetry = pd.concat(lap_rows, ignore_index=True)
            fig, axes = plt.subplots(3, 1, figsize=(12, 9), sharex=True)
            for driver in selected:
                driver_telemetry = telemetry[telemetry["Driver"] == driver]
                distance = driver_telemetry["Distance"]
                axes[0].plot(distance, driver_telemetry["Speed"], label=driver)
                axes[1].plot(distance, driver_telemetry["Throttle"], label=driver)
                axes[2].plot(distance, driver_telemetry["Brake"].astype(int), label=driver)

            axes[0].set_ylabel("Speed (km/h)")
            axes[1].set_ylabel("Throttle (%)")
            axes[2].set_ylabel("Brake")
            axes[2].set_xlabel("Distance (m)")
            for axis in axes:
                axis.grid(alpha=0.25)
                axis.legend()
            fig.tight_layout()
            st.pyplot(fig)
        else:
            st.warning("No telemetry was available for the selected drivers.")
    else:
        st.info("Select at least one driver.")

with tab2:
    if "Compound" in laps.columns:
        stint_data = (
            laps.groupby(["Driver", "Stint", "Compound"], dropna=True)
            .agg(Laps=("LapNumber", "count"), MeanLap=("LapTimeSeconds", "mean"))
            .reset_index()
        )
        stint_data = stint_data.sort_values(["Driver", "Stint"])
        st.dataframe(stint_data, use_container_width=True)

        compound_summary = (
            stint_data.groupby("Compound", dropna=True)["MeanLap"]
            .agg(["count", "mean", "median", "std"])
            .reset_index()
        )
        st.subheader("Compound summary")
        st.dataframe(compound_summary, use_container_width=True)

        fig, ax = plt.subplots(figsize=(10, 5))
        for compound, group in stint_data.groupby("Compound"):
            ax.scatter(group["Stint"], group["MeanLap"], label=str(compound), alpha=0.7)
        ax.set_xlabel("Stint")
        ax.set_ylabel("Mean lap time (seconds)")
        ax.grid(alpha=0.25)
        ax.legend(title="Compound")
        st.pyplot(fig)
    else:
        st.warning("Compound data is not available for this session.")

with tab3:
    visible_columns = [
        "Driver", "Team", "LapNumber", "Stint", "Compound", "TyreLife",
        "LapTimeSeconds", "Sector1Time", "Sector2Time", "Sector3Time",
        "TrackStatus", "IsAccurate",
    ]
    visible_columns = [column for column in visible_columns if column in laps.columns]
    st.dataframe(laps[visible_columns].sort_values(["Driver", "LapNumber"]), use_container_width=True)

st.caption("Use responsibly: telemetry availability varies by season and session.")
