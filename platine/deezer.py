"""Neither Spotify nor YouTube give the genre of a song: Deezer does, with its ISRC code, without a key."""

import logging
import re
import unicodedata
from functools import lru_cache
from typing import Any

from . import http
from .tags import Tags

API = "https://api.deezer.com"
log = logging.getLogger("platine.deezer")


def plain(text: str) -> str:
    """`text` reduced to lowercase letters and digits, to compare titles written differently."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _get(path: str, **params: str) -> Any:
    answer = http.session().get(f"{API}/{path}", params=params, timeout=15)
    answer.raise_for_status()
    found = answer.json()
    if "error" in found:
        raise ValueError(found["error"])
    return found


@lru_cache(maxsize=64)
def _genres(album_id: int) -> tuple[str, ...]:
    return tuple(g["name"] for g in _get(f"album/{album_id}").get("genres", {}).get("data", []))


def extra_tags(tags: Tags, duration: float | None) -> Tags:
    """Genre and ISRC of the same recording on Deezer: same title, same artist and same length, or nothing."""
    if not tags.title or not tags.artist:
        return Tags()
    artist = tags.artist.split(", ")[0]
    try:
        results = _get("search", q=f'artist:"{artist}" track:"{tags.title}"', limit="10")["data"]
        same = [
            r
            for r in results
            if plain(r["title"]) == plain(tags.title)
            and plain(r["artist"]["name"]) == plain(artist)
            and (duration is None or abs(r["duration"] - duration) <= 3)
        ]
        if not same:
            return Tags()
        # The same recording also lives on compilations: the release of the same album says it best.
        best = next((r for r in same if tags.album and plain(r["album"]["title"]) == plain(tags.album)), same[0])
        return Tags(genres=_genres(best["album"]["id"]) or None, isrc=_get(f"track/{best['id']}").get("isrc") or None)
    except Exception:  # pylint: disable=broad-exception-caught  # a missing genre must not fail the conversion
        log.warning("No Deezer details for %s - %s", artist, tags.title, exc_info=True)
        return Tags()
