from stress_hydrique.ingestion import datagouv

from .helpers import FakeResponse, FakeSession


def test_list_resources():
    payload = {
        "success": True,
        "result": {"resources": [{"id": "r1", "name": "ABHSM-2022-2023", "format": "XLSX", "url": "https://x/f.xlsx"}]},
    }
    session = FakeSession({("GET", "/package_show"): FakeResponse(payload)})
    resources = datagouv.list_resources("pluie-agadir", session=session)
    assert resources == [{"id": "r1", "name": "ABHSM-2022-2023", "format": "XLSX", "url": "https://x/f.xlsx"}]


def test_download_writes_file(tmp_path):
    session = FakeSession({("GET", "/f.xlsx"): FakeResponse(content=b"abc")})
    output = datagouv.download("https://x/f.xlsx", tmp_path / "sub" / "f.xlsx", session=session)
    assert output.read_bytes() == b"abc"
