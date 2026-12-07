"""`album`: show an album's details, its track list and total length."""

import re
import sys

from spotify_cli import display
from spotify_cli.client import get_client, get_market

NAME = "album"
SUMMARY = "Show an album's tracks and total length"
MAX_CHOICES = 5  # how many matching albums to offer the user


def register(subparsers):
    """Add the `album` command and its options to the command-line parser."""
    parser = subparsers.add_parser(NAME, help=SUMMARY, description=SUMMARY)
    parser.add_argument("name", help='album name to search for, e.g. "Merry Christmas"')
    parser.add_argument("-a", "--artist",
                        help="artist name, to pick the right album when many share a name")
    parser.set_defaults(func=run)


def base_name(title):
    """Album name without edition notes, e.g. 'abbey road (remastered 2009)' -> 'abbey road'."""
    title = re.sub(r"\(.*?\)|\[.*?\]", "", title)  # "abbey road (remastered 2009)" → "abbey road "
    title = title.split(" - ")[0]  # "thriller - 25th anniversary" → "thriller "
    return title.strip()


def find_albums(sp, name, artist=None):
    """Search Spotify and return up to 5 albums whose name matches what the user typed.

    Spotify search is fuzzy and almost always returns something, so we check
    the names ourselves. Exact names (ignoring edition notes) come first, then
    names that contain what the user typed. An empty list means not found.
    """
    query = name
    if artist:
        query += f" artist:{artist}"
    result = sp.search(q=query, type="album", limit=10, market=get_market())
    items = result["albums"]["items"]

    wanted = name.casefold()
    exact = []
    partial = []
    for item in items:
        title = item["name"].casefold()
        if title == wanted or base_name(title) == wanted:
            exact.append(item)
        elif wanted in title:
            partial.append(item)
    return (exact + partial)[:MAX_CHOICES]


def choose_album(albums):
    """Show the matching albums and ask the user to pick one.

    Returns the chosen album, or None if the user types 0 to cancel.
    """
    if len(albums) == 1 or not sys.stdin.isatty():
        return albums[0]

    print(f"Top {len(albums)} matches:")
    rows = []
    for number, album in enumerate(albums, start=1):
        year = album["release_date"][:4]
        rows.append([number, album["name"], display.names(album["artists"]), year])
    display.table(rows, ["#", "Album", "Artist", "Year"])

    while True:
        answer = input(f"Choose 1-{len(albums)}, or 0 to cancel [1]: ").strip()
        if answer == "":
            return albums[0]
        if answer == "0":
            return None
        if answer.isdigit() and 1 <= int(answer) <= len(albums):
            return albums[int(answer) - 1]
        print(f"Please type a number from 0 to {len(albums)}.")


def run(args):
    """Find the album the user asked for, let them pick one, and print its details."""
    sp = get_client()
    albums = find_albums(sp, args.name, args.artist)
    if not albums:
        print(f"No album found for '{args.name}'.", file=sys.stderr)
        return 1

    chosen = choose_album(albums)
    if chosen is None:
        print("No album selected. Tip: add --artist to narrow the search.")
        return 0

    album = sp.album(chosen["id"], market=get_market())
    print()
    print(album["name"], "-", display.names(album["artists"]))
    url = album["external_urls"].get("spotify")
    if url:
        print(url)
    return 0
