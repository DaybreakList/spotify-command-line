"""Entry point: builds the argument parser from every command and runs one."""

import argparse
import logging
import sys

import requests
from spotipy.exceptions import SpotifyException
from spotipy.oauth2 import SpotifyOauthError

from spotify_cli.client import ConfigError
from spotify_cli.commands import COMMANDS


def build_parser():
    parser = argparse.ArgumentParser(
        prog="spotify-cli",
        description="Explore Spotify music and podcasts from the command line.",
        add_help=False,  # we have our own `help` command
    )
    subparsers = parser.add_subparsers(dest="command", metavar="<command>")
    for command in COMMANDS:
        command.register(subparsers)
    return parser


def too_many_requests_message(error):
    """Build a friendly message for a 429 (rate limit) error from Spotify."""
    message = "Too many requests to Spotify (rate limit). Please try again later."
    retry_after = (error.headers or {}).get("Retry-After")
    if retry_after and str(retry_after).isdigit():
        seconds = int(retry_after)
        if seconds >= 3600:
            wait = f"about {seconds // 3600} hour(s)"
        elif seconds >= 60:
            wait = f"about {seconds // 60} minute(s)"
        else:
            wait = f"{seconds} second(s)"
        message += f"\nSpotify asks to wait {wait}."
    return message


def main(argv=None):
    # spotipy logs its own technical error lines; we print friendly ones below
    logging.getLogger("spotipy").setLevel(logging.CRITICAL)
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:  # no command given -> show help
        args = parser.parse_args(["help"])
    args.parser = parser  # lets `help` read the list of commands

    try:
        return args.func(args) or 0
    except ConfigError as error:
        print(f"Setup error: {error}", file=sys.stderr)
    except SpotifyOauthError:
        print("Login to Spotify API failed: check SPOTIFY_CLIENT_ID and "
              "SPOTIFY_CLIENT_SECRET in your .env file.", file=sys.stderr)
    except SpotifyException as error:
        if error.http_status == 429:
            print(too_many_requests_message(error), file=sys.stderr)
        else:
            print(f"Spotify API error ({error.http_status}): {error.msg}", file=sys.stderr)
    except requests.exceptions.RequestException:
        print("Network error: could not reach Spotify. Check your internet.", file=sys.stderr)
    except KeyboardInterrupt:
        print()
    return 1
