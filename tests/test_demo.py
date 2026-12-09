from stress_hydrique.demo import stage_fixtures


def test_stage_fixtures_copies_available_files(tmp_path, fixtures_dir):
    copied = stage_fixtures(tmp_path / "raw", fixtures_dir)
    assert copied
    assert (tmp_path / "raw" / "nasa_power" / "souss_massa.csv").exists()
