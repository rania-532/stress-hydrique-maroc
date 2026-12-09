import json

import pandas as pd

from stress_hydrique.ingestion import bronze


def test_bronze_writes_file_and_provenance(tmp_path):
    path = bronze.write_bronze("nasa_power", "souss.json", {"a": 1}, {"zone": "souss_massa"}, base_dir=tmp_path)
    assert json.loads(path.read_text()) == {"a": 1}
    meta = json.loads((path.parent / "souss.json.meta.json").read_text())
    assert meta["zone"] == "souss_massa" and len(meta["sha256"]) == 64


def test_bronze_is_byte_identical(tmp_path):
    path = bronze.write_bronze("x", "f.bin", b"\x00\x01\x02", base_dir=tmp_path)
    assert path.read_bytes() == b"\x00\x01\x02"


def test_incremental_start():
    assert bronze.incremental_start(None, "2000-01-01") == "2000-01-01"
    dates = pd.Series(pd.to_datetime(["2024-12-30", "2025-01-10"]))
    assert bronze.incremental_start(dates, "2000-01-01", overlap_days=7) == "2025-01-03"
