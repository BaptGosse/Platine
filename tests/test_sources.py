import pytest
from yt_dlp.utils import DownloadError

from platine import errors, sources, ytdlp
from platine.config import settings
from platine.errors import UserError
from platine.models import Resolved, Track
from tests.conftest import FakeYoutubeDL, video_info


@pytest.mark.parametrize(
    ("url", "name"),
    [
        ("https://www.youtube.com/watch?v=x", "YouTube"),
        ("https://m.youtube.com/watch?v=x", "YouTube"),
        ("https://youtu.be/x", "YouTube"),
        ("https://music.youtube.com/watch?v=x", "YouTube Music"),
        ("https://soundcloud.com/elektronomia/elektronomia-sky-high", "SoundCloud"),
        ("https://artist.bandcamp.com/album/x", "Bandcamp"),
        ("https://www.radiofrance.fr/emission", "radiofrance.fr"),
        ("file:///etc/passwd", "Link"),
    ],
)
def test_site_name(url: str, name: str) -> None:
    assert sources.site_name(url) == name


def test_describe_prefers_music_metadata_and_strips_topic_channels() -> None:
    info = {"title": "One More Time (Official Audio)", "track": "One More Time", "uploader": "Daft Punk - Topic"}
    assert sources.describe(info)["title"] == "One More Time"
    assert sources.describe(info)["artist"] == "Daft Punk"
    assert sources.describe({"artists": ["A", "B"], "title": "t"})["artist"] == "A, B"
    assert sources.describe({"title": "t"})["artist"] is None


def test_describe_takes_the_last_listed_thumbnail() -> None:
    info = {"thumbnails": [{"url": "small.jpg"}, {"url": "big.jpg"}, {"id": "no-url"}]}
    assert sources.describe(info)["thumbnail"] == "big.jpg"
    assert sources.describe({})["thumbnail"] is None


def test_resolve_single_video_keeps_the_extraction(fake_ydl: type[FakeYoutubeDL]) -> None:
    fake_ydl.results = [video_info()]
    resolved = sources.resolve("  https://www.youtube.com/watch?v=dQw4w9WgXcQ  ")
    [track] = resolved.tracks
    assert resolved.playlist is None
    assert track.source == "YouTube"
    assert track.artist == "Rick Astley"
    assert track.info is not None and track.info["id"] == "dQw4w9WgXcQ"
    assert fake_ydl.instances[0].opts["noplaylist"] is True


def test_resolve_follows_redirections(fake_ydl: type[FakeYoutubeDL]) -> None:
    fake_ydl.results = [{"_type": "url", "url": "https://youtu.be/dQw4w9WgXcQ"}, video_info()]
    resolved = sources.resolve("https://blog.example/article-with-a-video")
    assert fake_ydl.instances[0].extracted[1] == "https://youtu.be/dQw4w9WgXcQ"
    assert resolved.tracks[0].title == video_info()["title"]


def test_resolve_stops_following_endless_redirections(fake_ydl: type[FakeYoutubeDL]) -> None:
    fake_ydl.results = [{"_type": "url_transparent", "url": f"https://example.com/{n}"} for n in range(4)]
    [track] = sources.resolve("https://example.com/start").tracks
    assert len(fake_ydl.instances[0].extracted) == 4
    assert track.url == "https://example.com/start"


def test_resolve_playlist_splits_into_tracks_and_respects_the_limit(
    fake_ydl: type[FakeYoutubeDL], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "max_playlist_items", 2)
    entries = [
        {"_type": "url", "url": f"https://www.youtube.com/watch?v={i}", "title": f"Track {i}", "duration": 60}
        for i in range(5)
    ]
    fake_ydl.results = [
        {"_type": "playlist", "title": "My playlist", "entries": iter([None, {"title": "no url"}, *entries])}
    ]
    resolved = sources.resolve("https://music.youtube.com/playlist?list=PL1")
    assert resolved.playlist == "My playlist"
    assert [t.title for t in resolved.tracks] == ["Track 0"]
    assert all(t.source == "YouTube Music" and t.info is None for t in resolved.tracks)


def test_untitled_playlist_gets_a_default_name(fake_ydl: type[FakeYoutubeDL]) -> None:
    fake_ydl.results = [{"_type": "multi_video", "entries": [{"webpage_url": "https://vimeo.com/1"}]}]
    resolved = sources.resolve("https://vimeo.com/showcase/1")
    assert resolved.playlist == "Playlist"
    assert resolved.tracks[0].url == "https://vimeo.com/1"


def test_resolve_rejects_live_streams(fake_ydl: type[FakeYoutubeDL]) -> None:
    fake_ydl.results = [video_info(is_live=True)]
    with pytest.raises(UserError, match="Live streams") as caught:
        sources.resolve("https://www.youtube.com/watch?v=live")
    assert caught.value.code == "live_not_supported"


def test_resolve_rejects_text_that_is_not_a_link() -> None:
    with pytest.raises(UserError) as caught:
        sources.resolve("never gonna give you up")
    assert caught.value.code == "not_a_link"


def test_resolve_hands_spotify_links_to_the_spotify_module(monkeypatch: pytest.MonkeyPatch) -> None:
    expected = Resolved([Track(url="https://open.spotify.com/track/x", source="Spotify")])
    monkeypatch.setattr(sources.spotify, "resolve", lambda url: expected)
    assert sources.resolve("https://open.spotify.com/track/x") is expected
    assert sources.resolve("spotify:track:x") is expected


@pytest.mark.parametrize(
    ("details", "total"),
    [
        ({"id": "OLAK5uy_x", "title": "Album - Discovery", "playlist_count": 14}, 14),
        ({"extractor_key": "BandcampAlbum", "title": "Discovery"}, 2),
        ({"album_type": "ep", "title": "Discovery"}, 2),
    ],
)
def test_resolve_album_numbers_its_tracks(
    fake_ydl: type[FakeYoutubeDL], details: dict[str, object], total: int
) -> None:
    entries = [{"url": f"https://example.com/{n}", "title": f"Track {n}"} for n in (1, 2)]
    fake_ydl.results = [{"_type": "playlist", "album_artist": "Daft Punk", "entries": entries, **details}]
    resolved = sources.resolve("https://example.com/album")
    assert resolved.playlist == "Discovery"
    assert all(t.tags.album_artist == "Daft Punk" for t in resolved.tracks)
    assert [(t.tags.track_number, t.tags.track_total) for t in resolved.tracks] == [(1, total), (2, total)]


def test_total_is_unknown_when_the_limit_cuts_the_album(
    fake_ydl: type[FakeYoutubeDL], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "max_playlist_items", 1)
    entries = [{"url": f"https://example.com/{n}"} for n in (1, 2)]
    fake_ydl.results = [{"_type": "playlist", "album_type": "album", "entries": entries}]
    assert sources.resolve("https://example.com/album").tracks[0].tags.track_total is None


def test_private_playlist_needs_the_browser_session(
    fake_ydl: type[FakeYoutubeDL], monkeypatch: pytest.MonkeyPatch
) -> None:
    refusal = DownloadError("ERROR: [youtube:tab] LL: YouTube said: The playlist does not exist.")
    liked = "https://www.youtube.com/playlist?list=LL"
    fake_ydl.results = [refusal]
    with pytest.raises(DownloadError) as caught:
        sources.resolve(liked)
    assert errors.explain(caught.value).code == "playlist_private"

    monkeypatch.setattr(settings, "cookies_browser", "zen")
    monkeypatch.setattr(ytdlp, "export_session", lambda browser, target: 1)
    entries = [{"url": "https://www.youtube.com/watch?v=1", "title": "Liked"}]
    fake_ydl.results = [refusal, {"_type": "playlist", "id": "LL", "title": "Liked videos", "entries": entries}]
    resolved = sources.resolve(liked)
    assert [(t.title, t.tags.track_number) for t in resolved.tracks] == [("Liked", None)]
    anonymous, signed_in = fake_ydl.instances[-2:]
    assert anonymous.opts["logger"].muted and not signed_in.opts["logger"].muted


def test_details_read_with_the_session_are_not_reused(
    fake_ydl: type[FakeYoutubeDL], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "cookies_browser", "zen")
    monkeypatch.setattr(ytdlp, "export_session", lambda browser, target: 1)
    fake_ydl.results = [DownloadError("Private video"), video_info()]
    assert sources.resolve("https://www.youtube.com/watch?v=dQw4w9WgXcQ").tracks[0].info is None
