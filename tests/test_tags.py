from pathlib import Path

import pytest
import responses
from mutagen.id3 import ID3, TCON

from platine import http, tags
from platine.config import settings
from platine.tags import Tags

COVER = "https://i.scdn.co/image/discovery640"


@pytest.fixture
def mp3(tmp_path: Path) -> Path:
    path = tmp_path / "a.mp3"
    path.write_bytes(b"\xff\xfb\x90\x00" * 64)
    return path


def test_missing_tags_are_completed_and_known_ones_kept() -> None:
    assert Tags(album="A", track_number=1).completed_by(Tags(album="B", date="2001")) == Tags(
        album="A", track_number=1, date="2001"
    )


def test_from_info_prefers_the_release_to_the_upload() -> None:
    assert (
        tags.from_info({"release_date": "20130517", "release_year": 2013, "upload_date": "20260101"}).date
        == "2013-05-17"
    )
    assert tags.from_info({"release_year": 2013}).date == "2013"
    assert tags.from_info({"release_date": "19840101"}).date == "1984"  # only the year is known
    info = {"album_artists": ["A", "B"], "genres": ["House"], "track_number": 2, "upload_date": "20260101"}
    assert tags.from_info(info) == Tags(album_artist="A, B", genres=("House",), track_number=2)
    assert tags.from_info({"genre": "Ambient"}).genres == ("Ambient",)


@responses.activate
def test_write_replaces_what_ytdlp_wrote(mp3: Path) -> None:
    responses.get(COVER, body=b"\xff\xd8jpeg", content_type="image/jpeg")
    before = ID3()
    before.add(TCON(encoding=3, text="Music"))
    before.save(mp3)
    tags.write(
        mp3,
        Tags(
            title="Crescendolls", artist="Daft Punk", album="Discovery", album_artist="Daft Punk", track_number=6,
            track_total=14, disc_number=1, disc_total=1, date="2001", label="Virgin", cover_url=COVER,
            genres=("Electro", "Dance"), isrc="GBDUJ0000006", composers=("Thomas Bangalter",),
            lyricists=("Romanthony",), original_date="2001", musicbrainz_recording="rec-1",
            musicbrainz_artists=("artist-1", "artist-2"), musicbrainz_album="album-1",
            musicbrainz_release_group="group-1",
        ),
    )  # fmt: skip
    written = ID3(mp3)
    assert {k: str(written[k]) for k in ("TIT2", "TPE1", "TALB", "TPE2", "TRCK", "TPOS", "TDRC", "TPUB")} == {
        "TIT2": "Crescendolls", "TPE1": "Daft Punk", "TALB": "Discovery", "TPE2": "Daft Punk",
        "TRCK": "6/14", "TPOS": "1/1", "TDRC": "2001", "TPUB": "Virgin",
    }  # fmt: skip
    assert written["TCON"].text == ["Electro", "Dance"] and str(written["TSRC"]) == "GBDUJ0000006"
    assert (written["TCOM"].text, written["TEXT"].text, str(written["TDOR"])) == (
        ["Thomas Bangalter"],
        ["Romanthony"],
        "2001",
    )
    assert written["UFID:http://musicbrainz.org"].data == b"rec-1"
    assert written["TXXX:MusicBrainz Artist Id"].text == ["artist-1", "artist-2"]
    assert str(written["TXXX:MusicBrainz Album Id"]) == "album-1"
    assert str(written["TXXX:MusicBrainz Release Group Id"]) == "group-1"
    assert written.getall("APIC")[0].data == b"\xff\xd8jpeg"


@responses.activate
def test_write_goes_on_when_the_cover_cannot_be_downloaded(mp3: Path) -> None:
    responses.get(COVER, status=404)
    tags.write(mp3, Tags(title="One More Time", track_number=1, cover_url=COVER))
    written = ID3(mp3)
    assert (str(written["TIT2"]), str(written["TRCK"])) == ("One More Time", "1")
    assert not written.getall("APIC") and "TALB" not in written and "TCON" not in written


def test_http_session_retries_and_uses_the_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    assert not http.session().proxies
    monkeypatch.setattr(settings, "proxy", "http://proxy:3128")
    session = http.session()
    assert session.proxies["https"] == "http://proxy:3128"
    retries = session.get_adapter("https://music.youtube.com").max_retries  # type: ignore[attr-defined]
    assert retries.total == 3 and 429 in retries.status_forcelist
