"""HTTP session shared by the calls Platine makes itself (covers, YouTube Music)."""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

from .config import settings


def session() -> requests.Session:
    """Session that retries transient errors (429, 5xx), including YouTube Music POST requests."""
    http = requests.Session()
    retry = Retry(total=3, backoff_factor=0.5, status_forcelist=(429, 500, 502, 503, 504), allowed_methods=None)
    http.mount("https://", HTTPAdapter(max_retries=retry))
    if settings.proxy:
        http.proxies.update({"http": settings.proxy, "https": settings.proxy})
    return http
