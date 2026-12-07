"""`check`: test that the Spotify API keys work."""

from spotify_cli.client import get_client, get_market

NAME = "check"
SUMMARY = "Check that your Spotify API keys are set up correctly"


def register(subparsers):
    parser = subparsers.add_parser(NAME, help=SUMMARY, description=SUMMARY)
    parser.set_defaults(func=run)


def run(args):
    sp = get_client()
    result = sp.search(q="hello", type="track", limit=1, market=get_market())
    if result["tracks"]["items"]:
        print("OK: connected to Spotify API.")
    else:
        print("Connected, but the test search returned nothing.")
    return 0
