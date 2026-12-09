"""`list`: show the types of data this app can get from Spotify."""

from spotify_cli import display

NAME = "list"
SUMMARY = "List the types of data this app provides"

# Each data type Spotify offers and what it contains.
CATEGORIES = [
    ("track", "A song: name, artists, album, length, explicit flag"),
    ("artist", "A musician or band: name, genres, albums and singles"),
    ("album", "An album or single: release date, label, track list"),
    ("playlist", "A public playlist: owner, description, tracks"),
    ("show", "A podcast: publisher, description, episodes"),
    ("episode", "A podcast episode: release date, length, description"),
    ("audiobook", "An audiobook: authors, narrators, chapters"),
]


def register(subparsers):
    parser = subparsers.add_parser(NAME, help=SUMMARY, description=SUMMARY)
    parser.set_defaults(func=run)


def run(args):
    print("Types of data available from Spotify:\n")
    display.table(CATEGORIES, ["Type", "What you get"])
    print("\nRun `help` to see which commands use each type.")
    return 0
