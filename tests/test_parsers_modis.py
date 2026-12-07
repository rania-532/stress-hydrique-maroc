import pandas as pd
import pytest

from stress_hydrique.parsers.modis import load_modis_csv


def test_modis_two_points(fixtures_dir):
    df = load_modis_csv(fixtures_dir / "modis_tour2_souss3_chaouia1.csv")
    assert set(df["point_id"]) == {"souss3", "chaouia1"}
    assert (df.groupby("point_id").size() == 614).all()
    assert df["date"].min() == pd.Timestamp("2000-02-18")
    assert df["date"].max() == pd.Timestamp("2026-10-16")
    assert df["ndvi"].between(-0.2, 1.0).all()


def test_modis_quality_flags(fixtures_dir):
    df = load_modis_csv(fixtures_dir / "modis_tour2_souss3_chaouia1.csv")
    souss = df[df["point_id"] == "souss3"]
    assert souss["good"].mean() == pytest.approx(0.912, abs=0.005)
    assert souss["water"].mean() == pytest.approx(0.064, abs=0.005)
