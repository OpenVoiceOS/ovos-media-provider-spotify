"""An expired token is refreshed with the packages that this plugin declares."""
import sys
import time

import pytest
import spotipy
from ovos_utils.oauth import OAuthApplicationDatabase, OAuthTokenDatabase

from ovos_media_provider_spotify.spotify_client import OAUTH_TOKEN_ID, OVOSSpotifyCredentials


@pytest.fixture
def store(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, "oauthlib.oauth2", None)  # as if not installed
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    monkeypatch.setattr(
        spotipy.SpotifyOAuth, "refresh_access_token",
        lambda self, refresh_token: {"access_token": "new", "refresh_token": refresh_token,
                                     "expires_at": time.time() + 3600})
    with OAuthApplicationDatabase() as db:
        db.add_application(OAUTH_TOKEN_ID, "id", "secret", "", "", "", "")

    def add(**token):
        with OAuthTokenDatabase() as db:
            db.add_token(OAUTH_TOKEN_ID, {"access_token": "old", "refresh_token": "r", **token})

    return add


@pytest.mark.xfail(strict=True, raises=ImportError, reason="ovos-media-provider-spotify#8")
@pytest.mark.parametrize("token", [{"expires_at": 0}, {}], ids=["expired", "no expiry time"])
def test_an_expired_token_is_refreshed_and_stored(store, token):
    store(**token)
    assert OVOSSpotifyCredentials().get_access_token() == "new"
    assert OAuthTokenDatabase().get_token(OAUTH_TOKEN_ID)["access_token"] == "new"


def test_a_valid_token_is_used(store):
    store(expires_at=time.time() + 3600)
    assert OVOSSpotifyCredentials().get_access_token() == "old"
