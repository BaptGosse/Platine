"""MusicBrainz, the open encyclopedia of music. From the ISRC of a recording: its writers, its first
release, and the identifiers that music libraries (Jellyfin, Navidrome, Plex...) recognize it by."""

import logging
import threading
import time
from importlib.metadata import PackageNotFoundError, version
from typing import Any

from . import http
from .deezer import plain
from .tags import Tags, year_if_vague

API = "https://musicbrainz.org/ws/2"
SPACING = 1.1
"""Seconds between two requests: MusicBrainz answers 503 beyond one per second."""
DETAILS = "artist-credits+releases+release-groups+work-rels+work-level-rels+artist-rels"
WRITERS = {"composer": "composers", "lyricist": "lyricists", "writer": "both"}

log = logging.getLogger("platine.musicbrainz")
_lock = threading.Lock()
_last = [0.0]


def _agent() -> str:
    """MusicBrainz asks every client to say who it is."""
    try:
        number = version("platine")
    except PackageNotFoundError:  # pragma: no cover  # run from the sources without being installed
        number = "dev"
    return f"Platine/{number} ( https://github.com/BaptGosse/Platine )"


def _get(path: str, **params: str) -> Any:
    """One request at a time, whatever the number of conversions running in parallel."""
    with _lock:
        time.sleep(max(0.0, _last[0] + SPACING - time.monotonic()))
        try:
            answer = http.session().get(
                f"{API}/{path}", params={"fmt": "json", **params}, headers={"User-Agent": _agent()}, timeout=20
            )
        finally:
            _last[0] = time.monotonic()
    answer.raise_for_status()
    return answer.json()


def _name(text: str) -> str:
    return text.replace("\u2010", "-")  # MusicBrainz writes hyphens with the Unicode one


def _writers(recording: dict[str, Any]) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {"composers": [], "lyricists": []}
    for link in recording.get("relations", []):
        for credit in (link.get("work") or {}).get("relations", []):
            role, artist = WRITERS.get(credit.get("type", "")), (credit.get("artist") or {}).get("name")
            for kind in ("composers", "lyricists") if role == "both" else (role,) if role else ():
                if artist and _name(artist) not in found[kind]:
                    found[kind].append(_name(artist))
    return found


def extra_tags(tags: Tags, duration: float | None) -> Tags:
    """Writers, first release and MusicBrainz identifiers of the recording that has this ISRC."""
    if not tags.isrc:
        return Tags()
    try:
        recordings = _get(f"isrc/{tags.isrc}")["recordings"]
        if duration is not None:
            recordings = [r for r in recordings if not r.get("length") or abs(r["length"] / 1000 - duration) <= 3]
        if not recordings:
            return Tags()
        recording = _get(f"recording/{recordings[0]['id']}", inc=DETAILS)
        writers = _writers(recording)
        same = [r for r in recording.get("releases", []) if tags.album and plain(r["title"]) == plain(tags.album)]
        groups = {r["release-group"]["id"] for r in same if r.get("release-group")}
        return Tags(
            composers=tuple(writers["composers"]) or None,
            lyricists=tuple(writers["lyricists"]) or None,
            original_date=year_if_vague(recording.get("first-release-date")),
            musicbrainz_recording=recording["id"],
            musicbrainz_artists=tuple(c["artist"]["id"] for c in recording.get("artist-credit", [])) or None,
            # Only when there is no doubt: an album often exists in several editions.
            musicbrainz_album=same[0]["id"] if len(same) == 1 else None,
            musicbrainz_release_group=groups.pop() if len(groups) == 1 else None,
        )
    except Exception:  # pylint: disable=broad-exception-caught  # MusicBrainz is often busy: go on without it
        log.warning("No MusicBrainz details for %s", tags.isrc, exc_info=True)
        return Tags()
