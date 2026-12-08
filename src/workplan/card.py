"""The board as a picture: a 1200x630 SVG of a repository's backlog, its
workplans in progress and those merged.

render() takes plain values and returns the SVG text; it reads and
writes nothing. The colours and font stacks are the page's (web/app.css).
An SVG shown through <img> loads no fonts, so the text falls back to the
fonts the viewer has.
"""

WIDTH, HEIGHT = 1200, 630
SHOWN = 5                       # cards per column; the rest are counted

PAPER, SHEET, CARD = "#f3f4f1", "#fbfbf9", "#ffffff"
INK, MUTED, RULE = "#1e2a24", "#5e6b63", "#cbd2cc"
PLAN, WORK, DONE = "#8a8f7a", "#b07d2b", "#3d7a4f"

SERIF = "'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, 'DejaVu Serif', serif"
SANS = "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', 'DejaVu Sans', sans-serif"
MONO = "ui-monospace, 'SFMono-Regular', Menlo, Consolas, 'DejaVu Sans Mono', monospace"

MARGIN, GAP, TOP = 48, 24, 150
COLUMN = (WIDTH - 2 * MARGIN - 2 * GAP) // 3


def escape(value: str) -> str:
    """Text safe in an SVG element or attribute; xml.sax.saxutils would
    load urllib, which the startup test keeps out of the command."""
    return (value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def clip(text: str, length: int) -> str:
    """The text on one line, cut to length with '...' when longer."""
    text = " ".join(text.split())
    return text if len(text) <= length else text[: length - 3].rstrip() + "..."


def text(x: int, y: int, value: str, font: str, size: int, fill: str,
         anchor: str = "start", weight: str = "normal") -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{escape(font)}" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}">{escape(value)}</text>')


def column(x: int, title: str, colour: str, titles: list[str]) -> list[str]:
    """One column: its heading and count, then up to SHOWN cards."""
    bottom = HEIGHT - 70
    out = [
        f'<rect x="{x}" y="{TOP}" width="{COLUMN}" height="{bottom - TOP}" rx="10" '
        f'fill="{SHEET}" stroke="{RULE}"/>',
        f'<rect x="{x}" y="{TOP}" width="{COLUMN}" height="6" rx="3" fill="{colour}"/>',
        text(x + 20, TOP + 44, title, SANS, 24, INK, weight="600"),
        text(x + COLUMN - 20, TOP + 44, str(len(titles)), MONO, 24, colour, anchor="end"),
    ]
    y = TOP + 66
    for name in titles[:SHOWN]:
        out += [
            f'<rect x="{x + 16}" y="{y}" width="{COLUMN - 32}" height="52" rx="6" '
            f'fill="{CARD}" stroke="{RULE}"/>',
            f'<rect x="{x + 16}" y="{y}" width="5" height="52" rx="2" fill="{colour}"/>',
            text(x + 34, y + 33, clip(name, 27), SANS, 20, INK),
        ]
        y += 62
    if len(titles) > SHOWN:
        out.append(text(x + 20, y + 22, f"+ {len(titles) - SHOWN} more", SANS, 18, MUTED))
    return out


def render(label: str, backlog: list[str], active: list[str], merged: list[str],
           day: str) -> str:
    """The card. label is OWNER/NAME or NAME; merged is newest first; day
    is the date the card shows, as YYYY-MM-DD."""
    name = label.rsplit("/", 1)[-1]
    summary = (f"{label}: {len(backlog)} in the backlog, {len(active)} in progress, "
               f"{len(merged)} merged, as of {day}")
    xs = [MARGIN + n * (COLUMN + GAP) for n in range(3)]
    parts = [
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{PAPER}"/>',
        text(MARGIN, 78, clip(name, 40), SERIF, 44, INK),
        text(MARGIN, 118, clip(label, 60), MONO, 24, MUTED),
        text(WIDTH - MARGIN, 78, "workplan board", SANS, 22, MUTED, anchor="end"),
        *column(xs[0], "Backlog", PLAN, backlog),
        *column(xs[1], "In progress", WORK, active),
        *column(xs[2], "Merged", DONE, merged),
        text(MARGIN, HEIGHT - 28, "workplan.bayis.co.uk", MONO, 20, INK),
        text(WIDTH - MARGIN, HEIGHT - 28, f"as of {day}", SANS, 18, MUTED, anchor="end"),
    ]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
            f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img">\n'
            f"<title>{escape(summary)}</title>\n" + "\n".join(parts) + "\n</svg>\n")
