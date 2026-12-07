"""TEMPLATE for a new feature. Copy this file, rename it, and edit it.

Example: `artist "Taylor Swift"` -> shows info about an artist.
After copying, add your module to COMMANDS in commands/__init__.py.
"""

from spotify_cli import display
from spotify_cli.client import get_client, get_market

NAME = "example"  # the word users type, e.g. "artist"
SUMMARY = "One line description shown by `help`"


def register(subparsers):
    parser = subparsers.add_parser(NAME, help=SUMMARY, description=SUMMARY)
    parser.add_argument("query", help="what to look up")
    parser.add_argument("-n", "--limit", type=int, default=5,
                        help="number of results (max 10)")
    parser.set_defaults(func=run)


def run(args):
    sp = get_client()
    # Spotify API docs: https://developer.spotify.com/documentation/web-api
    # Note: new Development Mode apps allow at most 10 search results.
    result = sp.search(q=args.query, type="track",
                       limit=min(args.limit, 10), market=get_market())
    rows = [
        [t["name"], display.names(t["artists"]), display.duration(t["duration_ms"])]
        for t in result["tracks"]["items"]
    ]
    display.table(rows, ["Track", "Artist", "Length"])
    return 0
