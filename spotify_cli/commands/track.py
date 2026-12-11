"""`track`: show details of a song.

Example:
    spotify-cli track "Yellow"
    spotify-cli track "Yellow" --artist Coldplay

Spotify API endpoints used:
    GET /search   -> find the track (the result already holds its details)
"""

import argparse

from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

from spotify_cli import display
from spotify_cli.client import get_client, get_market

NAME = "track"
SUMMARY = 'Show details of a song, e.g. track "Yellow" --artist Coldplay'
MAX_RESULTS = 10  # Development Mode apps get at most 10 search results

console = Console()


def result_limit(value):
    """Check the -n/--limit value: a whole number from 1 to MAX_RESULTS."""
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' is not a number")
    if not 1 <= number <= MAX_RESULTS:
        raise argparse.ArgumentTypeError(f"must be between 1 and {MAX_RESULTS}")
    return number


def register(subparsers):
    """Add the `track` command and its options to the main parser."""
    parser = subparsers.add_parser(
        NAME, help=SUMMARY, description=SUMMARY,
        epilog='Example: track "Yellow" --artist Coldplay')
    parser.add_argument("title", nargs="+",
                        help="song title to look up (quotes are optional)")
    parser.add_argument("-a", "--artist",
                        help="only match songs by this artist (use quotes for names with spaces)")
    parser.add_argument("-n", "--limit", type=result_limit, default=5,
                        help=f"number of other matches to list, 1-{MAX_RESULTS} (default 5)")
    parser.set_defaults(func=run)


def search_tracks(sp, title, artist=None):
    """Search Spotify for songs and return the list of matches (may be empty)."""
    title = title.replace('"', " ")
    query = f'track:"{title}"'
    if artist:
        artist = artist.replace('"', " ")
        query += f' artist:"{artist}"'
    result = sp.search(q=query, type="track",
                       limit=MAX_RESULTS, market=get_market())
    return result["tracks"]["items"]


def pick_best(tracks, title):
    """Prefer a song whose title matches exactly (ignore case), else the first."""
    for track in tracks:
        if track["name"].lower() == title.lower():
            return track
    return tracks[0]


def show_track(track):
    """Print one song's details in a Rich panel."""
    album = track.get("album") or {}
    lines = [
        f"[bold]Artist:[/bold] {escape(display.names(track.get('artists')))}",
        f"[bold]Album:[/bold] {escape(album.get('name', '-'))}",
        f"[bold]Released:[/bold] {album.get('release_date', '-')}",
        f"[bold]Length:[/bold] {display.duration(track.get('duration_ms'))}",
    ]
    if track.get("track_number") is not None and album.get("total_tracks"):
        disc = track.get("disc_number") or 1
        if disc > 1:  # numbering restarts on each disc, so "of <total>" would be wrong
            position = f"disc {disc}, track {track['track_number']}"
        else:
            position = f"track {track['track_number']} of {album['total_tracks']}"
        lines.append(f"[bold]Position:[/bold] {position}")
    if track.get("explicit"):
        lines.append("[bold]Explicit:[/bold] yes")
    link = (track.get("external_urls") or {}).get("spotify")
    if link:
        lines.append(f"[bold]Spotify:[/bold] {link}")
    console.print(Panel("\n".join(lines),
                        title=f"[bold green]{escape(track['name'])}[/bold green]",
                        expand=False))


def song_key(track):
    """What makes two results look like the same song: title and artists."""
    return (track["name"].casefold(),
            display.names(track.get("artists")).casefold())


def other_songs(tracks, chosen_id):
    """Drop the chosen song and any repeats, keeping one per title and artist.

    Spotify often returns the same song several times (single, album,
    compilations), which would fill the table with identical rows.
    """
    seen = {song_key(t) for t in tracks if t["id"] == chosen_id}
    others = []
    for t in tracks:
        key = song_key(t)
        if key not in seen:
            seen.add(key)
            others.append(t)
    return others


def show_matches(tracks, chosen_id, limit):
    """Print other songs from the search in a table (skips the chosen one)."""
    others = other_songs(tracks, chosen_id)[:limit]
    if not others:
        return
    table = Table(title="Other matches")
    table.add_column("#", justify="right", style="dim")
    table.add_column("Title", style="cyan")
    table.add_column("Artist")
    table.add_column("Album")
    table.add_column("Length", justify="right")
    for number, t in enumerate(others, start=1):
        table.add_row(str(number), escape(t["name"]),
                      escape(display.names(t.get("artists"))),
                      escape((t.get("album") or {}).get("name", "-")),
                      display.duration(t.get("duration_ms")))
    console.print(table)


def run(args):
    """Run `track`: find the song, then show its details and other matches."""
    title = " ".join(args.title).strip()
    if not title:
        console.print('[red]Please give a song title, e.g. track "Yellow"[/red]')
        return 1

    sp = get_client()
    tracks = search_tracks(sp, title, args.artist)
    if not tracks:
        who = f" by \"{args.artist}\"" if args.artist else ""
        console.print(f"[red]No song found for \"{escape(title)}\"{escape(who)}.[/red] "
                      "Check the spelling and try again.")
        return 1

    best = pick_best(tracks, title)
    if best["name"].lower() != title.lower():
        console.print(f"[yellow]No exact match for \"{escape(title)}\", "
                      f"showing the closest match: \"{escape(best['name'])}\"[/yellow]")
    show_track(best)
    show_matches(tracks, best["id"], args.limit)
    return 0
