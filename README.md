# ovos-media-provider-spotify
<!-- agent-hint
covers: what the plugin does, install, the config block, a Python example
source: ovos_media_provider_spotify/__init__.py, ovos_media_provider_spotify/spotify_client.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) MediaProvider plugin searches the Spotify catalog
for the OCP media pipeline. It returns tracks as `spotify:` URIs. It does not play audio:
[ovos-media-plugin-spotify](https://github.com/OpenVoiceOS/ovos-media-plugin-spotify) does that.
It replaces the track, artist and album searches of the deprecated skill
[ovos-skill-spotify](https://github.com/OpenVoiceOS/ovos-skill-spotify). It does not
search the playlists of the account.

## Install

Install the plugin in the environment that runs OpenVoiceOS:

```bash
uv pip install --prerelease=allow ovos-media-provider-spotify "ovos-ocp-pipeline-plugin>=1.6.2a1"
```

Each release of this plugin is a prerelease, so the command needs `--prerelease=allow`.
The stable releases of the OCP pipeline up to 1.1.18 do not load MediaProvider plugins.

The plugin needs internet access and a Spotify token. It reads the token that the setup command of
the playback plugin stores:

```bash
uv pip install --prerelease=allow ovos-media ovos-media-plugin-spotify
ovos-spotify-oauth
ovos-spotify-autoconfigure
```

The last command writes the playback config. It needs a Spotify Connect device that is online on
the same account. [Setup](docs/setup.md) tells you how to start `ovos-media`. Then restart
OpenVoiceOS.

## Configuration

The pipeline loads the plugin with no configuration. To change a value, add the `spotify` block to
`mycroft.conf`:

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "media_providers": {
        "spotify": {
          "max_tracks": 25
        }
      }
    }
  }
}
```

| Key | Default | Effect |
|-----|---------|--------|
| `max_tracks` | `25` | The artist search and the album search stop at this number of tracks. It is [not a hard limit](docs/search.md#the-three-searches). |
| `enabled` | `true` | With `false`, the pipeline does not load the plugin. |

## Example

This script searches from Python. It needs the stored token.

```python
from mediavocab import MediaType, Signals
from ovos_media_provider_spotify import SpotifyMediaProvider

provider = SpotifyMediaProvider({"max_tracks": 5})
signals = Signals(title="thriller by michael jackson", medium=MediaType.MUSIC)

for release in provider.search(signals, lang="en-US"):
    print(release.match_confidence, release.work.title, release.work.extra.get("artist"), release.uri)
```

Without a token, the list is empty and the plugin logs the errors.

## Documentation

| Page | What you get there |
|------|--------------------|
| [Setup](docs/setup.md) | The token, the parts that play the result, and what happens without them |
| [Search](docs/search.md) | How a request becomes Spotify searches, the languages, the scores and the limits |
| [OCP pipeline, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/ocp-pipeline/) | How the pipeline loads MediaProvider plugins and ranks their results |

## Related projects

- [ovos-media-plugin-spotify](https://github.com/OpenVoiceOS/ovos-media-plugin-spotify): the Spotify playback backend.
- [ovos-skill-spotify](https://github.com/OpenVoiceOS/ovos-skill-spotify): the deprecated OCP search skill.
- [mediavocab](https://github.com/TigreGotico/mediavocab): the media vocabulary of the results.

## License

[Apache-2.0](LICENSE)
