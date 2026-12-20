"""ID3 tags of the MP3 files: the same ones, whatever site the track comes from."""

from dataclasses import dataclass, fields, replace
from pathlib import Path
from typing import Any

import requests
from mutagen.id3 import (
    APIC,
    ID3,
    TALB,
    TCOM,
    TCON,
    TDOR,
    TDRC,
    TEXT,
    TIT2,
    TPE1,
    TPE2,
    TPOS,
    TPUB,
    TRCK,
    TSRC,
    TXXX,
    UFID,
    ID3NoHeaderError,
)

from . import http


@dataclass(frozen=True)
class Tags:  # pylint: disable=too-many-instance-attributes  # one per ID3 tag
    """What is written in an MP3. Whatever is unknown stays `None`."""

    title: str | None = None
    artist: str | None = None
    album: str | None = None
    album_artist: str | None = None
    """Artist of the whole album: players group tracks by it, whoever is featured on each one."""
    track_number: int | None = None
    track_total: int | None = None
    disc_number: int | None = None
    disc_total: int | None = None
    date: str | None = None
    """Release date: "2013" or "2013-05-17"."""
    genres: tuple[str, ...] | None = None
    label: str | None = None
    isrc: str | None = None
    """International code of the recording."""
    composers: tuple[str, ...] | None = None
    lyricists: tuple[str, ...] | None = None
    original_date: str | None = None
    """First release of the recording, when this album is a reissue or a compilation."""
    musicbrainz_recording: str | None = None
    musicbrainz_artists: tuple[str, ...] | None = None
    musicbrainz_album: str | None = None
    musicbrainz_release_group: str | None = None
    cover_url: str | None = None

    def completed_by(self, other: "Tags") -> "Tags":
        """These tags, with the missing ones taken from `other`."""
        missing = {f.name: getattr(other, f.name) for f in fields(self) if getattr(self, f.name) is None}
        return replace(self, **missing)


def year_if_vague(date: str | None) -> str | None:
    """`date`, or its year alone when it is January 1: what sites put when they only know the year."""
    return date[:4] if date and date.endswith("-01-01") else date


def from_info(info: dict[str, Any]) -> Tags:
    """Tags found in the yt-dlp details of a track."""
    released = info.get("release_date")
    year = info.get("release_year")
    return Tags(
        album=info.get("album"),
        album_artist=", ".join(info.get("album_artists") or []) or info.get("album_artist"),
        track_number=info.get("track_number"),
        disc_number=info.get("disc_number"),
        date=year_if_vague(f"{released[:4]}-{released[4:6]}-{released[6:]}")
        if released
        else str(year)
        if year
        else None,
        genres=tuple(info.get("genres") or ([info["genre"]] if info.get("genre") else [])) or None,
    )


def _out_of(number: int | None, total: int | None) -> str | None:
    if number is None:
        return None
    return f"{number}/{total}" if total else str(number)


def write(mp3: Path, tags: Tags) -> None:
    """Writes `tags` into `mp3`. What yt-dlp wrote stays when nothing better is known, except the genre."""
    try:
        id3 = ID3(mp3)
    except ID3NoHeaderError:
        id3 = ID3()
    # Without a real genre, yt-dlp writes the category of the video: "Music" on every track.
    id3.delall("TCON")
    for frame, text in (
        (TIT2, tags.title),
        (TPE1, tags.artist),
        (TALB, tags.album),
        (TPE2, tags.album_artist),
        (TRCK, _out_of(tags.track_number, tags.track_total)),
        (TPOS, _out_of(tags.disc_number, tags.disc_total)),
        (TDRC, tags.date),
        (TCON, list(tags.genres or ())),
        (TPUB, tags.label),
        (TSRC, tags.isrc),
        (TCOM, list(tags.composers or ())),
        (TEXT, list(tags.lyricists or ())),
        (TDOR, tags.original_date),
    ):
        if text:
            id3.setall(frame.__name__, [frame(encoding=3, text=text)])
    # The names Picard uses, which music libraries read.
    for name, value in (
        ("MusicBrainz Artist Id", list(tags.musicbrainz_artists or ())),
        ("MusicBrainz Album Id", tags.musicbrainz_album),
        ("MusicBrainz Release Group Id", tags.musicbrainz_release_group),
    ):
        if value:
            id3.setall(f"TXXX:{name}", [TXXX(encoding=3, desc=name, text=value)])
    if tags.musicbrainz_recording:
        owner = "http://musicbrainz.org"
        id3.setall(f"UFID:{owner}", [UFID(owner=owner, data=tags.musicbrainz_recording.encode())])
    if tags.cover_url:
        try:
            cover = http.session().get(tags.cover_url, timeout=15)
            cover.raise_for_status()
        except requests.RequestException:
            pass  # keep the cover that is already embedded
        else:
            id3.setall("APIC", [APIC(encoding=3, mime="image/jpeg", type=3, desc="Cover", data=cover.content)])
    id3.save(mp3)
