"""Creates the Spotify API client.

Uses the Client Credentials flow: no Spotify login is needed, only the
Client ID and Client Secret from your app in the Spotify Developer Dashboard.
They are read from environment variables (or a .env file), never from code.
"""

import os

import spotipy
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyClientCredentials
from spotipy.cache_handler import MemoryCacheHandler


class ConfigError(Exception):
    """Raised when the API keys are missing."""


_client = None


def get_market():
    """Country code used for results, e.g. TH. Set SPOTIFY_MARKET to change it."""
    load_dotenv()
    return os.getenv("SPOTIFY_MARKET", "TH")


def get_client():
    """Return a ready-to-use spotipy.Spotify object (created once, then reused)."""
    global _client
    if _client is not None:
        return _client

    load_dotenv()
    client_id = os.getenv("SPOTIFY_CLIENT_ID")
    client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")
    if not client_id or not client_secret:
        raise ConfigError(
            "Missing SPOTIFY_CLIENT_ID or SPOTIFY_CLIENT_SECRET.\n"
            "Copy .env.example to .env and fill in the values from "
            "https://developer.spotify.com/dashboard (see README.md)."
        )

    auth = SpotifyClientCredentials(client_id=client_id, client_secret=client_secret, cache_handler=MemoryCacheHandler())
    # No retries and no 429 in status_forcelist, on purpose: otherwise a 429
    # (rate limit) makes spotipy silently wait for Spotify's Retry-After,
    # which can be almost 24 hours. Now the error comes back right away and
    # cli.py shows a clear message with how long Spotify asks us to wait.
    _client = spotipy.Spotify(auth_manager=auth, requests_timeout=10, retries=0,
                              status_forcelist=(500, 502, 503, 504))
    return _client
