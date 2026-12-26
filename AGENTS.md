# AGENTS.md

`ovos-media-provider-spotify` is an OVOS MediaProvider plugin. It searches the Spotify catalog for
the OCP pipeline and returns `mediavocab.Release` objects with `spotify:` URIs. It does not play
audio.

## Map

| Path | Content |
|------|---------|
| `ovos_media_provider_spotify/__init__.py` | `SpotifyMediaProvider`: the texts to search, the three searches, the results |
| `ovos_media_provider_spotify/spotify_client.py` | OAuth token from the OVOS store, Spotify calls, scores |
| `ovos_media_provider_spotify/locale/<lang>/spotify.voc` | The words around the name of the service |
| `ovos_media_provider_spotify/version.py` | The version. The release workflow writes it: do not edit it |
| `test/` | pytest suite. A stand-in replaces Spotify |
| `docs/` | User documentation. `docs/check_examples.py` compares its tables with the source |

The entry point is `spotify` in the group `opm.media.provider` (`pyproject.toml`).

## Setup and tests

`.github/workflows/build_tests.yml` builds the package, installs it with the `test` extra and runs
`pytest test/`. The same from a clone:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test/ -v
```

`.github/workflows/coverage.yml` runs the same tests for coverage.

## Lint and other checks

`.github/workflows/lint.yml` runs `ruff check .` and `actionlint` on the workflow files. A ruff
finding does not fail the job. An actionlint finding fails it.
`license_tests.yml`, `pip_audit.yml`, `repo-health.yml` and `release-preview.yml` call the shared
workflows of `OpenVoiceOS/gh-automations`.

After a change to the docs, a config key, a locale file or the fields of `Release`, run:

```bash
python3 docs/check_examples.py
```

## Rules that the tests enforce

- A request with the name of the service is searched without the name. A title that can contain the
  name is searched with it too (`test/test_spoken_requests.py`).
- Each language removes its own words before the name (`test/test_spoken_requests.py`).
- `SERVED_MEDIA` is music only, and the artist is in `Work.extra` (`test/test_spoken_requests.py`).
- With `by` in a request, the artist counts in the score (`test/test_spoken_requests.py`).
- An error from Spotify gives an empty list, not an exception (`test/test_provider.py`).
- An expired token refreshes without `oauthlib` installed (`test/test_token_refresh.py`).
- The dependency floors exclude `ovos-utils` 0.4.1 and `mediavocab` 1.0.1a1
  (`test/test_dependency_floors.py`).
