"""`album`: show an album's details, its track list and total length.

Example:
    spotify-cli album "Abbey Road"
    spotify-cli album "Greatest Hits" --artist Queen

Spotify API endpoints used:
    GET /search                 -> find albums whose name matches
    GET /albums/{id}            -> album details
    GET /albums/{id}/tracks     -> the next pages, only for albums with more than 50 tracks
"""

import re
import sys

import questionary
from rich import box
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from spotify_cli import display
from spotify_cli.client import get_client, get_market

NAME = "album"
SUMMARY = "Show an album's tracks and total length"
MAX_CHOICES = 5  # how many matching albums to offer the user
CANCEL = -1  # value of the Cancel choice in the album picker

console = Console()
err_console = Console(stderr=True)  # for error messages

# Christmas colours, shared by the album menu, the album panel and the track table
RED = "#E23D28"
GREEN = "#2FA84F"
GOLD = "#F8B229"
GREY = "#9E9E9E"
SNOW = "#FFFFFF"

# The menu can only show the 256-colour palette, so it uses the nearest
# palette colours (otherwise the red highlight bar turns orange).
MENU_RED = "#D70000"
MENU_GREEN = "#00AF5F"
MENU_GOLD = "#FFAF00"
ORNAMENTS = "❄✦❅★"  # repeated along the garland lines

MENU_STYLE = questionary.Style([
    ("qmark", f"fg:{MENU_GOLD} bold"),
    ("question", "bold"),
    ("instruction", f"fg:{GREY} italic"),
    ("pointer", f"fg:{MENU_GOLD} bold"),
    ("highlighted", f"fg:{SNOW} bg:{MENU_RED} bold"),
    ("text", f"fg:{MENU_GREEN}"),
    ("separator", f"fg:{MENU_GOLD}"),
    ("answer", f"fg:{MENU_GREEN} bold"),
])


def register(subparsers):
    """Add the `album` command and its options to the command-line parser."""
    parser = subparsers.add_parser(NAME, help=SUMMARY, description=SUMMARY)
    parser.add_argument("name", nargs="+",
                        help='album name to search for, e.g. "Merry Christmas"')
    parser.add_argument("-a", "--artist",
                        help="artist name, to pick the right album when many share a name "
                             "(use quotes for names with spaces)")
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


def garland(length=24):
    """A line of snowflakes and stars in red, gold and green, like Christmas lights."""
    line = Text()
    colours = (RED, GOLD, GREEN)
    for i in range(length):
        line.append(ORNAMENTS[i % len(ORNAMENTS)] + " ", style=f"bold {colours[i % 3]}")
    return line


def choose_album(albums, name):
    """Show the matching albums in a numbered menu and let the user pick one.

    Move with the arrow keys or press a number, then press Enter.
    Returns the chosen album, or None if the user picks Cancel or presses Ctrl+C.
    """
    if len(albums) == 1 or not sys.stdin.isatty():
        return albums[0]

    header = (f"🎅 [bold {GOLD}]Found {len(albums)} albums for[/] "
              f"[bold {SNOW}]\"{escape(name)}\"[/] 🎄")
    console.print(garland())
    console.print(Panel(header,
                        subtitle=f"[{GREEN}]❄ pick one to unwrap ❄[/]",
                        box=box.DOUBLE,
                        border_style=RED,
                        padding=(0, 2),
                        expand=False))

    name_width = max(len(album["name"]) for album in albums)
    artist_width = max(len(display.names(album["artists"])) for album in albums)
    choices = []
    for number, album in enumerate(albums):
        year = album["release_date"][:4]
        artists = display.names(album["artists"]).ljust(artist_width)
        title = f"🎁 {album['name'].ljust(name_width)}  {year}  {artists} "
        choices.append(questionary.Choice(title=title, value=number))
    choices.append(questionary.Separator("   ❄ ─────── ✦ ─────── ❄ ─────── ✦"))
    choices.append(questionary.Choice(title="✖  Cancel", value=CANCEL, shortcut_key="0"))

    answer = questionary.select(
        "Which present would you like to unwrap?",
        choices=choices,
        instruction=f"(↑ ↓ or 1-{len(albums)}, then Enter)",
        qmark="★",
        pointer="➤",
        use_shortcuts=True,
        use_jk_keys=False,
        style=MENU_STYLE,
    ).ask()
    if answer is None or answer == CANCEL:
        return None
    return albums[answer]


def get_all_tracks(sp, album):
    """Return every track of an album.

    The album from GET /albums/{id} already holds the first 50 tracks,
    so we only ask GET /albums/{id}/tracks for the next pages of bigger albums.
    """
    page = album["tracks"]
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
    """Print the album's details and total length in a Christmas-style Rich panel."""
    total_ms = sum(track["duration_ms"] for track in tracks)
    lines = [
        f"[bold {GREEN}]Artist:[/] {escape(display.names(album['artists']))}",
        f"[bold {GREEN}]Type:[/] {album['album_type'].title()}   "
        f"[bold {GREEN}]Released:[/] {album['release_date']}",
        f"[bold {GREEN}]Tracks:[/] {len(tracks)}   "
        f"[bold {GREEN}]Total length:[/] [bold {GOLD}]{total_length(total_ms)}[/]",
    ]
    link = album["external_urls"].get("spotify")
    if link:
        lines.append(f"[bold {GREEN}]Spotify:[/] {link}")
    console.print(garland())
    console.print(Panel("\n".join(lines),
                        title=f"🎄 [bold {GOLD}]{escape(album['name'])}[/] 🎄",
                        subtitle=f"[{SNOW}]❄ Merry Christmas ❄[/]",
                        box=box.DOUBLE,
                        border_style=RED,
                        padding=(1, 2),
                        expand=False))


def show_tracks(tracks):
    """Print the album's tracks in a Rich table with a total row at the bottom."""
    many_discs = any(track["disc_number"] > 1 for track in tracks)
    total_ms = sum(track["duration_ms"] for track in tracks)
    table = Table(title=f"🎁 [bold {RED}]Tracklist[/] 🎁",
                  box=box.ROUNDED,
                  border_style=GREEN,
                  header_style=f"bold {RED}",
                  footer_style=f"bold {GOLD}",
                  row_styles=["", "on #13261A"],
                  show_footer=True)
    table.add_column("#", justify="right", style=GOLD)
    table.add_column("Title", style="bold", footer="Total")
    table.add_column("Artist", style=GREEN)
    table.add_column("Length", justify="right", style=GOLD,
                     footer=display.duration(total_ms))
    for track in tracks:
        number = str(track["track_number"])
        if many_discs:
            number = f"{track['disc_number']}-{number}"
        table.add_row(number, escape(track["name"]),
                      escape(display.names(track["artists"])),
                      display.duration(track["duration_ms"]))
    console.print(table)
    console.print(garland())
    console.print(f"🎅 [bold {RED}]Ho ho ho![/] [{SNOW}]Happy listening and Merry Christmas![/]")


def run(args):
    """Find the album the user asked for, let them pick one, and show its tracks."""
    name = " ".join(args.name).strip()
    if not name:
        err_console.print('[bold red]Please give an album name, e.g. album "Merry Christmas"[/]')
        return 1

    sp = get_client()
    albums = find_albums(sp, name, args.artist)
    if not albums:
        print(f"No album found for '{name}'.", file=sys.stderr)
        return 1

    chosen = choose_album(albums, name)
    if chosen is None:
        print("No album selected. Tip: add --artist to narrow the search.")
        return 0

    album = sp.album(chosen["id"], market=get_market())
    tracks = get_all_tracks(sp, album)
    console.print()
    show_album(album, tracks)
    show_tracks(tracks)
    return 0
