import pytest

from stress_hydrique.parsers.production import load_indicateurs, load_production, national_yield, reconcile_yields

EXPECTED_YIELDS = [1.60, 1.02, 1.84, 1.45, 2.14, 0.94, 1.76, 2.27, 1.46, 0.73, 2.34, 0.94]


@pytest.fixture(scope="module")
def prod(fixtures_dir):
    path = fixtures_dir / "20230714-production-vegetale-2010-2022.xlsx"
    if not path.exists():
        pytest.skip("Fixture agricole absente : à récupérer depuis data.gov.ma")
    return load_production(path)


def test_production_shape_and_scope(prod):
    assert len(prod) == 14690
    assert prod["campagne"].nunique() == 12
    scopes = prod.groupby("campagne")["scope"].agg(lambda values: (values == "national").mean())
    assert (scopes.loc["2010/2011":"2019/2020"] > 0.95).all()
    assert scopes.loc["2020/2021"] < 0.5


def test_national_cereal_yield(prod):
    yields = national_yield(prod)
    assert len(yields) == 12
    assert yields["rdt_t_ha"].round(2).tolist() == pytest.approx(EXPECTED_YIELDS, abs=0.011)
    assert yields.loc[yields["campagne"] == "2020/2021", "method"].iloc[0] == "somme_detail"


def test_reconciliation_between_two_files(prod, fixtures_dir):
    path = fixtures_dir / "indicateurs-sectoriels-agriculture-peche.xlsx"
    if not path.exists():
        pytest.skip("Fixture des indicateurs absente : à récupérer depuis data.gov.ma")
    indicators = load_indicateurs(path)
    reconciliation = reconcile_yields(national_yield(prod), indicators, tolerance_qx=0.3)
    assert len(reconciliation) == 5
    assert reconciliation["ok"].all(), reconciliation
    assert (reconciliation["ecart_qx_ha"] < 0.01).sum() == 4
