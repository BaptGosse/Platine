<p align="center">
  <img src="platine/static/brand/logo.svg" alt="Platine" width="440">
</p>

<p align="center"><b>Paste a link, get the MP3.</b><br>
YouTube, YouTube Music, SoundCloud, Spotify, Bandcamp and hundreds of other sites,
as 320 kbps MP3 files with title, artist, album and cover.</p>

<p align="center"><a href="https://platine.baptgosse.eu"><b>platine.baptgosse.eu</b></a></p>

<p align="center">
  <a href="https://github.com/BaptGosse/Platine/actions/workflows/ci.yml"><img src="https://github.com/BaptGosse/Platine/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://platine.baptgosse.eu/python/html/"><img src="https://platine.baptgosse.eu/badges/python.svg" alt="Python coverage"></a>
  <a href="https://platine.baptgosse.eu/js/html/"><img src="https://platine.baptgosse.eu/badges/js.svg" alt="JavaScript coverage"></a>
  <img src="https://img.shields.io/badge/pylint-10.00%2F10-brightgreen" alt="Pylint 10/10">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license"></a>
</p>

<p align="center">
  <img src="platine/static/brand/screenshot-wide.png" alt="A playlist being converted in Platine" width="760">
</p>

<p align="center">
  <img src="platine/static/brand/screenshot-dark.png" alt="Platine in its dark theme" width="374">
  <img src="platine/static/brand/screenshot-dmca.png" alt="The DMCA and legal notice page" width="374">
</p>

## Features

- **One link is enough**: paste it and the conversion starts. Several links at once, drag and drop, a bookmarklet
  and Android sharing (once the app is installed) work too.
- **Playlists and albums** are split into tracks, converted in parallel and downloadable as one zip.
- **Complete tags**: title, artists, album, album artist, track and disc numbers, release date, label and cover,
  plus the genre and the ISRC code from Deezer, and the writers, first release and identifiers from MusicBrainz
  (see [Where the tags come from](#where-the-tags-come-from)). Files stay named `Artist - Title.mp3`: music
  players, and the `#` column of the Windows Explorer, sort an album by its track and disc numbers.
- **Private playlists**: your YouTube and YouTube Music likes, Watch later or private playlists, read with the
  session of your own browser, or of a file for a server. See [Private playlists](#private-playlists).
- **Spotify**: its audio is DRM-protected and cannot be downloaded. Platine reads the track details on Spotify,
  finds the same recording on YouTube Music (title, artists, duration and album are compared), then writes the
  Spotify tags and cover into the MP3.
- **Live progress**: every track is a record that spins while it converts, with its progress drawn around it.
  Cancel, retry and remove work track by track, and the list survives a reload.
- **French and English** interface, switchable at any time.
- **Red or dark theme**: follows the system, or a button in the header picks one and remembers it.
- **Installable app (PWA)**: home screen icon, interface available offline, update offered when a new version is deployed.
- **Command line**: `platine download LINK...` with progress bars, straight into a folder.
- **Production ready**: non-root read-only container, Helm chart, Prometheus metrics, optional password,
  cookies and proxy for picky sites.

## Legal notice

> [!WARNING]
> Platine is a tool. You are solely responsible for how you use it, and the authors are not responsible for any
> illegal use. Only download content you have the rights to: your own works, content whose license allows it,
> or, where the law of your country provides a private copy exception, a personal copy of content you lawfully
> own (for example music you bought). Downloading copyrighted content without permission is illegal in most
> countries, and many sites, YouTube and Spotify included, forbid downloads in their terms of service.

The web interface links to the same notice from its footer: a DMCA and legal notice page at `/dmca`, in French
and English, which also explains the private copy exception.

## Tech stack

Everything Platine is built on is open source. Each badge links to the project and each license to its text.

### Download and conversion

| Tool | Used for | License |
| --- | --- | --- |
| [![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org) | language of the server and the command line, 3.12+ | [PSF-2.0](https://github.com/python/cpython/blob/main/LICENSE) |
| [![yt-dlp](https://img.shields.io/badge/yt--dlp-CC0000?style=for-the-badge&logo=youtube&logoColor=white)](https://github.com/yt-dlp/yt-dlp) | reads links and downloads the best audio from 1,800+ sites | [Unlicense](https://github.com/yt-dlp/yt-dlp/blob/master/LICENSE) |
| [![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org) | encodes the 320 kbps MP3, embeds tags and cover | [LGPL-2.1+ / GPL-2.0+](https://github.com/FFmpeg/FFmpeg/blob/master/LICENSE.md) |
| [![Deno](https://img.shields.io/badge/Deno-000000?style=for-the-badge&logo=deno&logoColor=white)](https://deno.com) | JavaScript runtime yt-dlp needs for YouTube, and the frontend test runner | [MIT](https://github.com/denoland/deno/blob/main/LICENSE.md) |
| [![SpotifyScraper](https://img.shields.io/badge/SpotifyScraper-1DB954?style=for-the-badge&logo=spotify&logoColor=white)](https://github.com/AliAkhtari78/SpotifyScraper) | Spotify track, album and playlist details without an API key | [MIT](https://github.com/AliAkhtari78/SpotifyScraper/blob/master/LICENSE) |
| [![ytmusicapi](https://img.shields.io/badge/ytmusicapi-FF0000?style=for-the-badge&logo=youtubemusic&logoColor=white)](https://github.com/sigma67/ytmusicapi) | finds the matching recording on YouTube Music | [MIT](https://github.com/sigma67/ytmusicapi/blob/main/LICENSE) |
| [![mutagen](https://img.shields.io/badge/mutagen-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://github.com/quodlibet/mutagen) | writes the Spotify ID3 tags and cover | [GPL-2.0-or-later](https://github.com/quodlibet/mutagen/blob/main/COPYING) |
| [![Requests](https://img.shields.io/badge/Requests-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://requests.readthedocs.io) | HTTP with retries for covers and YouTube Music | [Apache-2.0](https://github.com/psf/requests/blob/main/LICENSE) |

### Server and command line

| Tool | Used for | License |
| --- | --- | --- |
| [![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com) | HTTP API, static files and the generated service worker | [MIT](https://github.com/fastapi/fastapi/blob/master/LICENSE) |
| [![Uvicorn](https://img.shields.io/badge/Uvicorn-2C3E50?style=for-the-badge&logo=python&logoColor=white)](https://github.com/Kludex/uvicorn) | ASGI server | [BSD-3-Clause](https://github.com/Kludex/uvicorn/blob/main/LICENSE.md) |
| [![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white)](https://docs.pydantic.dev) | API models and validation | [MIT](https://github.com/pydantic/pydantic/blob/main/LICENSE) |
| [![pydantic-settings](https://img.shields.io/badge/pydantic--settings-E92063?style=for-the-badge&logo=pydantic&logoColor=white)](https://github.com/pydantic/pydantic-settings) | `PLATINE_*` settings from the environment | [MIT](https://github.com/pydantic/pydantic-settings/blob/main/LICENSE) |
| [![Prometheus Instrumentator](https://img.shields.io/badge/Prometheus%20Instrumentator-E6522C?style=for-the-badge&logo=prometheus&logoColor=white)](https://github.com/trallnag/prometheus-fastapi-instrumentator) | `/metrics` endpoint with the HTTP metrics | [ISC](https://github.com/trallnag/prometheus-fastapi-instrumentator/blob/master/LICENSE) |
| [![Prometheus client](https://img.shields.io/badge/Prometheus%20client-E6522C?style=for-the-badge&logo=prometheus&logoColor=white)](https://github.com/prometheus/client_python) | conversion counters, durations and queue size | [Apache-2.0](https://github.com/prometheus/client_python/blob/master/LICENSE) |
| [![Typer](https://img.shields.io/badge/Typer-0F766E?style=for-the-badge&logo=python&logoColor=white)](https://typer.tiangolo.com) | `platine download` and `platine serve` commands | [MIT](https://github.com/fastapi/typer/blob/master/LICENSE) |
| [![Rich](https://img.shields.io/badge/Rich-4B1D7A?style=for-the-badge&logo=python&logoColor=white)](https://github.com/Textualize/rich) | progress bars in the terminal | [MIT](https://github.com/Textualize/rich/blob/main/LICENSE) |

### Interface

| Tool | Used for | License |
| --- | --- | --- |
| [![Alpine.js](https://img.shields.io/badge/Alpine.js-2D3441?style=for-the-badge&logo=alpinedotjs&logoColor=8BC0D0)](https://alpinejs.dev) | reactive interface without a build step | [MIT](https://github.com/alpinejs/alpine/blob/main/LICENSE.md) |
| [![Alpine Persist](https://img.shields.io/badge/Alpine%20Persist-2D3441?style=for-the-badge&logo=alpinedotjs&logoColor=8BC0D0)](https://alpinejs.dev/plugins/persist) | track list kept across reloads | [MIT](https://github.com/alpinejs/alpine/blob/main/LICENSE.md) |
| [![i18next](https://img.shields.io/badge/i18next-26A69A?style=for-the-badge&logo=i18next&logoColor=white)](https://www.i18next.com) | French and English translations, plurals included | [MIT](https://github.com/i18next/i18next/blob/master/LICENSE) |
| [![i18next language detector](https://img.shields.io/badge/i18next%20language%20detector-26A69A?style=for-the-badge&logo=i18next&logoColor=white)](https://github.com/i18next/i18next-browser-languageDetector) | picks the visitor's language and remembers the choice | [MIT](https://github.com/i18next/i18next-browser-languageDetector/blob/master/LICENSE) |
| [![Workbox](https://img.shields.io/badge/Workbox-5A0FC8?style=for-the-badge&logo=pwa&logoColor=white)](https://developer.chrome.com/docs/workbox) | service worker: offline interface, updates, cover cache | [MIT](https://github.com/GoogleChrome/workbox/blob/v7/LICENSE) |
| [![Bootstrap Icons](https://img.shields.io/badge/Bootstrap%20Icons-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://icons.getbootstrap.com) | icons | [MIT](https://github.com/twbs/icons/blob/main/LICENSE) |
| [![Archivo](https://img.shields.io/badge/Archivo-C4161C?style=for-the-badge&logo=googlefonts&logoColor=white)](https://github.com/Omnibus-Type/Archivo) | variable typeface with width and weight axes, files from Fontsource | [OFL-1.1](https://github.com/Omnibus-Type/Archivo/blob/master/OFL.txt) |

Every frontend library is vendored in `platine/static/vendor/` with its license: no CDN, no build step.

### Quality

| Tool | Used for | License |
| --- | --- | --- |
| [![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org) | Python unit tests | [MIT](https://github.com/pytest-dev/pytest/blob/main/LICENSE) |
| [![pytest-cov](https://img.shields.io/badge/pytest--cov-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](https://github.com/pytest-dev/pytest-cov) | coverage while testing, 100 % required | [MIT](https://github.com/pytest-dev/pytest-cov/blob/master/LICENSE) |
| [![Coverage.py](https://img.shields.io/badge/Coverage.py-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://coverage.readthedocs.io) | line and branch measurement, HTML and lcov reports | [Apache-2.0](https://github.com/coveragepy/coveragepy/blob/main/LICENSE.txt) |
| [![Ruff](https://img.shields.io/badge/Ruff-261230?style=for-the-badge&logo=ruff&logoColor=D7FF64)](https://docs.astral.sh/ruff) | lint and formatting | [MIT](https://github.com/astral-sh/ruff/blob/main/LICENSE) |
| [![Pylint](https://img.shields.io/badge/Pylint-1F5A96?style=for-the-badge&logo=python&logoColor=white)](https://pylint.readthedocs.io) | deeper static analysis, rated 10/10 | [GPL-2.0-or-later](https://github.com/pylint-dev/pylint/blob/main/LICENSE) |
| [![pylint-per-file-ignores](https://img.shields.io/badge/pylint--per--file--ignores-1F5A96?style=for-the-badge&logo=python&logoColor=white)](https://github.com/SAP/pylint-per-file-ignores) | pytest-specific exceptions for the tests folder only | [MIT](https://github.com/SAP/pylint-per-file-ignores/blob/main/LICENSE) |
| [![mypy](https://img.shields.io/badge/mypy-2A6DB2?style=for-the-badge&logo=python&logoColor=white)](https://mypy-lang.org) | static type checking | [MIT](https://github.com/python/mypy/blob/master/LICENSE) |
| [![Responses](https://img.shields.io/badge/Responses-362D59?style=for-the-badge&logo=sentry&logoColor=white)](https://github.com/getsentry/responses) | fake HTTP answers in tests | [Apache-2.0](https://github.com/getsentry/responses/blob/master/LICENSE) |
| [![HTTPX2](https://img.shields.io/badge/HTTPX2-E92063?style=for-the-badge&logo=python&logoColor=white)](https://github.com/pydantic/httpx2) | HTTP client behind the FastAPI test client | [BSD-3-Clause](https://github.com/pydantic/httpx2/blob/main/LICENSE.md) |
| [![genbadge](https://img.shields.io/badge/genbadge-4C1?style=for-the-badge&logo=shieldsdotio&logoColor=white)](https://github.com/smarie/python-genbadge) | coverage badges published to GitHub Pages | [BSD-3-Clause](https://github.com/smarie/python-genbadge/blob/main/LICENSE) |
| [![lcov-cobertura](https://img.shields.io/badge/lcov--cobertura-4C1?style=for-the-badge&logo=python&logoColor=white)](https://github.com/eriwen/lcov-to-cobertura-xml) | turns the JavaScript lcov report into the badge format | [Apache-2.0](https://github.com/eriwen/lcov-to-cobertura-xml/blob/master/LICENSE) |
| [![Trivy](https://img.shields.io/badge/Trivy-1904DA?style=for-the-badge&logo=trivy&logoColor=white)](https://trivy.dev) | known CVEs in the dependencies and the image, leaked secrets, Dockerfile and chart misconfigurations | [Apache-2.0](https://github.com/aquasecurity/trivy/blob/main/LICENSE) |
| [![pre-commit](https://img.shields.io/badge/pre--commit-FAB040?style=for-the-badge&logo=precommit&logoColor=black)](https://pre-commit.com) | the same checks before each commit | [MIT](https://github.com/pre-commit/pre-commit/blob/main/LICENSE) |

### Website

| Tool | Used for | License |
| --- | --- | --- |
| [![SvelteKit](https://img.shields.io/badge/SvelteKit-FF3E00?style=for-the-badge&logo=svelte&logoColor=white)](https://svelte.dev/docs/kit) | static pages in nine languages | [MIT](https://github.com/sveltejs/kit/blob/main/LICENSE) |
| [![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vite.dev) | build, with the screenshots resized for each screen | [MIT](https://github.com/vitejs/vite/blob/main/LICENSE) |
| [![Bun](https://img.shields.io/badge/Bun-14151A?style=for-the-badge&logo=bun&logoColor=white)](https://bun.sh) | dependencies, scripts and tests | [MIT](https://github.com/oven-sh/bun/blob/main/LICENSE.md) |
| [![Roboto Flex](https://img.shields.io/badge/Roboto%20Flex-4285F4?style=for-the-badge&logo=googlefonts&logoColor=white)](https://github.com/googlefonts/roboto-flex) | Cyrillic letters, which Archivo does not have | [OFL-1.1](https://github.com/googlefonts/roboto-flex/blob/main/OFL.txt) |
| [![country-flag-icons](https://img.shields.io/badge/country--flag--icons-4C1?style=for-the-badge&logo=npm&logoColor=white)](https://gitlab.com/catamphetamine/country-flag-icons) | flags of the language menu | [MIT](https://gitlab.com/catamphetamine/country-flag-icons/-/blob/master/LICENSE) |
| [![fast-xml-parser](https://img.shields.io/badge/fast--xml--parser-4C1?style=for-the-badge&logo=npm&logoColor=white)](https://github.com/NaturalIntelligence/fast-xml-parser) | reads the test reports shown on the tests page | [MIT](https://github.com/NaturalIntelligence/fast-xml-parser/blob/master/LICENSE) |

### Delivery

| Tool | Used for | License |
| --- | --- | --- |
| [![uv](https://img.shields.io/badge/uv-DE5FE9?style=for-the-badge&logo=uv&logoColor=white)](https://docs.astral.sh/uv) | dependencies, lock file and virtual environment | [MIT](https://github.com/astral-sh/uv/blob/main/LICENSE-MIT) / [Apache-2.0](https://github.com/astral-sh/uv/blob/main/LICENSE-APACHE) |
| [![Hatchling](https://img.shields.io/badge/Hatchling-4051B5?style=for-the-badge&logo=python&logoColor=white)](https://hatch.pypa.io) | builds the Python package | [MIT](https://github.com/pypa/hatch/blob/master/LICENSE.txt) |
| [![Podman](https://img.shields.io/badge/Podman-892CA0?style=for-the-badge&logo=podman&logoColor=white)](https://podman.io) | container image, read-only and rootless | [Apache-2.0](https://github.com/podman-container-tools/podman/blob/main/LICENSE) |
| [![Docker Compose](https://img.shields.io/badge/Docker%20Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docs.docker.com/compose/) | the same compose file works with Docker | [Apache-2.0](https://github.com/docker/compose/blob/main/LICENSE) |
| [![Helm](https://img.shields.io/badge/Helm-0F1689?style=for-the-badge&logo=helm&logoColor=white)](https://helm.sh) | Kubernetes chart, published as an OCI artifact | [Apache-2.0](https://github.com/helm/helm/blob/main/LICENSE) |
| [![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white)](https://kubernetes.io) | Ingress or Gateway API, NetworkPolicy, ServiceMonitor | [Apache-2.0](https://github.com/kubernetes/kubernetes/blob/master/LICENSE) |
| [![kubeconform](https://img.shields.io/badge/kubeconform-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white)](https://github.com/yannh/kubeconform) | validates the rendered manifests in CI | [Apache-2.0](https://github.com/yannh/kubeconform/blob/master/LICENSE) |

CI runs on GitHub Actions, with every action pinned to a commit SHA. Dependabot proposes dependency updates
every week, yt-dlp first.

## Getting started

### With the published image

```bash
docker run --rm -p 127.0.0.1:8320:8320 ghcr.io/baptgosse/platine      # or podman run
```

To keep it running, with the [Compose file of the website](site/src/lib/files/compose.yaml):

```bash
curl -O https://platine.baptgosse.eu/compose.yaml
docker compose up -d                                                  # or podman compose up -d
```

Then open <http://localhost:8320>. The [install page](https://platine.baptgosse.eu/install/) has every command,
for Docker, Podman, Helm and kubectl.

### From the sources, with Podman or Docker

```bash
make up                 # podman compose up -d --build
```

Then open <http://localhost:8320>. `make down` stops it and `make logs` follows the logs.
With Docker: `make up CONTAINER=docker`, or directly `docker compose up -d --build`.

> Without the Makefile, Podman needs one setting when docker-compose is installed:
> `PODMAN_COMPOSE_PROVIDER=podman-compose podman compose up -d --build`
> (or enable the socket: `systemctl --user enable --now podman.socket`).

### Locally, for development

You need Python 3.12+, FFmpeg (`sudo dnf install ffmpeg`) and [uv](https://docs.astral.sh/uv/).
Without uv: `python3 -m venv .venv && .venv/bin/pip install uv`.

```bash
make install            # dependencies in .venv (uv sync)
make dev                # server with auto-reload on http://localhost:8320
```

### Command line

```bash
uv run platine download "https://www.youtube.com/watch?v=..." "https://open.spotify.com/album/..." -o ~/Music
uv run platine serve --host 0.0.0.0     # the web interface, without the Makefile
```

## Installing the app (PWA)

Browsers offer "Install the app" (button at the top right of the page) as soon as Platine is served over
**HTTPS** or on **localhost**: browsers only allow service workers there. Over plain HTTP on a local network,
the interface works but cannot be installed.

Once installed on Android, Platine appears in the **Share** menu of YouTube, SoundCloud, Spotify...:
sharing a track starts its conversion right away.

On a computer, the "Convert with Platine" bookmarklet at the bottom of the page can be dragged to the bookmarks bar:
one click from any music or video page sends it to Platine.

## Kubernetes

The chart lives in [`charts/platine`](charts/platine/README.md) and each release publishes it to GHCR:

```bash
helm install platine oci://ghcr.io/baptgosse/charts/platine -n platine --create-namespace
```

Without Helm, the same chart rendered with its default settings:

```bash
kubectl create namespace platine
kubectl apply -n platine -f https://platine.baptgosse.eu/kubernetes.yaml
```

To deploy your own build instead:

```bash
make push TAG=dev               # ghcr.io/baptgosse/platine:dev
make helm-install TAG=dev
```

The chart offers an Ingress or an HTTPRoute (Gateway API), a NetworkPolicy that blocks internal addresses
(Platine downloads arbitrary links), a ServiceMonitor, and authentication and cookies from Secrets.
Conversions are kept in memory: stay at **one replica**.

> [!IMPORTANT]
> Keep your instance private. As soon as it can be reached from outside, turn on the password
> (`auth.enabled` in the chart, `PLATINE_AUTH_PASSWORD` otherwise) and do not advertise it: a conversion site
> open to everyone is exactly what rights holders go after.

## Check the signature

Everything Platine publishes is signed without a key by the CI of this repository, with
[Sigstore](https://www.sigstore.dev): the image, the chart and the files of each release. You need
[cosign](https://docs.sigstore.dev/cosign/system_config/installation/) and the
[GitHub CLI](https://cli.github.com). Each command fails when the signature is missing or was made by
another workflow.

```bash
cosign verify ghcr.io/baptgosse/platine:latest \
  --certificate-identity https://github.com/BaptGosse/Platine/.github/workflows/ci.yml@refs/heads/main \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com

gh attestation verify oci://ghcr.io/baptgosse/platine:latest --repo BaptGosse/Platine
```

The chart, in the registry, and a file of a release:

```bash
cosign verify ghcr.io/baptgosse/charts/platine:2.0.6 \
  --certificate-identity https://github.com/BaptGosse/Platine/.github/workflows/ci.yml@refs/heads/main \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com

gh release download v2.0.6 --repo BaptGosse/Platine --pattern '*.sbom.cdx.json'
gh attestation verify platine-2.0.6.sbom.cdx.json --repo BaptGosse/Platine
```

The chart served by the [Helm repository](https://helm.baptgosse.eu) also carries a PGP signature, which Helm
checks by itself with the public key (fingerprint `81F9 713F F802 032E 525D 7450 016A 2782 9811 841F`):

```bash
curl -fsSLO https://helm.baptgosse.eu/baptgosse.gpg
helm pull platine --repo https://helm.baptgosse.eu --version 2.0.6 --verify --keyring baptgosse.gpg
```

`helm install platine platine --repo https://helm.baptgosse.eu --verify --keyring baptgosse.gpg` verifies the
package before installing it.

## Releases

Every push on `main` that passes CI is a release, numbered automatically: the last tag plus one patch
(2.0.0, 2.0.1, 2.0.2...). CI then publishes:

- the image `ghcr.io/baptgosse/platine` with the tags `2.0.2`, `2.0` and `latest`;
- the Helm chart `oci://ghcr.io/baptgosse/charts/platine` in version 2.0.2;
- the `v2.0.2` tag and its [GitHub release](https://github.com/BaptGosse/Platine/releases), with the changes,
  the chart package and the SBOM of the image (CycloneDX).

The image (by its digest), the chart and the files of the release are signed, and their
build provenance and the SBOM of the image are attested. The last step of the release checks all of it and fails
when something is missing: see [Check the signature](#check-the-signature).

A push that only changes the website, this README or the CI publishes the website, and no new version of Platine.

For a new minor or major version, run `make version VERSION=2.1.0` and commit: the next push on `main`
releases 2.1.0, then 2.1.1 and so on. The version is stamped at build time, CI never commits.

## Settings

Every variable is optional.

| Variable | Default | Role |
| --- | --- | --- |
| `PLATINE_MAX_CONCURRENT` | `3` | Conversions running in parallel |
| `PLATINE_FILE_TTL` | `3600` | Seconds a finished MP3 stays downloadable |
| `PLATINE_MAX_PLAYLIST_ITEMS` | `100` | Maximum tracks kept per playlist or album |
| `PLATINE_MAX_QUEUED` | `500` | Waiting conversions beyond which Platine answers "try again later" |
| `PLATINE_AUTH_PASSWORD` | | Turns on a password (HTTP Basic) for everything except `/healthz` and `/metrics` |
| `PLATINE_AUTH_USERNAME` | `platine` | Matching user name |
| `PLATINE_COOKIES_FILE` | | `cookies.txt` file (Netscape format), used only for what requires being signed in: see [Private playlists](#private-playlists) |
| `PLATINE_COOKIES_BROWSER` | | Browser to take the YouTube session from, such as `firefox`, `zen` or `chrome:Profile 1`: see [Private playlists](#private-playlists) |
| `PLATINE_PROXY` | | HTTP(S) proxy for every outgoing request |
| `PLATINE_WORKDIR` | `/tmp/platine` | Work folder for conversions |

YouTube sometimes blocks servers hosted by cloud providers with a bot check. Cookies exported from a signed-in
browser, or a proxy, solve it.

## Private playlists

Your YouTube likes (`https://www.youtube.com/playlist?list=LL`, every video you liked), your YouTube Music likes
(`https://music.youtube.com/playlist?list=LM`, music only), Watch later (`list=WL`) and private playlists can only
be read signed in. On your own computer, Platine borrows the YouTube session of your browser:

```bash
platine download --browser firefox -n 1000 -o ~/Music "https://www.youtube.com/playlist?list=LL"
platine serve --browser zen                     # the web interface, with the same session
```

- **Browsers**: `firefox`, `zen`, `librewolf`, `chrome`, `chromium`, `brave`, `edge`, `opera` and `vivaldi`,
  with a profile when it is not the default one: `chrome:Profile 1`, or `firefox:/path/to/profile`. Chromium
  based browsers on Linux keep their cookies encrypted in the system keyring: install Platine with
  `uv tool install "platine[keyring] @ git+https://github.com/BaptGosse/Platine"` for them.
- **What is read**: only the cookies of `youtube.com`, copied for each conversion and deleted with it. Your other
  sites are never touched.
- **When it is used**: links are read anonymously first. The session only serves for what YouTube refuses
  otherwise: the list itself, and the tracks that are private, age-restricted or behind a bot check. YouTube may
  still limit an account it finds too busy, so keep it reasonable.
- **The command line suits long lists best**: files land in the folder as they are done, without the memory and
  queue limits of the server (`-n` sets how many tracks to take, 100 by default).
- **A server shares it**: anyone who can reach `platine serve --browser` can read your private playlists.
  Keep it on `127.0.0.1`, or set `PLATINE_AUTH_PASSWORD`.

### On a server, or in a container

A Platine that runs elsewhere cannot see your browser: export its YouTube session to a file on your computer, then
give that file to the server.

```bash
platine cookies cookies.txt --browser zen       # only the youtube.com cookies, readable by you only
```

- **Compose** (Podman or Docker): uncomment the `cookies.txt` lines of `compose.yaml`. The container runs as user
  10001: let it read the file with `podman unshare chown 10001:10001 cookies.txt`, or `sudo chown 10001:10001
  cookies.txt` with Docker.
- **Kubernetes**: `kubectl create secret generic platine-cookies --from-file=cookies.txt`, then
  `--set cookies.existingSecret=platine-cookies` on the chart.
- **It opens your account**: keep the file private, protect the server with `PLATINE_AUTH_PASSWORD`, and delete the
  file once you are done.
- **It expires**: YouTube renews the sessions of a browser from time to time. When private playlists stop working,
  export the file again.

## Where the tags come from

| Source | Tags |
| --- | --- |
| The site of the link (yt-dlp) | Title, artists, album, release date, cover; track number and genre when the site has them |
| Spotify | Every tag of a Spotify track, including its disc (deduced from the order of the album) and label |
| YouTube Music | For a song from YouTube: its place in the album, album artist, year and square cover |
| Deezer (public API, no account) | Genre and ISRC, only when the same title, artist and duration are found |
| MusicBrainz (open database, from the ISRC) | Composers and lyricists, first release, MusicBrainz identifiers used by Jellyfin, Navidrome or Plex |

A video that is not a released song, such as a vlog or a live, only gets its title, channel, date and thumbnail.
Platine leaves a tag empty rather than guess it. MusicBrainz takes one request per second: it adds two to three
seconds to each song, and when it is busy, the song simply goes without its details.

## Code quality

```bash
make check              # ruff, pylint, mypy, Python and JS tests with 100 % coverage gates, helm lint
make coverage           # HTML reports and badges in coverage/
make test-network       # real YouTube, SoundCloud and Spotify conversions (slow)
make scan               # Trivy: dependencies, secrets, Dockerfile and chart
make scan-image         # Trivy: the built image (Debian packages, Python packages, secrets)
make site-data site-dev # the website, with the results of the tests of this copy (needs Bun)
make fmt                # fixes the style
```

- **Python**: 139 unit tests, 100 % of lines, functions and branches. yt-dlp, Spotify, YouTube Music, Deezer and MusicBrainz are faked,
  so no network access is needed. Ruff, Pylint (10/10) and mypy all pass.
- **Interface**: 49 tests run with `deno test` on the application logic (`lib.js`, `component.js`, `i18n.js`),
  100 % covered, plus checks that the French and English translations have the same keys.
  `main.js` (browser bootstrap) and `sw.js` (service worker) are checked in a real browser instead.
- **Security**: Trivy fails the build on any HIGH or CRITICAL issue that has a fix, in the dependencies, the
  image, the Dockerfile or the chart, and on leaked secrets. Settings live in `trivy.yaml`, and every accepted
  finding is listed with its reason in `.trivyignore` and `trivy-secret.yaml`. The image is built in two stages, so
  the compiler and uv stay out of it, drops pip and applies the Debian security updates at build time.
- **CI**: every push runs all of the above, validates the chart with kubeconform, sends every issue Trivy can
  see a fix for to the GitHub Security tab, publishes the
  website with the results of every test at <https://platine.baptgosse.eu/tests/>, and
  on `main` releases the image (once it passed the scan), the chart and a GitHub release (see
  [Releases](#releases)).

### When a site breaks

YouTube and the others change how they work regularly, and yt-dlp follows.

```bash
make update-ytdlp && make up
```

Dependabot also proposes the update every week.

## About audio quality

YouTube does not stream audio at 320 kbps: its best track is around 130 to 160 kbps (Opus), and SoundCloud
streams at 128 kbps. The MP3 really is encoded at 320 kbps, but that only avoids losing quality during the
conversion. It cannot bring back details missing from the source.

## Website

<https://platine.baptgosse.eu> presents Platine, explains how to install it, and shows the result of every test
of the last run on `main`: the page is a record, and each groove of its "test pressing" is a test. It is a
static SvelteKit site in `site/`, published on GitHub Pages by the CI.

- **Languages**: English, French, German, Dutch, Italian, Spanish, Danish, Russian and simplified Chinese. The
  site opens in the language of the browser, or in English. To add one, write `site/src/lib/copy/<code>.json`
  and list it in `site/src/lib/languages.ts`: the tests check that no text is missing.
- **Themes**: white or dark like the system, or the red of the application.
- **Privacy**: no cookie and no tracking. The language and the theme picked by a visitor stay in their browser.

```bash
make site-data          # runs the tests of Platine, for the tests page
make site-dev           # development server
make site               # checks, tests and builds the site in site/build
```

## Project layout

```
platine/            Python code: API, conversions, Spotify, command line
  static/           interface: HTML, CSS, JS, locales, service worker, logo, vendored libraries
tests/              Python tests, and tests/js for the interface
scripts/            coverage gate used by make and CI
charts/platine/     Helm chart
site/               website: SvelteKit, texts in src/lib/copy, one file per language
Dockerfile, compose.yaml, Makefile, .github/
trivy.yaml          Trivy settings, with .trivyignore and trivy-secret.yaml for reviewed findings
```

## License

Platine is released under the [MIT license](LICENSE). The container image also ships FFmpeg and mutagen,
which keep their own GPL licenses, and the vendored frontend libraries keep theirs (see `platine/static/vendor/`).
