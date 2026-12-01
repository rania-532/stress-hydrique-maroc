import pytest
 
from stress_hydrique.ingestion import nasa_power, open_meteo
 
from .helpers import FakeResponse, FakeSession
 
 
def test_power_params_format_dates():
    params = nasa_power.build_params(30.4, -9.6, "2000-01-01", "2024-12-31")
    assert params["start"] == "20000101" and params["end"] == "20241231"
    assert params["community"] == "ag" and "PRECTOTCORR" in params["parameters"]
 
 
def test_power_fetch_daily_with_fake_session():
    payload = {"properties": {"parameter": {"PRECTOTCORR": {"20240101": 0.5}, "T2M": {"20240101": 11.0}}}}
    session = FakeSession({("GET", "/point"): FakeResponse(payload)})
    df = nasa_power.fetch_daily(30.4, -9.6, "2024-01-01", "2024-01-01", session=session)
    assert df["precip_mm"].iloc[0] == 0.5
    assert session.calls[0][2]["params"]["latitude"] == 30.4
 
 
def test_open_meteo_fetch_daily_with_fake_session():
    payload = {"daily": {"time": ["2024-01-01"], "precipitation_sum": [1.0], "temperature_2m_mean": [10.0]}}
    session = FakeSession({("GET", "/archive"): FakeResponse(payload)})
    df = open_meteo.fetch_daily(30.3, -9.6, "2024-01-01", "2024-01-01", session=session)
    assert df["tmean_c"].iloc[0] == 10.0
 
 
def test_http_retries_then_raises(monkeypatch):
    import requests
 
    from stress_hydrique.ingestion import http
 
    monkeypatch.setattr(http.time, "sleep", lambda s: None)
 
    class Broken:
        def get(self, *a, **k):
            raise requests.ConnectionError("réseau coupé")
 
    with pytest.raises(requests.ConnectionError):
        http.get("https://exemple.test", session=Broken(), retries=2)
