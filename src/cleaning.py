"""Functions to clean the Kelmarsh SCADA data."""
import numpy as np
import pandas as pd

STOP_CATS = ["Forced outage", "Scheduled Maintenance",
             "Out of Electrical Specification", "Requested Shutdown"]


def frozen_flag(s, min_len=18):
    """True where a value repeats unchanged for at least min_len consecutive rows.

    18 rows = 3 hours at 10-minute intervals.
    """
    run_id = s.ne(s.shift()).cumsum()                 # new number whenever the value changes
    run_len = s.groupby(run_id).transform("size")     # length of each run
    return s.notna() & (run_len >= min_len)


def flag_from_events(scada, events, categories):
    """True for every 10-minute row that overlaps an event of the given IEC categories.

    Events without an end time (instant messages) are ignored, because their
    time range is unknown. scada must be sorted by turbine_id and timestamp.
    """
    flag = np.zeros(len(scada), dtype=bool)
    sel = events[events["IEC category"].isin(categories)]
    sel = sel.dropna(subset=["Timestamp end"])   # instant messages without an end can't be placed in time
    tid_all = scada["turbine_id"].to_numpy()
    ts_all = scada["timestamp"].to_numpy()
    for tid, ev in sel.groupby("turbine_id"):
        rows = np.flatnonzero(tid_all == tid)          # row numbers of this turbine
        ts = ts_all[rows]                              # its timestamps (sorted)
        first = np.searchsorted(ts, (ev["Timestamp start"] - pd.Timedelta(minutes=10)).to_numpy(), side="right")
        last = np.searchsorted(ts, ev["Timestamp end"].to_numpy(), side="left")
        for a, b in zip(first, last):
            flag[rows[a:b]] = True
    return pd.Series(flag, index=scada.index)


def add_air_density(scada, p_site=99_500, r_air=287.05):
    """Add air density (kg/m³) and IEC 61400-12-1 normalised wind speed (m/s)."""
    scada["air_density"] = p_site / (r_air * (scada["amb_temp"] + 273.15))
    scada["wind_speed_norm"] = scada["wind_speed"] * (scada["air_density"] / 1.225) ** (1 / 3)
    return scada