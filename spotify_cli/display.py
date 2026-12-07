"""Small helpers for printing results nicely. Shared by all features."""


def duration(ms):
    """Turn milliseconds into m:ss, e.g. 215000 -> '3:35'."""
    if ms is None:
        return "-"
    seconds = ms // 1000
    return f"{seconds // 60}:{seconds % 60:02d}"


def names(items):
    """Join the 'name' of each item, e.g. a list of artists -> 'A, B'."""
    return ", ".join(item["name"] for item in items or [])


def table(rows, headers):
    """Print rows as a simple aligned text table."""
    rows = [[str(cell) for cell in row] for row in rows]
    widths = [len(h) for h in headers]
    for row in rows:
        widths = [max(w, len(cell)) for w, cell in zip(widths, row)]
    line = "  ".join(h.ljust(w) for h, w in zip(headers, widths))
    print(line)
    print("-" * len(line))
    for row in rows:
        print("  ".join(cell.ljust(w) for cell, w in zip(row, widths)))
