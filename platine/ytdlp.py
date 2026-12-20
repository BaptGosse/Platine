"""Shared yt-dlp options: proxy, cookies and logging, and the reading of links."""

import logging
import shutil
from pathlib import Path
from typing import Any

from yt_dlp import YoutubeDL
from yt_dlp.cookies import YoutubeDLCookieJar, extract_cookies_from_browser
from yt_dlp.utils import DownloadError

from .config import settings
from .errors import UserError

log = logging.getLogger("platine.yt-dlp")

# Browsers built on Firefox, which yt-dlp only reads when told where their profiles are.
FIREFOX_FORKS = {
    "zen": (
        "~/.zen",
        "~/.config/zen",
        "~/.var/app/app.zen_browser.zen/.zen",
        "~/.var/app/app.zen_browser.zen/config/zen",
    ),
    "librewolf": ("~/.librewolf", "~/.var/app/io.gitlab.librewolf-community/.librewolf"),
}


class _Logger:
    """Sends yt-dlp messages to the logging module (and therefore to the container logs).

    `muted` turns warnings and errors into debug messages, for an attempt whose failure is expected.
    """

    def __init__(self, muted: bool = False) -> None:
        self.muted = muted

    def debug(self, msg: str) -> None:
        """Debug and progress messages."""
        log.debug(msg)

    def info(self, msg: str) -> None:
        """Informational messages."""
        log.info(msg)

    def warning(self, msg: str) -> None:
        """Warnings, such as a missing format."""
        (log.debug if self.muted else log.warning)(msg)

    def error(self, msg: str) -> None:
        """Errors; yt-dlp also raises them as exceptions."""
        (log.debug if self.muted else log.error)(msg)


def export_session(browser: str, target: Path) -> int:
    """Copies the YouTube cookies of `browser`, and no others, into `target`. Returns how many there are."""
    name, _, profile = browser.partition(":")
    engine = name.lower()
    if engine in FIREFOX_FORKS:
        folders = [Path(folder).expanduser() for folder in FIREFOX_FORKS[engine]]
        profile = profile or next((str(folder) for folder in folders if folder.is_dir()), str(folders[0]))
        engine = "firefox"
    try:
        cookies = extract_cookies_from_browser(engine, profile or None)
    except (OSError, ValueError) as exc:
        raise UserError("browser_unreadable", f"Could not read the YouTube session of {name}: {exc}") from exc
    jar = YoutubeDLCookieJar(str(target))
    for cookie in cookies:
        if cookie.domain.lstrip(".") == "youtube.com" or cookie.domain.endswith(".youtube.com"):
            jar.set_cookie(cookie)
    target.touch(mode=0o600)
    target.chmod(0o600)
    jar.save()
    return len(jar)


def has_session() -> bool:
    """Whether Platine can sign in to YouTube: with a browser, or with a cookies file."""
    return bool(settings.cookies_browser or settings.cookies_file)


def options(workdir: Path, *, quiet: bool = True, session: bool = False, **extra: Any) -> dict[str, Any]:
    """yt-dlp options shared by every call, merged with `extra`. Cookies are copied into `workdir`.

    `session` signs in to YouTube with the session of the browser, or else with the cookies file.
    """
    opts: dict[str, Any] = {"quiet": quiet, "noprogress": quiet}
    if quiet:
        opts["logger"] = _Logger()
    if settings.proxy:
        opts["proxy"] = settings.proxy
    if session and settings.cookies_browser:
        workdir.mkdir(parents=True, exist_ok=True)
        export_session(settings.cookies_browser, workdir / "session.txt")
        opts["cookiefile"] = str(workdir / "session.txt")
    elif session and settings.cookies_file:
        # yt-dlp rewrites the cookies file when it is done: give it a copy,
        # which also lets the original be mounted read-only.
        workdir.mkdir(parents=True, exist_ok=True)
        copy = workdir / "cookies.txt"
        shutil.copyfile(settings.cookies_file, copy)
        opts["cookiefile"] = str(copy)
    return opts | extra


def read(url: str, workdir: Path, *, hops: int = 0) -> tuple[dict[str, Any], bool]:
    """yt-dlp details of `url`, and whether the browser session was needed to get them.

    Links are read anonymously first: the account of the user only serves for what YouTube refuses
    otherwise, such as a private playlist. `hops` is how many times to follow a page that points to
    another link (embedded player, short link...).
    """

    def attempt(session: bool) -> dict[str, Any]:
        opts = options(workdir, session=session, noplaylist=True)
        if not session and has_session() and "logger" in opts:
            opts["logger"] = _Logger(muted=True)  # the session is there to take over
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False, process=False)
            for _ in range(hops):
                if info.get("_type") not in ("url", "url_transparent"):
                    break
                info = ydl.extract_info(info["url"], download=False, process=False)
            return info

    try:
        return attempt(session=False), False
    except DownloadError:
        if not has_session():
            raise
        return attempt(session=True), True
