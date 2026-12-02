import pytest
 
from stress_hydrique.parsers.rain_stations import RainFileError, parse_many, parse_rain_station_file
 
 
def test_agadir_recent_year_is_complete(rain_files):
    df = parse_rain_station_file(rain_files["agadir_2021"])
    assert len(df) == 365
    assert df["hydro_year"].unique().tolist() == [2021]
    assert df["date"].min().strftime("%Y-%m-%d") == "2021-09-01"
    assert df["date"].max().strftime("%Y-%m-%d") == "2022-08-31"
    assert df["rain_mm"].isna().sum() == 0
    assert df["rain_mm"].sum() == pytest.approx(101.1, abs=0.1)
 
 
def test_wet_year_total(rain_files):
    df = parse_rain_station_file(rain_files["agadir_2009"])
    assert df["rain_mm"].sum() == pytest.approx(613.3, abs=0.1)
 
 
def test_missing_months_are_not_zero(rain_files):
    """Septembre à décembre 1986 sont vides : ce sont des manquants, pas des zéros."""
    df = parse_rain_station_file(rain_files["agadir_1986"])
    autumn = df[df["date"].dt.month.isin([9, 10, 11, 12])]
    assert autumn["rain_mm"].isna().all()
    assert (autumn["flag"] == "missing").all()
    assert df["rain_mm"].isna().sum() == 122
 
 
def test_trace_code_counts_zero_and_is_flagged(rain_files):
    df = parse_rain_station_file(rain_files["ait_melloul_2011"])
    assert len(df) == 366  # année bissextile (février 2012)
    assert (df["flag"] == "trace").sum() > 0
    assert df.loc[df["flag"] == "trace", "rain_mm"].eq(0).all()
    assert df["rain_mm"].isna().sum() == 61
    assert df["rain_mm"].sum() == pytest.approx(37.5, abs=0.1)
 
 
def test_station_metadata(rain_files):
    df = parse_rain_station_file(rain_files["tachfine_2020"])
    assert "TACHFINE" in df["station_name"].iloc[0].upper()
    # Les coordonnées sont absentes (0) dans les fichiers : on le constate, sans l'inventer.
    assert df[["x", "y", "z"]].iloc[0].fillna(0).eq(0).all()
 
 
def test_invalid_file_raises(tmp_path):
    import openpyxl
 
    wb = openpyxl.Workbook()
    wb.active["A1"] = "pas une grille de pluie"
    path = tmp_path / "bad.xlsx"
    wb.save(path)
    with pytest.raises(RainFileError):
        parse_rain_station_file(path)
 
 
def test_parse_many_reports_errors(rain_files, tmp_path):
    import openpyxl
 
    wb = openpyxl.Workbook()
    bad = tmp_path / "bad.xlsx"
    wb.save(bad)
    df = parse_many([rain_files["agadir_2021"], bad])
    assert len(df) == 365
    assert len(df.attrs["errors"]) == 1
