import pandas as pd

# A flight "has a carrier delay" if CarrierDelay > 0. Flights where the
# airline filed zero carrier delay minutes count against the rate denominator
# but not the numerator — they dilute the rate, which is intentional.
CARRIER_DELAY_THRESHOLD = 0

# Routes at or above this percentile of composite score are flagged High Risk.
# Routes between the 50th and 75th percentile are flagged Monitor.
HIGH_RISK_PERCENTILE = 75
MONITOR_PERCENTILE = 50


def compute_risk_table(df: pd.DataFrame, carrier: str, origin: str) -> pd.DataFrame:
    """
    For every route (origin → dest) operated by `carrier` out of `origin`,
    compute:
      - total_flights
      - carrier_delay_rate  (share of flights with CarrierDelay > 0)
      - avg_carrier_delay   (mean CarrierDelay across ALL flights, zeros included)
      - composite_score     (rate × avg_delay)
      - flag                (HIGH RISK / MONITOR / OK)

    The composite score captures both frequency and severity. A route that is
    delayed 50 % of the time by 1 minute has the same score as one delayed
    10 % of the time by 5 minutes — but a route with both high frequency AND
    high severity dominates both.

    Flag thresholds are computed within this carrier+origin slice, not
    globally, so the watchlist is always relative to the peer routes.
    """
    subset = df[(df["carrier"] == carrier) & (df["origin"] == origin)].copy()

    if subset.empty:
        return pd.DataFrame()

    # Group by destination (each dest is one route leg)
    grp = subset.groupby("dest")

    total_flights = grp["carrier_delay"].count().rename("total_flights")

    # Rate: proportion of flights that had any carrier delay
    carrier_delay_rate = (
        grp["carrier_delay"]
        .apply(lambda s: (s > CARRIER_DELAY_THRESHOLD).mean())
        .rename("carrier_delay_rate")
    )

    # Average delay across ALL flights (zeros included) — not just delayed ones.
    # This is more conservative than "avg delay given delay occurred" and
    # better reflects the operational cost per departure.
    avg_carrier_delay = grp["carrier_delay"].mean().rename("avg_carrier_delay")

    # Breakdown columns used in the drill-down view
    avg_weather = grp["weather_delay"].mean().rename("avg_weather_delay")
    avg_nas = grp["nas_delay"].mean().rename("avg_nas_delay")
    avg_late_aircraft = grp["late_aircraft_delay"].mean().rename("avg_late_aircraft_delay")

    risk = pd.concat(
        [total_flights, carrier_delay_rate, avg_carrier_delay,
         avg_weather, avg_nas, avg_late_aircraft],
        axis=1,
    ).reset_index()

    risk["composite_score"] = risk["carrier_delay_rate"] * risk["avg_carrier_delay"]

    # Percentile thresholds relative to this carrier+origin set
    p75 = risk["composite_score"].quantile(HIGH_RISK_PERCENTILE / 100)
    p50 = risk["composite_score"].quantile(MONITOR_PERCENTILE / 100)

    def _flag(score: float) -> str:
        if score >= p75:
            return "HIGH RISK"
        if score >= p50:
            return "MONITOR"
        return "OK"

    risk["flag"] = risk["composite_score"].apply(_flag)

    # Sort worst-first
    risk = risk.sort_values("composite_score", ascending=False).reset_index(drop=True)

    # Build the display route label
    risk["route"] = origin + " → " + risk["dest"]

    return risk
