"""`album`: show an album's details, its track list and total length.

Example:
    spotify-cli album "Abbey Road"
    spotify-cli album "Greatest Hits" --artist Queen

Spotify API endpoints used:
    GET /search                 -> find albums whose name matches
    GET /albums/{id}            -> album details
    GET /albums/{id}/tracks     -> every track of the album (page by page)
"""

import re
import sys

from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

from spotify_cli import display
from spotify_cli.client import get_client, get_market

NAME = "album"
SUMMARY = "Show an album's tracks and total length"
MAX_CHOICES = 5  # how many matching albums to offer the user
PAGE_SIZE = 50  # Spotify sends at most 50 tracks per request

console = Console()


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
    title = title.split(" - ")[0]  # "thriller - 25th anniversary" → "thriller"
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


def get_all_tracks(sp, album_id):
    """Return every track of an album.

    Spotify sends the tracks in pages of up to 50, so we keep asking for
    the next page until there is none left (big box sets have 100+ tracks).
    """
    page = sp.album_tracks(album_id, limit=PAGE_SIZE, market=get_market())
    tracks = page["items"]
    while page["next"]:
        page = sp.next(page)
        tracks.extend(page["items"])
    return tracks


def total_length(ms):
    """Total time in words like the Spotify app, e.g. '47 min 23 sec' or '1 hr 5 min'."""
    seconds = ms // 1000
    hours, seconds = divmod(seconds, 3600)
    minutes, seconds = divmod(seconds, 60)
    if hours:
        return f"{hours} hr {minutes} min"
    return f"{minutes} min {seconds} sec"


def show_album(album, tracks):
    """Print the album's details and total length in a Rich panel."""
    total_ms = sum(track["duration_ms"] for track in tracks)
    lines = [
        f"[bold]Artist:[/bold] {escape(display.names(album['artists']))}",
        f"[bold]Type:[/bold] {album['album_type'].title()}   "
        f"[bold]Released:[/bold] {album['release_date']}",
        f"[bold]Tracks:[/bold] {len(tracks)}   "
        f"[bold]Total length:[/bold] {total_length(total_ms)}",
    ]
    link = album["external_urls"].get("spotify")
    if link:
        lines.append(f"[bold]Spotify:[/bold] {link}")
    console.print(Panel("\n".join(lines),
                        title=f"[bold green]{escape(album['name'])}[/bold green]",
                        expand=False))


def show_tracks(tracks):
    """Print the album's tracks in a Rich table."""
    many_discs = any(track["disc_number"] > 1 for track in tracks)
    table = Table()
    table.add_column("#", justify="right", style="dim")
    table.add_column("Title", style="cyan")
    table.add_column("Artist")
    table.add_column("Length", justify="right")
    for track in tracks:
        number = str(track["track_number"])
        if many_discs:
            number = f"{track['disc_number']}-{number}"
        table.add_row(number, escape(track["name"]),
                      escape(display.names(track["artists"])),
                      display.duration(track["duration_ms"]))
    console.print(table)


def run(args):
    """Find the album the user asked for, let them pick one, and show its tracks."""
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
    tracks = get_all_tracks(sp, album["id"])
    console.print()
    show_album(album, tracks)
    show_tracks(tracks)
    return 0