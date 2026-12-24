# Setup
<!-- agent-hint
covers: the plugin entry point, the Spotify token, playback, failures
source: ovos_media_provider_spotify/spotify_client.py, ovos_media_provider_spotify/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/search.md, README.md
-->

This page tells you how to connect the plugin to a Spotify account and to a player.

## The parts

```mermaid
flowchart LR
    R[Request] --> P[OCP pipeline]
    P -->|search| S[Spotify media provider]
    S <-->|Web API| A[Spotify]
    S -->|releases with spotify: URIs| P
    P --> M[ovos-media]
    M --> B[ovos-media-plugin-spotify]
```

The plugin registers the entry point `spotify` in the group `opm.media.provider`.
The OCP pipeline loads each installed plugin of that group when it starts.
This plugin only searches.

The pipeline keeps a `spotify:` result only when the player has an audio backend that accepts the
`spotify` scheme. [ovos-media](https://github.com/OpenVoiceOS/ovos-media) with
[ovos-media-plugin-spotify](https://github.com/OpenVoiceOS/ovos-media-plugin-spotify) is such a
player. The pipeline version must be 1.6.2a1 or later.

Playback needs Spotify Premium and a Spotify Connect device that is online. Each playback backend
plays on one device. While that device is offline, the backend accepts no scheme. So with no
configured device online, the pipeline drops the `spotify:` results.

`ovos-media` runs as its own service, next to `ovos-audio`. Install it with
`uv pip install --prerelease=allow ovos-media`. Set `enable_old_audioservice` to `false` in
`mycroft.conf`, then start the `ovos-media` command.

## Connect the account

1. On developer.spotify.com, make an application.
2. Add `https://127.0.0.1:8888` as a redirect URI of the application.
3. Install the playback plugin, then run its setup command as the user that runs OpenVoiceOS:

    ```bash
    uv pip install --prerelease=allow ovos-media-plugin-spotify
    ovos-spotify-oauth
    ```

4. Give the client ID and the client secret. Then do the steps that the command prints.
5. For playback, start a Spotify Connect device on the same account: the Spotify app, a speaker
   or spotifyd. Then run `ovos-spotify-autoconfigure`. It writes the Spotify devices of the
   account to `mycroft.conf`, and stops with an error when the account shows none.
6. Restart OpenVoiceOS.

The command stores the application and the token with the name `ocp_spotify`, in the OAuth store of
[ovos-utils](https://github.com/OpenVoiceOS/ovos-utils). The search plugin and the playback plugin
read the same entries.

## Token refresh

The plugin refreshes the token when the token is expired or has no expiry time.
It uses the stored client ID, client secret and refresh token. It stores the token that Spotify returns.

The plugin also gives `spotipy` the file `token` as its token cache. The directory of that file is
`~/.config/spotipy`, or `spotipy` in `XDG_CONFIG_HOME`.
The environment variable `SPOTIFY_SKILL_CREDS_DIR` sets a different directory.

## Failures

A search step that fails adds no track, and raises no error to the pipeline. The other steps run.
Without a token, each step fails, so the list is empty.
The plugin logs `Spotify search step failed:` and the name of the step, with the error.

## Turn the plugin off

Set `enabled` to `false` in the `spotify` block of `media_providers`:

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "media_providers": {
        "spotify": {
          "enabled": false
        }
      }
    }
  }
}
```

---
[Home](index.md) · [Next →](search.md)
