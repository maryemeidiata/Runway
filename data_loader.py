import glob
import pandas as pd
import streamlit as st

# The BTS export uses these column names. We rename them immediately after
# loading so the rest of the codebase uses readable names.
COLUMN_MAP = {
    "FL_DATE": "flight_date",
    "OP_UNIQUE_CARRIER": "carrier",
    "ORIGIN": "origin",
    "DEST": "dest",
    "CANCELLED": "cancelled",
    "ARR_DELAY": "arr_delay",
    "CARRIER_DELAY": "carrier_delay",
    "WEATHER_DELAY": "weather_delay",
    "NAS_DELAY": "nas_delay",
    "SECURITY_DELAY": "security_delay",
    "LATE_AIRCRAFT_DELAY": "late_aircraft_delay",
}

DELAY_COLS = [
    "carrier_delay",
    "weather_delay",
    "nas_delay",
    "security_delay",
    "late_aircraft_delay",
]


@st.cache_data(show_spinner="Loading flight data…")
def load_data(data_dir: str) -> pd.DataFrame:
    """
    Reads all CSV files in data_dir, concatenates them, renames columns,
    and applies cleaning rules.

    Cleaning rules:
    - Drop cancelled flights (CANCELLED == 1). We have no arrival delay to
      analyse for these and including them would dilute delay rates.
    - Fill NaN in delay columns with 0. BTS leaves delay breakdowns blank
      when the flight is on time; that is semantically zero, not missing.
    """
    paths = glob.glob(f"{data_dir}/*.csv")
    frames = [pd.read_csv(p, usecols=list(COLUMN_MAP.keys())) for p in paths]
    df = pd.concat(frames, ignore_index=True)

    df = df.rename(columns=COLUMN_MAP)

    # Exclude cancelled flights before any delay analysis
    df = df[df["cancelled"] != 1.0].copy()

    # NaN on delay columns means the flight was on time — treat as 0
    df[DELAY_COLS] = df[DELAY_COLS].fillna(0)

    return df
