from typing import Any

import pytest
import responses

from platine import musicbrainz
from platine.tags import Tags

SONG = Tags(title="Horizon Ouverture", album="Random Access Memories (10th Anniversary Edition)", isrc="GBDUW2300010")
RECORDING = {
    "id": "rec-1",
    "first-release-date": "2023-05-12",
    "artist-credit": [{"artist": {"id": "daft-punk"}}],
    "relations": [
        {"target-type": "url"},
        {
            "work": {
                "relations": [
                    {"type": "writer", "artist": {"name": "Guy\u2010Manuel de Homem\u2010Christo"}},
                    {"type": "composer", "artist": {"name": "Thomas Bangalter"}},
                    {"type": "writer", "artist": {"name": "Thomas Bangalter"}},
                    {"type": "lyricist", "artist": {"name": "Paul Williams"}},
                    {"type": "arranger", "artist": {"name": "Not a writer"}},
                    {"type": "publisher", "label": {"name": "Imagem"}},
                ]
            }
        },
    ],
    "releases": [
        {
            "id": "edition-1",
            "title": "Random Access Memories (10th Anniversary Edition)",
            "release-group": {"id": "group-1"},
        },
        {"id": "other", "title": "Discovery", "release-group": {"id": "group-2"}},
    ],
}


@pytest.fixture(autouse=True)
def api(monkeypatch: pytest.MonkeyPatch) -> Any:
    monkeypatch.undo()  # the real lookup, against a faked API
    monkeypatch.setattr(musicbrainz, "SPACING", 0)
    with responses.RequestsMock(assert_all_requests_are_fired=False) as mock:
        mock.get(
            f"{musicbrainz.API}/isrc/GBDUW2300010",
            json={"recordings": [{"id": "too-long", "length": 400000}, {"id": "rec-1", "length": 128000}]},
        )
        mock.get(f"{musicbrainz.API}/recording/rec-1", json=RECORDING)
        yield mock


def test_the_recording_of_this_isrc_brings_its_writers_and_identifiers(api: Any) -> None:
    assert musicbrainz.extra_tags(SONG, 127.6) == Tags(
        composers=("Guy-Manuel de Homem-Christo", "Thomas Bangalter"),
        lyricists=("Guy-Manuel de Homem-Christo", "Thomas Bangalter", "Paul Williams"),
        original_date="2023-05-12",
        musicbrainz_recording="rec-1",
        musicbrainz_artists=("daft-punk",),
        musicbrainz_album="edition-1",
        musicbrainz_release_group="group-1",
    )
    assert "Platine/" in api.calls[0].request.headers["User-Agent"]
    assert "work-level-rels" in api.calls[1].request.url


def test_an_album_in_several_editions_only_gives_its_group(api: Any) -> None:
    editions = [{"id": f"edition-{n}", "title": "Discovery", "release-group": {"id": "group-2"}} for n in (1, 2)]
    api.replace(responses.GET, f"{musicbrainz.API}/recording/rec-1", json={"id": "rec-1", "releases": editions})
    found = musicbrainz.extra_tags(Tags(album="Discovery", isrc="GBDUW2300010"), 128)
    assert (found.musicbrainz_album, found.musicbrainz_release_group, found.composers) == (None, "group-2", None)


def test_nothing_without_isrc_or_matching_length() -> None:
    assert musicbrainz.extra_tags(Tags(title="Jumbo"), 205) == Tags()
    assert musicbrainz.extra_tags(SONG, 30) == Tags()


def test_a_busy_musicbrainz_does_not_stop_the_conversion(api: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(musicbrainz.http, "session", lambda: __import__("requests").Session())  # no retries
    api.replace(responses.GET, f"{musicbrainz.API}/isrc/GBDUW2300010", status=503)
    assert musicbrainz.extra_tags(SONG, None) == Tags()


def test_without_a_length_the_first_recording_is_taken(api: Any) -> None:
    api.replace(responses.GET, f"{musicbrainz.API}/isrc/GBDUW2300010", json={"recordings": [{"id": "rec-1"}]})
    assert musicbrainz.extra_tags(SONG, None).musicbrainz_recording == "rec-1"
