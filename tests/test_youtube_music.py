from typing import Any, ClassVar

import pytest

from platine import youtube_music
from platine.tags import Tags

ALBUM = {
    "title": "NCS: The Best of 2015",
    "year": "2015",
    "artists": [{"name": "Various Artists"}],
    "trackCount": 16,
    "thumbnails": [{"url": "small"}, {"url": "large"}],
    "tracks": [
        {"videoId": "a", "title": "Invincible", "trackNumber": 1},
        {"videoId": "clip", "title": "Jumbo", "trackNumber": 2},
    ],
}


class FakeYTMusic:
    song: ClassVar[dict[str, Any]] = {"title": "Jumbo", "album": {"id": "MPREb_1"}}
    album: ClassVar[dict[str, Any]] = ALBUM
    albums_read: ClassVar[list[str]] = []

    def __init__(self, requests_session: object) -> None:
        pass

    def get_watch_playlist(self, video_id: str, limit: int) -> dict[str, Any]:
        return {"tracks": [self.song]}

    def get_album(self, album_id: str) -> dict[str, Any]:
        self.albums_read.append(album_id)
        return self.album


@pytest.fixture(autouse=True)
def ytmusic(monkeypatch: pytest.MonkeyPatch) -> type[FakeYTMusic]:
    FakeYTMusic.albums_read = []
    monkeypatch.setattr(youtube_music, "YTMusic", FakeYTMusic)
    return FakeYTMusic


def test_song_is_found_in_its_album_even_listed_as_a_music_video(ytmusic: type[FakeYTMusic]) -> None:
    expected = Tags(
        album="NCS: The Best of 2015", album_artist="Various Artists", track_number=2, track_total=16,
        date="2015", cover_url="large",
    )  # fmt: skip
    assert youtube_music.album_tags("song") == expected
    assert youtube_music.album_tags("song") == expected
    assert ytmusic.albums_read == ["MPREb_1"]  # read once for all its tracks


def test_unknown_place_leaves_the_number_empty(ytmusic: type[FakeYTMusic], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ytmusic, "album", {"title": "Other", "tracks": []})
    assert youtube_music.album_tags("song") == Tags(album="Other")


def test_videos_without_album_have_no_album_tags(ytmusic: type[FakeYTMusic], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ytmusic, "song", {"title": "Me at the zoo", "album": None})
    assert youtube_music.album_tags("video") == Tags()


def test_a_failure_does_not_stop_the_conversion(ytmusic: type[FakeYTMusic], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ytmusic, "song", {})
    monkeypatch.setattr(ytmusic, "get_watch_playlist", lambda *_args, **_kwargs: {})
    assert youtube_music.album_tags("song") == Tags()
