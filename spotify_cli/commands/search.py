"""`search`: search Spotify for tracks, artists or albums by name.

Example:
    spotify-cli search "hello"
    spotify-cli search "Taylor Swift" --type artist
    spotify-cli search "1989" -t album -n 5

Spotify API endpoint used:
    GET /search   -> one request per command
"""

import argparse
import re
import unicodedata

from rich.console import Console
from rich.markup import escape
from rich.table import Table

from spotify_cli import display
from spotify_cli.client import get_client, get_market

NAME = "search"
SUMMARY = 'Search for tracks, artists or albums, e.g. search "hello"'

TYPES = ("track", "artist", "album")
MAX_RESULTS = 10  # Development Mode apps get at most 10 results per search

console = Console()


def result_limit(value):
    """Check the -n/--limit value: a whole number from 1 to MAX_RESULTS."""
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' is not a number")
    if number < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return number


def register(subparsers):
    """Add the `search` command and its options to the main parser."""
    parser = subparsers.add_parser(
        NAME, help=SUMMARY, description=SUMMARY,
        epilog='Example: search "Taylor Swift" --type artist -n 5')
    parser.add_argument("query", nargs="+",
                        help="words to search for (quotes are optional)")
    parser.add_argument("-t", "--type", choices=TYPES, default="track",
                        help="what to search for: track, artist or album (default track)")
    parser.add_argument("-n", "--limit", type=result_limit, default=MAX_RESULTS,
                        help=f"number of results, 1-{MAX_RESULTS} (default {MAX_RESULTS})")
    parser.set_defaults(func=run)


def normalize(text):
    """Make text easy to compare: lower case, no accents, no punctuation.

    e.g. "Beyoncé" -> "beyonce", "Don't Stop" -> "dont stop"
    """
    text = unicodedata.normalize("NFKD", text.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^\w\s]", "", text)


def matches(item, words, kind):
    """True if every word the user typed appears in the result.

    Spotify search is fuzzy and almost always returns something, even for
    nonsense like "zzqq". We look for the words in the name, the artists
    and (for tracks) the album name, ignoring case, accents and punctuation.
    """
    text = item["name"]
    if kind != "artist":
        text += " " + display.names(item["artists"])
    if kind == "track":
        text += " " + item["album"]["name"]
    text = normalize(text)
    return all(word in text for word in words)


def remove_duplicates(items, kind):
    """Drop results that look the same to the user.

    Spotify often returns the same song twice (e.g. from the single and from
    the album). We keep the first one of each name + artist.
    Returns (unique items, number removed).
    """
    seen = set()
    unique = []
    for item in items:
        if kind == "artist":
            key = item["name"].casefold()
        else:
            key = (item["name"].casefold(), display.names(item["artists"]).casefold())
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique, len(items) - len(unique)


def track_table(tracks):
    """Build a table of tracks: title, artist, album, length."""
    table = Table()
    table.add_column("#", justify="right", style="dim")
    table.add_column("Title", style="cyan")
    table.add_column("Artist")
    table.add_column("Album")
    table.add_column("Length", justify="right")
    for number, track in enumerate(tracks, start=1):
        # escape() stops names like "[/x]" being read as Rich markup
        title = escape(track["name"]) + (" [red](E)[/red]" if track.get("explicit") else "")
        table.add_row(str(number), title, escape(display.names(track["artists"])),
                      escape(track["album"]["name"]), display.duration(track["duration_ms"]))
    return table


def artist_table(artists):
    """Build a table of artists: name and Spotify link."""
    table = Table()
    table.add_column("#", justify="right", style="dim")
    table.add_column("Artist", style="cyan")
    table.add_column("Spotify link", overflow="fold")
    for number, artist in enumerate(artists, start=1):
        link = artist.get("external_urls", {}).get("spotify", "-")
        table.add_row(str(number), escape(artist["name"]), escape(link))
    return table


def album_table(albums):
    """Build a table of albums: title, artist, type, year, number of tracks."""
    table = Table()
    table.add_column("#", justify="right", style="dim")
    table.add_column("Album", style="cyan")
    table.add_column("Artist")
    table.add_column("Type")
    table.add_column("Year")
    table.add_column("Tracks", justify="right")
    for number, album in enumerate(albums, start=1):
        table.add_row(str(number), escape(album["name"]), escape(display.names(album["artists"])),
                      album["album_type"].title(), album["release_date"][:4],
                      str(album.get("total_tracks", "-")))
    return table


TABLES = {"track": track_table, "artist": artist_table, "album": album_table}
NEXT_STEP = {  # tells the user which command shows more details
    "track": "Tip: use `track \"<title>\"` to see more about a song.",
    "artist": "Tip: use `artist \"<name>\"` to see an artist's info and albums.",
    "album": "Tip: use `album \"<title>\"` to see an album's track list.",
}


def run(args):
    """Run `search`: one search request, remove duplicates, print a table."""
    query = " ".join(args.query).strip()
    if not query:
        console.print('[red]Please type something to search for, e.g. search "hello"[/red]')
        return 1
    if args.limit > MAX_RESULTS:
        console.print(f"[yellow]Spotify allows at most {MAX_RESULTS} results, "
                      f"so using -n {MAX_RESULTS}.[/yellow]")
        args.limit = MAX_RESULTS

    sp = get_client()
    # Always ask for MAX_RESULTS (still one request) so that after filtering
    # and removing duplicates we can usually still show -n results.
    result = sp.search(q=query, type=args.type, limit=MAX_RESULTS, market=get_market())
    items = [item for item in result[args.type + "s"]["items"] if item]  # skip empty slots
    if ":" not in query:  # skip the filter for Spotify syntax like artist:queen
        words = normalize(query).split()
        items = [item for item in items if matches(item, words, args.type)]

    if not items:
        console.print(f"[yellow]No {args.type}s found for \"{escape(query)}\".[/yellow] "
                      "Check the spelling or try another --type.")
        return 1

    items, removed = remove_duplicates(items, args.type)
    items = items[:args.limit]
    table = TABLES[args.type](items)
    table.title = f"{args.type.title()}s matching \"{escape(query)}\""
    console.print(table)

    summary = f"Showing {len(items)} {args.type}(s)"
    if removed:
        summary += f" ({removed} duplicate(s) hidden)"
    console.print(summary)
    console.print(f"[dim]{NEXT_STEP[args.type]}[/dim]")
    return 0
