"""Schémas de réponse de l'API."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    service: str


class ZoneResponse(BaseModel):
    id: str
    name: str
    role: str
    status: str
    latitude: float | None = None
    longitude: float | None = None


class DataResponse(BaseModel):
    zone_id: str
    rows: list[dict[str, Any]]
    scenario: str | None = None
    model: str | None = None
    metrics: dict[str, Any] | None = None
    next_month: dict[str, Any] | None = None


class QualityResponse(BaseModel):
    report: dict[str, Any]


class SourcesResponse(BaseModel):
    sources: list[dict[str, Any]]
