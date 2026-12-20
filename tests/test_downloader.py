import threading
from pathlib import Path
from typing import Any

import pytest
from mutagen.id3 import ID3
from yt_dlp.utils import DownloadError

from platine import downloader, ytdlp
from platine.config import settings
from platine.downloader import Cancelled, _filename, download_mp3
from platine.errors import UserError
from platine.models import Track
from platine.spotify import SpotifyTrack
from platine.tags import Tags
from tests.conftest import FakeYoutubeDL, video_info


@pytest.mark.parametrize(
    ("title", "artist", "expected"),
    [
        ("Never Gonna Give You Up", "Rick Astley", "Rick Astley - Never Gonna Give You Up.mp3"),
        ("Rick Astley - Never Gonna Give You Up", "Rick Astley", "Rick Astley - Never Gonna Give You Up.mp3"),
        ("Title", None, "Title.mp3"),
        (None, None, "audio.mp3"),
        ("AC/DC: Back in Black?", None, "AC⧸DC： Back in Black？.mp3"),
    ],
)
def test_filename(title: str | None, artist: str | None, expected: str) -> None:
    assert _filename(title, artist) == expected


def youtube_track(**overrides: Any) -> Track:
    return Track(url="https://www.youtube.com/watch?v=dQw4w9WgXcQ", source="YouTube", **overrides)


def test_download_reuses_resolved_info_and_reports_each_stage(fake_ydl: type[FakeYoutubeDL], tmp_path: Path) -> None:
    stages: list[tuple[str, float | None]] = []
    metas: list[dict[str, Any]] = []
    track = youtube_track(info=video_info())

    mp3 = download_mp3(
        track, tmp_path / "job",
        on_progress=lambda stage, fraction=None, *_: stages.append((stage, fraction)),
        on_meta=metas.append,
    )  # fmt: skip

    assert mp3 == tmp_path / "job" / "Rick Astley - Never Gonna Give You Up (Official Video).mp3"
    assert mp3.exists()
    assert fake_ydl.instances[0].extracted == []  # no second extraction
    assert stages == [("downloading", 0.4), ("downloading", None), ("converting", None)]
    assert metas[0]["artist"] == "Rick Astley"


def test_download_without_callbacks_extracts_then_downloads(fake_ydl: type[FakeYoutubeDL], tmp_path: Path) -> None:
    fake_ydl.results = [video_info()]
    mp3 = download_mp3(youtube_track(), tmp_path)
    assert fake_ydl.instances[0].extracted == ["https://www.youtube.com/watch?v=dQw4w9WgXcQ"]
    assert mp3.exists()


def test_download_unwraps_a_playlist_result(fake_ydl: type[FakeYoutubeDL], tmp_path: Path) -> None:
    fake_ydl.wrap_in_playlist = True
    mp3 = download_mp3(youtube_track(info=video_info()), tmp_path)
    assert mp3.name == "Rick Astley - Never Gonna Give You Up (Official Video).mp3"


def test_download_asks_ffmpeg_for_320_kbps_mp3_with_tags_and_cover(
    fake_ydl: type[FakeYoutubeDL], tmp_path: Path
) -> None:
    fake_ydl.results = [video_info()]
    download_mp3(youtube_track(), tmp_path)
    opts = fake_ydl.instances[-1].opts
    extract = next(pp for pp in opts["postprocessors"] if pp["key"] == "FFmpegExtractAudio")
    assert (extract["preferredcodec"], extract["preferredquality"]) == ("mp3", "320")
    assert {pp["key"] for pp in opts["postprocessors"]} >= {"FFmpegMetadata", "EmbedThumbnail"}
    assert opts["format"] == "bestaudio/best"
    assert opts["writethumbnail"] is True


def test_download_rejects_live_streams(fake_ydl: type[FakeYoutubeDL], tmp_path: Path) -> None:
    fake_ydl.results = [video_info(is_live=True)]
    with pytest.raises(UserError) as caught:
        download_mp3(youtube_track(), tmp_path)
    assert caught.value.code == "live_not_supported"


def test_download_stops_when_cancelled(fake_ydl: type[FakeYoutubeDL], tmp_path: Path) -> None:
    cancel = threading.Event()
    cancel.set()
    with pytest.raises(Cancelled):
        download_mp3(youtube_track(info=video_info()), tmp_path, cancel=cancel)


def test_download_keeps_going_while_not_cancelled(fake_ydl: type[FakeYoutubeDL], tmp_path: Path) -> None:
    assert download_mp3(youtube_track(info=video_info()), tmp_path, cancel=threading.Event()).exists()


def test_cookies_file_only_serves_what_youtube_refuses(
    fake_ydl: type[FakeYoutubeDL], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cookies = tmp_path / "cookies.txt"
    cookies.write_text("# Netscape HTTP Cookie File\n")
    monkeypatch.setattr(settings, "cookies_file", cookies)
    monkeypatch.setattr(settings, "proxy", "http://proxy:3128")
    fake_ydl.results = [DownloadError("Sign in to confirm you're not a bot"), video_info()]
    download_mp3(youtube_track(), tmp_path / "job")
    copy = str(tmp_path / "job" / "cookies.txt")  # a copy: yt-dlp rewrites the file it is given
    assert [ydl.opts.get("cookiefile") for ydl in fake_ydl.instances] == [None, copy, copy]
    assert {ydl.opts["proxy"] for ydl in fake_ydl.instances} == {"http://proxy:3128"}


def test_spotify_track_is_matched_on_youtube_music_and_tagged_from_spotify(
    fake_ydl: type[FakeYoutubeDL], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    meta = SpotifyTrack(
        id="t1", title="One More Time", artists=["Daft Punk"], album="Discovery", duration=320.4,
        tags=Tags(title="One More Time", artist="Daft Punk", album="Discovery", track_number=1, track_total=14),
    )  # fmt: skip
    asked: list[bool] = []
    monkeypatch.setattr(downloader.spotify, "track_meta", lambda _id, album_known: asked.append(album_known) or meta)
    monkeypatch.setattr(downloader.spotify, "find_on_youtube_music", lambda m: "https://music.youtube.com/watch?v=yt")
    fake_ydl.results = [video_info(id="yt", title="One More Time (Remastered)", uploader="Daft Punk - Topic")]
    metas: list[dict[str, Any]] = []
    stages: list[str] = []

    track = Track(url="https://open.spotify.com/track/t1", source="Spotify", spotify_id="t1")
    mp3 = download_mp3(track, tmp_path, on_meta=metas.append, on_progress=lambda stage, *_: stages.append(stage))

    assert fake_ydl.instances[0].extracted == ["https://music.youtube.com/watch?v=yt"]
    assert mp3.name == "Daft Punk - One More Time.mp3"  # named after Spotify, not YouTube
    assert (str(ID3(mp3)["TIT2"]), str(ID3(mp3)["TRCK"])) == ("One More Time", "1/14")
    assert asked == [False]
    assert not metas  # Spotify details win
    assert stages[0] == "matching"


def test_album_tracks_keep_their_place_in_the_tags_only(fake_ydl: type[FakeYoutubeDL], tmp_path: Path) -> None:
    place = Tags(album="Discovery", track_number=3, disc_number=2, disc_total=2)
    track = youtube_track(info=video_info(title="Horizon", uploader="Daft Punk"), tags=place)
    mp3 = download_mp3(track, tmp_path)
    assert mp3.name == "Daft Punk - Horizon.mp3"
    assert (str(ID3(mp3)["TRCK"]), str(ID3(mp3)["TPOS"])) == ("3", "2/2")


def test_songs_get_their_number_from_youtube_music(
    fake_ydl: type[FakeYoutubeDL], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = Tags(album="Other name", album_artist="Various Artists", track_number=2, track_total=16, date="2015")
    monkeypatch.setattr(downloader.youtube_music, "album_tags", lambda video_id: found)
    monkeypatch.setattr(downloader.deezer, "extra_tags", lambda tags, duration: Tags(genres=("Dance",), date="1999"))
    monkeypatch.setattr(downloader.musicbrainz, "extra_tags", lambda tags, duration: Tags(composers=("Alex Skrindo",)))
    song = video_info(extractor_key="Youtube", track="Jumbo", album="NCS", release_date="20151223")
    mp3 = download_mp3(youtube_track(info=song, tags=Tags(track_number=9)), tmp_path)
    tags = ID3(mp3)
    assert mp3.name == "Rick Astley - Jumbo.mp3"
    assert [str(tags[k]) for k in ("TALB", "TPE2", "TRCK", "TDRC")] == ["NCS", "Various Artists", "2/16", "2015-12-23"]
    assert tags["TCON"].text == ["Dance"] and tags["TCOM"].text == ["Alex Skrindo"]


def test_browser_session_only_serves_what_youtube_refuses(
    fake_ydl: type[FakeYoutubeDL], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "cookies_browser", "firefox")
    monkeypatch.setattr(ytdlp, "export_session", lambda browser, target: 1)
    fake_ydl.results = [video_info()]
    download_mp3(youtube_track(), tmp_path / "public")
    assert not any("cookiefile" in ydl.opts for ydl in fake_ydl.instances)

    fake_ydl.instances.clear()
    fake_ydl.results = [DownloadError("Private video"), video_info()]
    download_mp3(youtube_track(), tmp_path / "private")
    session = str(tmp_path / "private" / "session.txt")
    assert [ydl.opts.get("cookiefile") for ydl in fake_ydl.instances] == [None, session, session]
