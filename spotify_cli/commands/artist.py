"""`artist`: show an artist's info, a summary of their releases, and their albums.

Example:
    spotify-cli artist "Taylor Swift"
    spotify-cli artist "BTS" -n 10 --type album,single

Spotify API endpoints used:
    GET /search                 -> find the artist's id from a name (find_id)
    GET /artists/{id}           -> artist details
    GET /artists/{id}/albums    -> the artist's albums
"""

import argparse

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from spotify_cli.client import get_client, get_market

NAME = "artist"
SUMMARY = "Show an artist's info and albums, e.g. artist \"Taylor Swift\""

ALBUM_TYPES = ("album", "single", "appears_on", "compilation")
SUMMARY_TYPES = ("album", "single", "compilation")  # counted in the summary
MAX_ALBUMS = 10  # Development Mode apps get at most 10 results per request

console = Console()


def album_limit(value):
    """Check the -n/--limit value: a whole number from 1 to MAX_ALBUMS."""
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' is not a number")
    if not 1 <= number <= MAX_ALBUMS:
        raise argparse.ArgumentTypeError(f"must be between 1 and {MAX_ALBUMS}")
    return number


def album_types(value):
    """Check the --type value, e.g. 'album,single'. Returns it in API format."""
    types = [t.strip().lower() for t in value.split(",") if t.strip()]
    wrong = [t for t in types if t not in ALBUM_TYPES]
    if not types or wrong:
        raise argparse.ArgumentTypeError(
            f"choose from {', '.join(ALBUM_TYPES)} (comma-separated)")
    return ",".join(types)


def register(subparsers):
    """Add the `artist` command and its options to the main parser."""
    parser = subparsers.add_parser(
        NAME, help=SUMMARY, description=SUMMARY,
        epilog='Example: artist "Taylor Swift" -n 10 --type album,single')
    parser.add_argument("name", nargs="+",
                        help="artist name to look up (quotes are optional)")
    parser.add_argument("-n", "--limit", type=album_limit, default=MAX_ALBUMS,
                        help=f"number of albums to show, 1-{MAX_ALBUMS} "
                             f"(default {MAX_ALBUMS})")
    parser.add_argument("-t", "--type", type=album_types, default="album,single",
                        help="kinds of releases to show, comma-separated: "
                             f"{', '.join(ALBUM_TYPES)} (default album,single)")
    parser.set_defaults(func=run)


def find_id(sp, name):
    """Search Spotify for an artist by name and return their Spotify id.

    An artist whose name matches exactly (ignoring case) is preferred,
    otherwise the top search result is used. Returns None if nothing is found.
    """
    result = sp.search(q=name, type="artist", limit=10, market=get_market())
    artists = result["artists"]["items"]
    if not artists:
        return None
    for artist in artists:
        if artist["name"].lower() == name.lower():
            return artist["id"]
    return artists[0]["id"]


def summarize(sp, artist_id):
    """Count an artist's releases and find their first and latest release.

    Spotify lists each release type newest first, so for every type we ask
    for only the first item (newest, plus the total count) and the last item
    (oldest). That is 2 small requests per type, even for huge catalogues.
    Each type is asked for on its own because mixing types in one request
    can skip releases when paging.

    Returns a dict: counts per type, first_year, last_year, latest (release).
    """
    counts = {}
    oldest_dates = []
    newest = []
    for group in SUMMARY_TYPES:
        first = sp.artist_albums(artist_id, include_groups=group,
                                 country=get_market(), limit=1)
        total = first["total"]
        counts[group] = total
        if not total or not first["items"]:
            continue
        newest.append(first["items"][0])
        last = sp.artist_albums(artist_id, include_groups=group,
                                country=get_market(), limit=1, offset=total - 1)
        items = last["items"] or first["items"]
        oldest_dates.append(items[0]["release_date"])

    latest = max(newest, key=lambda a: a["release_date"]) if newest else None
    return {
        "counts": counts,
        "first_year": min(oldest_dates)[:4] if oldest_dates else None,
        "last_year": latest["release_date"][:4] if latest else None,
        "latest": latest,
    }


def show_artist(artist, summary):
    """Print the artist's details and release summary in a Rich panel."""
    lines = []
    genres = ", ".join(artist.get("genres") or [])
    if genres:  # Development Mode apps usually get no genres, so hide if empty
        lines.append(f"[bold]Genres:[/bold] {genres}")

    counts = summary["counts"]
    lines.append("   ".join(f"[bold]{group.title()}s:[/bold] {counts.get(group, 0)}"
                            for group in SUMMARY_TYPES))
    if summary["latest"]:
        latest = summary["latest"]
        lines.append(f"[bold]Active:[/bold] {summary['first_year']} - "
                     f"{summary['last_year']}   [bold]Latest:[/bold] "
                     f"{latest['name']} ({latest['release_date']})")
    else:
        lines.append("[bold]Active:[/bold] -   [bold]Latest:[/bold] -")

    link = artist.get("external_urls", {}).get("spotify", "-")
    lines.append(f"[bold]Spotify:[/bold] {link}")
    console.print(Panel("\n".join(lines),
                        title=f"[bold green]{artist['name']}[/bold green]",
                        expand=False))


def show_albums(albums, artist_name):
    """Print the artist's albums in a Rich table."""
    if not albums:
        console.print(f"[yellow]{artist_name} has no releases of this type.[/yellow]")
        return
    table = Table(title=f"Releases by {artist_name}")
    table.add_column("#", justify="right", style="dim")
    table.add_column("Title", style="cyan")
    table.add_column("Type")
    table.add_column("Released")
    table.add_column("Tracks", justify="right")
    for number, album in enumerate(albums, start=1):
        table.add_row(str(number), album["name"], album["album_type"].title(),
                      album.get("release_date", "-"),
                      str(album.get("total_tracks", "-")))
    console.print(table)


def run(args):
    """Run `artist`: find the artist, then show their info and albums."""
    name = " ".join(args.name).strip()
    if not name:
        console.print("[red]Please give an artist name, e.g. artist \"Taylor Swift\"[/red]")
        return 1

    sp = get_client()
    artist_id = find_id(sp, name)
    if artist_id is None:
        console.print(f"[red]No artist found for \"{name}\".[/red] "
                      "Check the spelling and try again.")
        return 1

    artist = sp.artist(artist_id)
    albums = sp.artist_albums(artist_id, include_groups=args.type,
                              country=get_market(), limit=args.limit)
    if artist["name"].lower() != name.lower():
        # Spotify search is fuzzy, so tell the user it is only the closest match
        console.print(f"[yellow]No exact match for \"{name}\", "
                      f"showing the closest result: {artist['name']}[/yellow]")
    show_artist(artist, summarize(sp, artist_id))
    show_albums(albums["items"], artist["name"])
    return 0
