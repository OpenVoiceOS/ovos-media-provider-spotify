"""Requests as people say them, with a stand-in for the Spotify client."""
from unittest.mock import MagicMock

import pytest
from mediavocab import MediaType, Signals

from ovos_media_provider_spotify import SpotifyMediaProvider
from ovos_media_provider_spotify.spotify_client import SpotifyClient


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


@pytest.mark.parametrize("title,best", [
    ("spotify sessions", "Spotify Sessions"),
    ("sessions on spotify", "Sessions"),
    ("sessions", "Sessions"),
    ("spotify thriller", "Thriller"),
    ("spotify queen", "Bohemian Rhapsody"),
])
def test_a_title_can_contain_the_name_of_the_service(title, best):
    """With the real scores of the client, which searches a small catalogue."""
    tracks = [{"name": name, "uri": f"spotify:track:{name}", "popularity": 1, "artists": [{"name": artist}]}
              for name, artist in (("Sessions", "Sia"), ("Spotify Sessions", "Oasis"),
                                   ("Thriller", "Michael Jackson"), ("Bohemian Rhapsody", "Queen"))]

    def catalogue(query, type):
        words = set(query.split())
        items = [t for t in tracks if type == "track" and
                 words & set(f"{t['name']} {t['artists'][0]['name']}".lower().split())]
        return {f"{type}s": {"items": items}}

    provider = SpotifyMediaProvider()
    client = provider._client = SpotifyClient()
    client._spotify = MagicMock(search=catalogue)
    results = provider.search(Signals(title=title, medium=MediaType.MUSIC), "en-US")
    assert max(results, key=lambda r: r.match_confidence).work.title == best


@pytest.mark.parametrize("asked,title,artist,low,high", [
    ("thriller by michael jackson", "Thriller", "Michael Jackson", 100, 100),
    ("thriller by michael jackson", "Thriller", "Fall Out Boy", 50, 75),
    ("stand by me by ben e king", "Stand by Me", "Ben E King", 100, 100),
    ("stand by me", "Stand by Me", "Ben E King", 100, 100),
])
def test_the_artist_of_the_request_counts(asked, title, artist, low, high):
    item = {"name": title, "popularity": 1, "artists": [{"name": artist}]}
    client = SpotifyClient()
    client._spotify = MagicMock(search=lambda query, type: {f"{type}s": {"items": [item]}})
    assert low <= client.query_song(asked)[0] <= high
    assert low <= client.query_album(asked)[0] <= high
