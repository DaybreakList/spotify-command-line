"""`help`: show available commands, or details of one command."""

NAME = "help"
SUMMARY = "Show available commands, or `help <command>` for details"


def register(subparsers):
    parser = subparsers.add_parser(NAME, help=SUMMARY, add_help=False)
    parser.add_argument("topic", nargs="?", help="command to show details for")
    parser.set_defaults(func=run)


def run(args):
    subparsers = next(a for a in args.parser._actions if a.dest == "command")
    commands = subparsers.choices  # name -> parser

    if args.topic:
        if args.topic not in commands:
            print(f"Unknown command: {args.topic}\n")
        else:
            commands[args.topic].print_help()
            return 0

    print("Spotify CLI - explore Spotify music and podcasts\n")
    print("Usage: spotify-cli <command> [options]\n")
    print("Commands:")
    width = max(len(name) for name in commands)
    for action in subparsers._choices_actions:
        print(f"  {action.dest.ljust(width)}  {action.help}")
    print("\nRun `help <command>` to see the options of a command.")
    return 0
