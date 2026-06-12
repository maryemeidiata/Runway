# Runway

A flight operations risk tool that helps airline operations managers identify which routes out of a given airport have a controllable delay problem.

Built with Python, pandas, Streamlit, and Plotly.

## What it does

For a selected carrier and origin airport, Runway answers one question: which routes are delayed because of the airline itself, not because of weather or air traffic control?

It computes a risk score for every route and flags the worst offenders so operations managers know where to focus.

## Risk score

The composite score is calculated as:

```
carrier delay rate x avg carrier delay minutes per flight
```

Where:
- **Carrier delay rate** is the share of flights on that route where BTS recorded a non-zero carrier delay
- **Avg carrier delay minutes** is the mean carrier delay across all flights on the route, including on-time flights (zeros count)

This penalises routes that are both frequently delayed and severely delayed. A route delayed 50% of the time by 10 minutes scores worse than one delayed 50% of the time by 1 minute.

Flags are set at the **75th percentile** (High Risk) and **50th percentile** (Monitor) within the selected carrier and origin, so the watchlist is always relative to peer routes.

## Data

BTS Reporting Carrier On-Time Performance, January through June 2024. Six monthly CSV files, roughly 180MB total.

Columns used: `FL_DATE`, `OP_UNIQUE_CARRIER`, `ORIGIN`, `DEST`, `CANCELLED`, `ARR_DELAY`, `CARRIER_DELAY`, `WEATHER_DELAY`, `NAS_DELAY`, `SECURITY_DELAY`, `LATE_AIRCRAFT_DELAY`.

Two cleaning decisions applied at load time:
1. Cancelled flights are excluded. There is no arrival delay to measure.
2. NaN values in delay columns are treated as zero. BTS leaves these blank when the flight arrived on time, so a blank is semantically zero, not missing.

## Running locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Place the six CSV files in the same directory as `app.py`, then run:

```bash
streamlit run app.py
```

## Deploying to Streamlit Community Cloud

1. Push this repository to GitHub (all six CSV files included, or hosted via Git LFS if they exceed the size limit)
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect your GitHub account
3. Select the repository, set the main file path to `app.py`, and deploy

No additional configuration needed. Streamlit Cloud reads `requirements.txt` automatically.

## Project structure

```
app.py           Streamlit UI: layout, controls, charts, and drill-down
data_loader.py   Loads and cleans the six monthly CSV files, cached for the session
risk_engine.py   Business logic: computes risk scores and flags per route
lookups.py       Carrier code and airport code to human-readable name mappings
requirements.txt Python dependencies
```
