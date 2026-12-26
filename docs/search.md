# Search
<!-- agent-hint
covers: the search() call, the service name in a request, languages, the three searches, scores, result fields, limits
source: ovos_media_provider_spotify/__init__.py, ovos_media_provider_spotify/spotify_client.py, ovos_media_provider_spotify/locale
generated: no
verify: python3 docs/check_examples.py
see: docs/setup.md, README.md
-->

This page tells you what the plugin searches for a request, and what it returns.

## The call

The pipeline calls `SpotifyMediaProvider.search()` with the signals and the language of the request.
The plugin reads `signals.title`, `signals.artist` and `lang`.
It accepts `supported_playback_types`, `blocked_genres`, `region` and `session_id`, and does not
use them.

The plugin declares that it serves music. So the pipeline asks it for a music request, or for a
request with no media type.

## The name of the service

A request can name the service. The plugin handles the name before it searches:

| Title of the request | Texts that the plugin searches |
|----------------------|--------------------------------|
| `queen` | `queen` |
| `queen on spotify` | `queen` |
| `spotify thriller` | `spotify thriller`, then `thriller` |
| `spotify` | none |

When the title ends with a word of the table below and `spotify`, the plugin searches the title
without them. Otherwise the name can be a part of the title. Then the plugin searches the full title,
and also the title without the name.

When `signals.artist` has a value, the plugin adds it after each text. When no text remains, it
searches the artist alone.

## Languages

The words that can come before `spotify` are in `locale/<language>/spotify.voc`.

| Language | File | Words before `spotify` |
|----------|------|------------------------|
| pt-PT | own | `em`, `no` |
| pt-BR | uses pt-PT | |
| es-CO | uses es-ES | |
| fr-FR | own | `sur`, `avec`, `dans`, `au`, `à`, `depuis` |
| it-IT | own | `su`, `in`, `a`, `con` |
| de-DE | own | `mit`, `auf`, `per`, `in` |
| nl-NL | own | `in`, `op`, `bij` |
| da-DK | own | `på`, `i` |
| kab | uses en-US | |
| hi-IN | uses en-US | |
| bn-IN | uses en-US | |
| mwr | uses en-US | |
| ca-ES | own | `en` |
| en-US | own | `on`, `in`, `at`, `from` |
| es-ES | own | `en` |
| gl-ES | own | `en`, `de` |
| pl-PL | own | `na`, `w`, `przy` |
| ru-RU | own | `на`, `в` |

A language tag with no file of its own uses the file of a near language. When there is no near
language, it uses the English file.

## The three searches

For each text, the plugin does three searches in this order:

| Search | What Spotify gets | Releases that the plugin makes |
|--------|-------------------|--------------------------------|
| Track | the text, as a track | one track |
| Artist | the text, as an artist | the top tracks of the artists in the answer |
| Album | the text, as an album | the tracks of the albums in the answer |

The artist search and the album search add tracks until the list holds `max_tracks` releases.
After that, each further artist or album in the answer can add one more track.
So `max_tracks` is not a hard limit.

The word `by` separates a title from an artist, as in `thriller by michael jackson`.
The track search and the album search then ask Spotify for `*thriller* artist:michael jackson`.
The plugin splits only at the English word `by`.

## Scores

`match_confidence` is a number from 0.0 to 1.0.

- **Track.** The plugin compares each track name with the title. It also compares the name without
  an end part in parentheses, or without the part after a hyphen. It keeps the tracks with the
  highest score, and takes the most popular one. Without `by`, the plugin adds the similarity of the
  text and the artist name, with a maximum total of 1.0.
- **Artist.** The score compares the name of the first artist in the answer with the text.
  The pipeline gives the text in lower case, but the Spotify name keeps its capital letters. So
  capital letters lower the score.
  Each track of this search gets that score.
- **Album.** The score compares the first album in the answer with the title.
  Each track of this search gets that score.

With `by`, the track score and the album score also count the artist name.

When the plugin searches two texts, the results of the second text lose 0.01.
A URI that two searches find stays once, with the higher score. The list is not sorted by score.

The pipeline drops a result below its `min_score`. The default configuration of OpenVoiceOS sets it
to 40 of 100.
It takes at most 50 releases from one provider.

## Result fields

Each result is a `mediavocab.Release`:

| Field | Value |
|-------|-------|
| `work` | the track name, the media type music, and the first artist in `work.extra["artist"]` |
| `uri` | the Spotify track URI |
| `platform` | `spotify` |
| `image` | the last image of the album, or of the artist for the artist search |
| `match_confidence` | the score |
| `extra` | `artist` and `runtime_ms` |

## Limits

- The result has no album name. See
  [issue 10](https://github.com/OpenVoiceOS/ovos-media-provider-spotify/issues/10).
- The track length is in `extra["runtime_ms"]` only. The pipeline does not read it, so the search
  result that it sends to the player has no length. See
  [issue 16](https://github.com/OpenVoiceOS/ovos-media-provider-spotify/issues/16).
- The plugin splits a title from an artist only at the English word `by`, in each language. See
  [issue 15](https://github.com/OpenVoiceOS/ovos-media-provider-spotify/issues/15).
- Capital letters in the name of the artist lower the score of the artist search. Without `by`, they
  also lower the artist part of the track score. See
  [issue 14](https://github.com/OpenVoiceOS/ovos-media-provider-spotify/issues/14).
- The plugin does not search the playlists of the account. See
  [issue 17](https://github.com/OpenVoiceOS/ovos-media-provider-spotify/issues/17).
- The scores use comparison methods of the package `rapidfuzz`, and this plugin does not declare it.
  Without it, the comparison uses a different method and logs an error on each call. Install
  `rapidfuzz` in the same environment. See
  [issue 8](https://github.com/OpenVoiceOS/ovos-media-provider-spotify/issues/8).

---
[← Prev](setup.md) · [Home](index.md)
