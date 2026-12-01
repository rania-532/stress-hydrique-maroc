"""NASA POWER : séries météo journalières pour un point (API gratuite, sans authentification)."""
 
from __future__ import annotations
 
import pandas as pd
 
from ..parsers.weather import parse_power_json
from . import http
 
BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
DEFAULT_PARAMETERS = ["PRECTOTCORR", "T2M", "T2M_MAX", "T2M_MIN"]
 
 
def build_params(lat: float, lon: float, start: str, end: str, parameters: list[str] | None = None) -> dict:
    """Dates au format AAAA-MM-JJ en entrée ; l'API attend AAAAMMJJ."""
    return {
        "parameters": ",".join(parameters or DEFAULT_PARAMETERS),
        "community": "ag",
        "latitude": lat,
        "longitude": lon,
        "start": start.replace("-", ""),
        "end": end.replace("-", ""),
        "format": "json",
    }
 
 
def fetch_raw(lat: float, lon: float, start: str, end: str, parameters: list[str] | None = None, session=None) -> dict:
    """Réponse JSON brute (c'est ce que l'on conserve dans la zone brute)."""
    response = http.get(BASE_URL, build_params(lat, lon, start, end, parameters), session=session)
    return response.json()
 
 
def fetch_daily(
    lat: float, lon: float, start: str, end: str, parameters: list[str] | None = None, session=None
) -> pd.DataFrame:
    return parse_power_json(fetch_raw(lat, lon, start, end, parameters, session))
