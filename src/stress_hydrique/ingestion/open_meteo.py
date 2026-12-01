"""Open-Meteo (réanalyse ERA5) : usage non commercial gratuit, attribution requise."""
 
from __future__ import annotations
 
import pandas as pd
 
from ..parsers.weather import parse_open_meteo_json
from . import http
 
BASE_URL = "https://archive-api.open-meteo.com/v1/archive"
DAILY = "precipitation_sum,temperature_2m_mean"
 
 
def build_params(lat: float, lon: float, start: str, end: str) -> dict:
    return {
        "latitude": lat,
        "longitude": lon,
        "start_date": start,
        "end_date": end,
        "daily": DAILY,
        "timezone": "UTC",
    }
 
 
def fetch_raw(lat: float, lon: float, start: str, end: str, session=None) -> dict:
    return http.get(BASE_URL, build_params(lat, lon, start, end), session=session).json()
 
 
def fetch_daily(lat: float, lon: float, start: str, end: str, session=None) -> pd.DataFrame:
    return parse_open_meteo_json(fetch_raw(lat, lon, start, end, session))
