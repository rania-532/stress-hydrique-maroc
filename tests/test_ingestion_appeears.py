import pytest

from stress_hydrique.ingestion import appeears

from .helpers import FakeResponse, FakeSession


def test_date_conversion_and_task_structure():
    assert appeears.to_appeears_date("2000-02-18") == "02-18-2000"
    points = [{"id": "souss3", "category": "souss_massa", "latitude": 30.33367, "longitude": -9.579686}]
    task = appeears.build_point_task("test", points, "2000-02-18", "2026-10-31")
    assert task["task_type"] == "point"
    assert task["params"]["dates"][0] == {"startDate": "02-18-2000", "endDate": "10-31-2026"}
    assert len(task["params"]["layers"]) == 4
    assert task["params"]["layers"][0] == {"product": "MOD13Q1.061", "layer": "_250m_16_days_NDVI"}


def test_point_validation():
    with pytest.raises(ValueError):
        appeears.build_point_task("x", [{"id": "a"}], "2000-02-18", "2000-03-01")


def test_full_flow_with_fake_session(tmp_path):
    routes = {
        ("POST", "/login"): FakeResponse({"token": "abc"}),
        ("POST", "/task"): FakeResponse({"task_id": "T1"}),
        ("GET", "/task/T1"): FakeResponse({"status": "done"}),
        ("GET", "/bundle/T1"): FakeResponse(
            {"files": [{"file_name": "x/run-MOD13Q1-061-results.csv", "file_id": "F1"}]}
        ),
        ("GET", "/bundle/T1/F1"): FakeResponse(content=b"ID,Date\nsouss3,2000-02-18\n"),
    }
    client = appeears.AppEEARSClient("u", "p", session=FakeSession(routes))
    client.login()
    task_id = client.submit({"task_type": "point"})
    client.wait(task_id, poll_seconds=0, timeout_seconds=5)
    output = client.download_results_csv(task_id, tmp_path)
    assert output.name == "run-MOD13Q1-061-results.csv"
    assert output.read_bytes().startswith(b"ID,Date")


def test_requires_credentials():
    with pytest.raises(appeears.AppEEARSError):
        appeears.AppEEARSClient("", "").login()


def test_failed_task_raises():
    routes = {("GET", "/task/T9"): FakeResponse({"status": "error"})}
    client = appeears.AppEEARSClient("u", "p", session=FakeSession(routes))
    client.token = "abc"
    with pytest.raises(appeears.AppEEARSError):
        client.wait("T9", poll_seconds=0, timeout_seconds=5)
