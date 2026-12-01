import pytest

from stress_hydrique import config


def test_zones_core_and_extension():
    zones = config.load_zones()
    assert len(zones) == 7
    core = config.load_zones(status="noyau")
    assert set(core) == {"chaouia_settat", "saiss_meknes", "haouz", "souss_massa", "doukkala"}
    assert {z: len(core[z].points) for z in core} == {
        "chaouia_settat": 2, "saiss_meknes": 2, "haouz": 1, "souss_massa": 2, "doukkala": 1,
    }  # fmt: skip


def test_all_points_are_inside_morocco_bounding_box():
    """Garde-fou contre une faute de frappe (longitude sans signe moins, latitude et longitude inversées)."""
    for zone in config.load_zones().values():
        for p in zone.points:
            assert 27 <= p.lat <= 36, f"{p.id} : latitude hors du Maroc"
            assert -14 <= p.lon <= -1, f"{p.id} : longitude hors du Maroc (signe moins oublié ?)"


def test_point_ids_are_unique():
    ids = [p.id for z in config.load_zones().values() for p in z.points]
    assert len(ids) == len(set(ids))


def test_weather_point_is_centroid():
    lat, lon = config.load_zones()["souss_massa"].weather_point()
    assert lat == pytest.approx(30.3452, abs=1e-4)
    assert lon == pytest.approx(-9.2715, abs=1e-4)


def test_zone_without_points_has_no_weather_point():
    with pytest.raises(ValueError):
        config.load_zones()["gharb"].weather_point()


def test_periods_do_not_overlap():
    p = config.load_periods()
    assert p["train_hydro_years"][1] < p["valid_hydro_years"][0]
    assert p["valid_hydro_years"][1] < p["test_hydro_years"][0]


def test_station_map_and_sources():
    assert config.load_station_map() == {131: "souss_massa", 6235: "souss_massa"}
    ids = {s["id"] for s in config.load_sources()}
    assert {"nasa_power", "open_meteo_era5", "modis_mod13q1"} <= ids
