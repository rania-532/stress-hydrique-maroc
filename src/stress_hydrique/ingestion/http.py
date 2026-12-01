"""Petit client HTTP avec nouvelles tentatives (backoff exponentiel)."""

from __future__ import annotations

import logging
import time

import requests

log = logging.getLogger(__name__)
USER_AGENT = "stress-hydrique-maroc/0.1 (projet pédagogique)"


def get(
    url: str,
    params: dict | None = None,
    *,
    retries: int = 3,
    timeout: int = 60,
    session: requests.Session | None = None,
    **kwargs,
) -> requests.Response:
    """GET avec 3 tentatives. Lève requests.HTTPError si toutes échouent."""
    http = session or requests
    headers = {"User-Agent": USER_AGENT, **kwargs.pop("headers", {})}
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            response = http.get(url, params=params, timeout=timeout, headers=headers, **kwargs)
            response.raise_for_status()
            return response
        except requests.RequestException as exc:
            last_error = exc
            wait = 2**attempt
            log.warning("Tentative %s/%s échouée (%s) ; nouvelle tentative dans %ss", attempt, retries, exc, wait)
            if attempt < retries:
                time.sleep(wait)
    raise last_error  # type: ignore[misc]
