"""Tests des contrats HTTP de l'API read-only."""

from fastapi.testclient import TestClient

from stress_hydrique.api.main import app

client = TestClient(app)


def test_health_and_zones():
    health = client.get("/api/health")
    zones = client.get("/api/zones")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert zones.status_code == 200
    assert any(zone["id"] == "souss_massa" for zone in zones.json())
    assert {zone["id"] for zone in zones.json()} == {
        "chaouia_settat",
        "saiss_meknes",
        "haouz",
        "souss_massa",
        "doukkala",
    }


def test_sources_expose_registry_and_pipeline_status():
    response = client.get("/api/sources")
    assert response.status_code == 200
    sources = response.json()["sources"]
    assert sources
    assert {source["id"] for source in sources} == {
        "nasa_power",
        "open_meteo_era5",
        "modis_mod13q1",
        "datagouv_rain_stations",
        "datagouv_production_vegetale",
        "datagouv_indicateurs",
        "datagouv_dams_tensift",
        "chirps_v3",
        "faostat",
    }
    assert all(source["pipeline_status"] for source in sources)
    assert (
        next(source for source in sources if source["id"] == "open_meteo_era5")["pipeline_status"]
        == "active_current"
    )
    assert next(source for source in sources if source["id"] == "chirps_v3")["pipeline_status"] == "to_test"


def test_unknown_zone_is_404():
    response = client.get("/api/zones/unknown/timeseries")
    assert response.status_code == 404
    extension = client.get("/api/zones/gharb/timeseries")
    assert extension.status_code == 404


def test_invalid_scenario_is_422():
    response = client.get("/api/zones/souss_massa/forecast?scenario=C")
    assert response.status_code == 422


def test_gold_timeseries_contract():
    response = client.get("/api/zones/souss_massa/timeseries")
    assert response.status_code in {200, 404}
    if response.status_code == 200:
        payload = response.json()
        assert payload["zone_id"] == "souss_massa"
        assert payload["rows"]
