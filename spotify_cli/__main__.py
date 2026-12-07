"""Lets you run the app with: python -m spotify_cli <command>"""

import sys

from spotify_cli.cli import main

if __name__ == "__main__":
    sys.exit(main())
