from typing import Any

import pytest
import responses

from platine import deezer
from platine.tags import Tags

SONG = Tags(title="Horizon Ouverture", artist="Daft Punk, Pharrell Williams", album="Random Access Memories")


def result(track_id: int, title: str, seconds: int, **where: str) -> dict[str, Any]:
    """A search result; `where` changes the artist or the album, Daft Punk and Random Access Memories by default."""
    artist, album = where.get("artist", "Daft Punk"), where.get("album", "Random Access Memories")
    album_id = 2 if album == "Random Access Memories" else 1
    return {
        "id": track_id,
        "title": title,
        "duration": seconds,
        "artist": {"name": artist},
        "album": {"id": album_id, "title": album},
    }


@pytest.fixture(autouse=True)
def api(monkeypatch: pytest.MonkeyPatch) -> Any:
    monkeypatch.undo()  # the real lookup, against a faked API
    deezer._genres.cache_clear()
    with responses.RequestsMock(assert_all_requests_are_fired=False) as mock:
        mock.get(f"{deezer.API}/album/2", json={"genres": {"data": [{"name": "Electro"}, {"name": "Dance"}]}})
        mock.get(f"{deezer.API}/track/20", json={"isrc": "GBDUW2300010"})
        yield mock


def test_the_same_recording_of_the_same_album_wins(api: Any) -> None:
    api.get(f"{deezer.API}/search", json={"data": [
        result(10, "Horizon Ouverture", 127, album="Compilation"),
        result(30, "Sky", 127, artist="Alex Skrindo"),
        result(31, "Horizon Ouverture", 200),
        result(20, "Horizon Ouverture", 128),
    ]})  # fmt: skip
    assert deezer.extra_tags(SONG, 127.4) == Tags(genres=("Electro", "Dance"), isrc="GBDUW2300010")


def test_another_song_gives_nothing(api: Any) -> None:
    api.get(f"{deezer.API}/search", json={"data": [result(30, "Sky", 203, artist="Alex Skrindo", album="EDC")]})
    assert deezer.extra_tags(Tags(title="Jumbo", artist="Alex Skrindo"), 205) == Tags()


def test_without_title_or_artist_nothing_is_asked() -> None:
    assert deezer.extra_tags(Tags(title="Jumbo"), None) == Tags()


def test_errors_of_the_api_do_not_stop_the_conversion(api: Any) -> None:
    api.get(f"{deezer.API}/search", json={"error": {"type": "Exception", "message": "Quota limit exceeded"}})
    assert deezer.extra_tags(SONG, None) == Tags()
