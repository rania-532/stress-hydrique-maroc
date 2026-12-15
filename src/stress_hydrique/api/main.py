"""Application FastAPI read-only."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query

from . import store
from .schemas import DataResponse, HealthResponse, QualityResponse, SourcesResponse, ZoneResponse

app = FastAPI(title="Stress hydrique Maroc", version="0.4.0", description="Consultation des artefacts Gold et ML")


@app.get("/api/health", response_model=HealthResponse)
def health() -> dict:
    return {"status": "ok", "service": "stress-hydrique-api"}


@app.get("/api/zones", response_model=list[ZoneResponse])
def list_zones() -> list[dict]:
    return store.zones()


def _check_zone(zone_id: str) -> None:
    if not store.zone_exists(zone_id):
        raise HTTPException(status_code=404, detail=f"Zone inconnue: {zone_id}")


@app.get("/api/zones/{zone_id}/timeseries", response_model=DataResponse)
def zone_timeseries(zone_id: str) -> dict:
    _check_zone(zone_id)
    try:
        rows = store.timeseries(zone_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Jeu Gold indisponible") from None
    return {"zone_id": zone_id, "rows": rows}


@app.get("/api/zones/{zone_id}/forecast", response_model=DataResponse)
def zone_forecast(zone_id: str, scenario: str = Query("A", pattern="^[AB]$")) -> dict:
    _check_zone(zone_id)
    try:
        rows = store.forecast(zone_id, scenario)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Prévision indisponible") from None
    return {"zone_id": zone_id, "rows": rows}


@app.get("/api/quality", response_model=QualityResponse)
def quality() -> dict:
    try:
        report = store.quality()
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Rapport de qualité indisponible") from None
    return {"report": report}


@app.get("/api/sources", response_model=SourcesResponse)
def sources() -> dict:
    return {"sources": store.sources()}
