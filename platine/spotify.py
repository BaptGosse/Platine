"""Spotify protects its audio with DRM: read the track details on Spotify, then download
the same track from YouTube Music and write the Spotify tags into it."""

import contextlib
import re
import unicodedata
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from typing import Any

import requests
from spotify_scraper import NotFoundError, SpotifyClient, SpotifyScraperError
from ytmusicapi import YTMusic

from . import http
from .config import settings
from .errors import UserError
from .models import Resolved, Track
from .tags import Tags, year_if_vague

SPOTIFY_LINK = re.compile(
    r"(?:https?://open\.spotify\.com/(?:intl-[\w-]+/)?|spotify:)(?P<kind>[a-z]+)[/:](?P<id>[A-Za-z0-9]+)"
)
MIN_MATCH_SCORE = 45
SPOTIFY_UNAVAILABLE = "Spotify did not respond properly. Try again in a moment."


@dataclass
class SpotifyTrack:
    """Spotify details used to find the track elsewhere and to tag the MP3."""

    id: str
    title: str
    artists: list[str]
    album: str | None
    duration: float
    tags: Tags


def is_spotify(url: str) -> bool:
    """Whether `url` is a Spotify link or URI."""
    return SPOTIFY_LINK.match(url.strip()) is not None


def _client() -> SpotifyClient:
    # spotifyscraper already retries network errors on its own (4 attempts, growing delay).
    return SpotifyClient(proxy=settings.proxy)


def _largest_image(images: Iterable[Any] | None) -> str | None:
    images = [i for i in images or () if i.url]
    return max(images, key=lambda i: i.width or 0).url if images else None


def _date(released: Any) -> str | None:
    """Release date. Spotify puts January 1 when it only knows the year: then the year alone."""
    return year_if_vague(released.date().isoformat()) if released else None


def _names(artists: Iterable[Any]) -> str:
    return ", ".join(a if isinstance(a, str) else a.name for a in artists)


def _places(album: Any) -> list[Tags]:
    """Tags shared by an album, with the place of each of its tracks.

    Spotify numbers the tracks of each disc from 1 without saying which disc it is: a number that
    does not go up starts the next disc.
    """
    places: list[tuple[int, int]] = []
    disc, previous = 1, 0
    for t in album.tracks:
        number = t.track_number or previous + 1
        if number <= previous:
            disc += 1
        places.append((disc, number))
        previous = number
    sizes = Counter(disc for disc, _ in places)
    return [
        Tags(
            album=album.name,
            album_artist=_names(album.artists) or None,
            track_number=number,
            track_total=sizes[disc],
            disc_number=disc,
            disc_total=len(sizes),
            date=_date(album.release_date),
            label=album.label,
            cover_url=_largest_image(album.images),
        )
        for disc, number in places
    ]


@lru_cache(maxsize=64)
def _album_places(album_id: str) -> dict[str, Tags]:
    """Place of each track of an album, by track id."""
    with _client() as client:
        album = client.get_album(album_id)
    return {t.id: place for t, place in zip(album.tracks, _places(album), strict=True)}


def _track(t: Any, *, album: str | None = None, cover: str | None = None) -> Track:
    return Track(
        url=f"https://open.spotify.com/track/{t.id}",
        source="Spotify",
        title=t.name,
        artist=_names(t.artists),
        album=album or (t.album.name if t.album else None),
        duration=t.duration_ms / 1000 if t.duration_ms else None,
        thumbnail=cover or _largest_image(t.images or (t.album.images if t.album else ())),
        spotify_id=t.id,
    )


def resolve(url: str) -> Resolved:
    """Tracks of a Spotify track, album or playlist link."""
    match = SPOTIFY_LINK.match(url.strip())
    kind = match["kind"] if match else None
    try:
        with _client() as client:
            if kind == "track":
                return Resolved([_track(client.get_track(url))])
            if kind == "album":
                album = client.get_album(url)
                cover = _largest_image(album.images)
                tracks = []
                for t, place in zip(album.tracks, _places(album), strict=True):
                    if t.id:
                        track = _track(t, album=album.name, cover=cover)
                        track.tags = place
                        tracks.append(track)
                return Resolved(tracks[: settings.max_playlist_items], playlist=album.name)
            if kind == "playlist":
                playlist = client.get_playlist(url, max_tracks=settings.max_playlist_items)
                tracks = [_track(item.track) for item in playlist.tracks if item.track and item.track.id]
                return Resolved(tracks, playlist=playlist.name)
    except NotFoundError as exc:
        raise UserError(
            "spotify_not_found", "This Spotify content was not found: is the link private or deleted?"
        ) from exc
    except SpotifyScraperError as exc:
        raise UserError("spotify_unavailable", SPOTIFY_UNAVAILABLE) from exc
    raise UserError("spotify_unsupported", "Only Spotify tracks, albums and playlists are supported.")


def track_meta(spotify_id: str, *, album_known: bool = False) -> SpotifyTrack:
    """Full Spotify details of a track. Its place in the album is looked up unless `album_known`."""
    try:
        with _client() as client:
            t = client.get_track(spotify_id)
    except SpotifyScraperError as exc:
        raise UserError("spotify_unavailable", SPOTIFY_UNAVAILABLE) from exc
    tags = Tags(
        title=t.name,
        artist=_names(t.artists),
        album=t.album.name if t.album else None,
        date=_date(t.release_date),
        cover_url=_largest_image(t.images or (t.album.images if t.album else ())),
    )
    if t.album and not album_known:
        with contextlib.suppress(SpotifyScraperError):  # the number alone is below
            tags = tags.completed_by(_album_places(t.album.id).get(t.id, Tags()))
    return SpotifyTrack(
        id=t.id,
        title=t.name,
        artists=[a.name for a in t.artists],
        album=tags.album,
        duration=t.duration_ms / 1000,
        tags=tags.completed_by(Tags(track_number=t.track_number)),
    )


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _score(result: dict[str, Any], meta: SpotifyTrack) -> float:
    """Scores a YouTube Music result: title, artist, duration and album must match."""
    score = 40 * SequenceMatcher(None, _normalize(result.get("title") or ""), _normalize(meta.title)).ratio()
    wanted = {_normalize(a) for a in meta.artists}
    if wanted & {_normalize(a["name"]) for a in result.get("artists") or []}:
        score += 30
    if result.get("duration_seconds"):
        gap = abs(result["duration_seconds"] - meta.duration)
        score += 20 if gap <= 3 else 8 if gap <= 10 else -25 if gap > 30 else 0
    album = (result.get("album") or {}).get("name")
    if album and meta.album and _normalize(album) == _normalize(meta.album):
        score += 10
    return score


def find_on_youtube_music(meta: SpotifyTrack) -> str:
    """YouTube Music link of the recording that best matches `meta`."""
    ytmusic = YTMusic(requests_session=http.session())
    query = f"{meta.artists[0] if meta.artists else ''} {meta.title}"
    try:
        # "songs" are the official audio releases; fall back to videos when none fits.
        for search_filter in ("songs", "videos"):
            results = [r for r in ytmusic.search(query, filter=search_filter, limit=10) if r.get("videoId")]
            best = max(results, key=lambda r: _score(r, meta), default=None)
            if best and _score(best, meta) >= MIN_MATCH_SCORE:
                return f"https://music.youtube.com/watch?v={best['videoId']}"
    except requests.RequestException as exc:
        raise UserError("ytm_unavailable", "YouTube Music did not respond. Try again in a moment.") from exc
    raise UserError("ytm_no_match", "Track not found on YouTube Music.")
