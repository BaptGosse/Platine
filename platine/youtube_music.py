"""YouTube says which album a song comes from, but not its place in it: YouTube Music does."""

import logging
from functools import lru_cache
from typing import Any

from ytmusicapi import YTMusic

from . import http
from .tags import Tags

log = logging.getLogger("platine.youtube-music")


@lru_cache(maxsize=64)
def _album(album_id: str) -> dict[str, Any]:
    return YTMusic(requests_session=http.session()).get_album(album_id)


def album_tags(video_id: str) -> Tags:
    """Album of a song: number, artist, year and square cover. Empty when YouTube Music does not know."""
    try:
        playing: Any = YTMusic(requests_session=http.session()).get_watch_playlist(video_id, limit=1)
        song = playing["tracks"][0]
        if not song.get("album"):
            return Tags()
        album = _album(song["album"]["id"])
        title = song["title"].casefold()
        # An album lists the music video of a song when there is one: its title is then the only link.
        same = [t for t in album["tracks"] if t["videoId"] == video_id or t["title"].casefold() == title]
        return Tags(
            album=album["title"],
            album_artist=", ".join(a["name"] for a in album.get("artists") or []) or None,
            track_number=same[0]["trackNumber"] if same else None,
            track_total=album.get("trackCount"),
            date=album.get("year"),
            cover_url=album["thumbnails"][-1]["url"] if album.get("thumbnails") else None,
        )
    except Exception:  # pylint: disable=broad-exception-caught  # a missing number must not fail the conversion
        log.warning("No album details for %s", video_id, exc_info=True)
        return Tags()
