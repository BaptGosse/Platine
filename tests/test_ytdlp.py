import logging
import sqlite3
import time
from contextlib import closing
from pathlib import Path

import pytest

from platine import ytdlp
from platine.config import settings
from platine.errors import UserError


def test_quiet_mode_sends_ytdlp_messages_to_logging(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    logger = ytdlp.options(tmp_path)["logger"]
    with caplog.at_level(logging.DEBUG, logger="platine.yt-dlp"):
        logger.debug("[youtube] Extracting URL")
        logger.info("info")
        logger.warning("careful")
        logger.error("ERROR: broken")
    assert [r.levelname for r in caplog.records] == ["DEBUG", "INFO", "WARNING", "ERROR"]


def test_muted_logger_keeps_expected_failures_out_of_sight(caplog: pytest.LogCaptureFixture) -> None:
    logger = ytdlp._Logger(muted=True)
    with caplog.at_level(logging.DEBUG, logger="platine.yt-dlp"):
        logger.warning("careful")
        logger.error("ERROR: The playlist does not exist.")
    assert [r.levelname for r in caplog.records] == ["DEBUG", "DEBUG"]


def test_verbose_mode_lets_ytdlp_print_its_progress(tmp_path: Path) -> None:
    opts = ytdlp.options(tmp_path, quiet=False, format="bestaudio")
    assert "logger" not in opts
    assert (opts["quiet"], opts["noprogress"], opts["format"]) == (False, False, "bestaudio")
    assert "proxy" not in opts and "cookiefile" not in opts


def firefox_profile(folder: Path) -> Path:
    """A Firefox profile signed in to YouTube and to another site."""
    folder.mkdir(parents=True)
    with closing(sqlite3.connect(folder / "cookies.sqlite")) as db:
        db.execute(
            "CREATE TABLE moz_cookies (host TEXT, name TEXT, value TEXT, path TEXT, expiry INTEGER, "
            "isSecure INTEGER, originAttributes TEXT)"
        )
        later = int(time.time()) + 86_400
        for host in (".youtube.com", "music.youtube.com", ".bank.example", "notyoutube.com"):
            db.execute("INSERT INTO moz_cookies VALUES (?, 'SID', ?, '/', ?, 1, '')", (host, f"secret {host}", later))
        db.commit()
    return folder


def test_browser_session_only_takes_the_youtube_cookies(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "cookies_browser", f"firefox:{firefox_profile(tmp_path / 'profile')}")
    assert "cookiefile" not in ytdlp.options(tmp_path / "job")  # only on request
    session = Path(ytdlp.options(tmp_path / "job", session=True)["cookiefile"])
    assert ytdlp.export_session(settings.cookies_browser, tmp_path / "export.txt") == 2
    content = session.read_text(encoding="utf-8")
    assert "secret .youtube.com" in content and "secret music.youtube.com" in content
    assert "bank" not in content and "notyoutube" not in content
    assert session.stat().st_mode & 0o077 == 0  # for this user only


def test_browsers_built_on_firefox_are_found(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    firefox_profile(tmp_path / ".var/app/app.zen_browser.zen/.zen/abc.Default")
    monkeypatch.setattr(settings, "cookies_browser", "Zen")
    assert "secret .youtube.com" in Path(ytdlp.options(tmp_path / "job", session=True)["cookiefile"]).read_text(
        encoding="utf-8"
    )


@pytest.mark.parametrize("browser", ["zen", "netscape"])
def test_unreadable_browser_is_explained(browser: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(settings, "cookies_browser", browser)
    with pytest.raises(UserError) as caught:
        ytdlp.options(tmp_path / "job", session=True)
    assert caught.value.code == "browser_unreadable"
