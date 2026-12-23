"""Requests as people say them, with a stand-in for the Spotify client."""
from unittest.mock import MagicMock

import pytest
from mediavocab import MediaType, Signals

from ovos_media_provider_spotify import SpotifyMediaProvider


def search(title, lang="en-US"):
    provider = SpotifyMediaProvider()
    client = provider._client = MagicMock()
    track = {"name": "Thriller", "uri": "spotify:track:1", "artists": [{"name": "Michael Jackson"}]}
    client.query_song.return_value = (90, {"data": {"tracks": {"items": [track]}}, "type": "track"})
    client.query_artist.return_value = client.query_album.return_value = (0.0, None)
    return provider.search(Signals(title=title, medium=MediaType.MUSIC), lang), client


def sent(title, lang):
    calls = search(title, lang)[1].query_song.call_args_list
    return calls[0].args[0] if calls else None



@pytest.mark.parametrize("lang,title,query", [
    ("en-US", "queen on spotify", "queen"),
    ("pt-PT", "queen no spotify", "queen"),
    ("es-ES", "queen en spotify", "queen"),
    ("fr-FR", "queen sur spotify", "queen"),
    ("de-DE", "queen auf spotify", "queen"),
    ("it-IT", "queen su spotify", "queen"),
    ("nl-NL", "queen op spotify", "queen"),
    ("ca-ES", "queen en spotify", "queen"),
    ("gl-ES", "queen en spotify", "queen"),
    ("da-DK", "queen på spotify", "queen"),
    ("pl-PL", "queen na spotify", "queen"),
    ("ru-RU", "queen на spotify", "queen"),
    ("eu-ES", "queen spotify", "queen"),
    ("en-US", "spotify queen", "queen"),
    ("en-US", "spotify", None),
    ("en-US", "queen", "queen"),
])
def test_the_name_of_the_service_is_not_searched(lang, title, query):
    assert sent(title, lang) == query


def test_the_artist_is_where_the_pipeline_reads_it():
    results, _ = search("thriller")
    assert [r.work.extra["artist"] for r in results] == ["Michael Jackson"]


def test_it_serves_music():
    assert SpotifyMediaProvider.SERVED_MEDIA == {MediaType.MUSIC}
