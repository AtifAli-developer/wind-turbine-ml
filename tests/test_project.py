"""Small tests for the project functions."""
import numpy as np
import pandas as pd

from src.cleaning import add_air_density
from src.load_data import turbine_id_from_name
from src.models import FEATURES, make_features


def test_air_density_standard_conditions():
    df = pd.DataFrame({"amb_temp": [15.0], "wind_speed": [8.0]})
    out = add_air_density(df, p_site=101_325)
    assert abs(out["air_density"].iloc[0] - 1.225) < 0.001
    assert abs(out["wind_speed_norm"].iloc[0] - 8.0) < 0.01


def test_turbine_id_from_file_name():
    assert turbine_id_from_name("Turbine_Data_Kelmarsh_3_2019-01-01_-_2020-01-01_230.csv") == 3


def test_make_features_columns_and_range():
    df = pd.DataFrame({
        "wind_speed_norm": [5.0, 10.0], "wind_speed": [5.0, 0.5], "wind_speed_std": [0.5, 2.0],
        "air_density": [1.22, 1.23], "wind_dir": [0.0, 90.0],
        "timestamp": pd.to_datetime(["2020-01-01 00:00", "2020-01-01 12:00"])})
    X = make_features(df)
    assert list(X.columns) == FEATURES
    assert X["ti"].between(0, 1).all()
    assert np.isclose(X.loc[1, "dir_sin"], 1.0)