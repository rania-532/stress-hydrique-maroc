.PHONY: install lint format test cov demo api clean artifacts
 
install:
	pip install -r requirements-dev.txt
	pip install -e .
	pre-commit install
 
lint:
	ruff check src tests
 
format:
	ruff format src tests
	ruff check --fix src tests
 
test:
	pytest
 
cov:
	pytest --cov=stress_hydrique --cov-report=term-missing
 
demo:
	bash scripts/demo_offline.sh
 
api:
	uvicorn stress_hydrique.api.main:app --reload --port 8000
 
clean:
	rm -rf .pytest_cache .ruff_cache htmlcov .coverage
 
# Copie les artefacts nécessaires à l'image Docker de l'API (données prêtes, prévisions, rapport).
artifacts:
	mkdir -p deploy/artifacts/gold deploy/artifacts/models deploy/artifacts/reports
	cp data/gold/*_dataset.parquet deploy/artifacts/gold/
	cp models/*_forecast.parquet models/*_metrics.json deploy/artifacts/models/
	cp reports/quality_report.json deploy/artifacts/reports/
