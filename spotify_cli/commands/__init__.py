"""All commands of the app.

To add a feature:
  1. Copy _template.py to a new file, e.g. search.py, and edit it.
  2. Import it below and add it to COMMANDS.
The order of COMMANDS is the order shown by `help`.
"""

from spotify_cli.commands import check, help, list
from spotify_cli.commands import artist, check, help

COMMANDS = [
    help,
    list,
    check,
    artist,
    # Members: add your feature module here, e.g. search, artist, album ...
]
