"""Feature engineering for the power-prediction models."""
import numpy as np
import pandas as pd

FEATURES = ["ws_norm", "ti", "air_density", "dir_sin", "dir_cos", "hour_sin", "hour_cos"]


def make_features(df):
    """Build the model inputs from weather data only (no power-related signals)."""
    X = pd.DataFrame(index=df.index)
    X["ws_norm"] = df["wind_speed_norm"]
    X["ti"] = (df["wind_speed_std"] / df["wind_speed"].clip(lower=1)).clip(upper=1)
    X["air_density"] = df["air_density"]
    rad = np.radians(df["wind_dir"])
    X["dir_sin"], X["dir_cos"] = np.sin(rad), np.cos(rad)
    hour = df["timestamp"].dt.hour + df["timestamp"].dt.minute / 60
    X["hour_sin"] = np.sin(2 * np.pi * hour / 24)
    X["hour_cos"] = np.cos(2 * np.pi * hour / 24)
    return X[FEATURES]