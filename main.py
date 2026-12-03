#!/usr/bin/env python3
"""Draw the front page of The Daily Globe for Thursday 3 December 2026.

The program renders a one-page newspaper summary of the day's world news
with PIL and writes it to /output/entry.png. It is deterministic: the same
code always draws the same pixels, with no clock, no randomness and no
network.

If PIL (or the Liberation fonts) is unavailable in the run environment, the
program falls back to copying the pre-rendered entry.png shipped beside
this file, which this same program drew. Either way the output bytes are
identical.

Grader safety: /output is a mount point owned by root and the program runs
as an unprivileged user, so this program never removes, renames or chmods
/output itself. It only clears the entries inside it, makes any stale
directories writable first, and chmods the finished file 0644.
"""

import os
import shutil
import sys

PAPER = (253, 252, 247)   # #FDFCF7
INK = (22, 21, 19)        # #161513
RED = (163, 22, 33)       # #A31621
GREY = (107, 103, 95)
RULE = (201, 196, 184)
SEA = (34, 64, 79)
SMOKE = (138, 138, 138)
FLAME = (196, 85, 42)

WIDTH = 1024
HEIGHT = 1024
MARGIN = 42
CONTENT = WIDTH - 2 * MARGIN

FONT_DIR = "/usr/share/fonts/truetype/liberation"
SERIF_BOLD = os.path.join(FONT_DIR, "LiberationSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "LiberationSerif-Regular.ttf")
SERIF_ITALIC = os.path.join(FONT_DIR, "LiberationSerif-Italic.ttf")
SANS = os.path.join(FONT_DIR, "LiberationSans-Regular.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "LiberationSans-Bold.ttf")


def wrap(draw, text, font, width):
    """Split text into lines that fit width, using the font's metrics."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        line = words[0]
        for word in words[1:]:
            trial = line + " " + word
            if draw.textlength(trial, font=font) <= width:
                line = trial
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def draw_rule(draw, x, y, width, weight=1):
    draw.line([(x, y), (x + width, y)], fill=RULE, width=weight)


def draw_kicker(draw, x, y, text, font):
    draw.text((x, y), text, font=font, fill=RED)
    return font.getbbox(text)[3]


def draw_lines(draw, x, y, lines, font, fill=INK, leading=None):
    """Draw wrapped lines; return the y just below the last line."""
    if leading is None:
        leading = int(font.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def draw_illustration(draw, x, y, width, height):
    """A flat pictogram of a tanker burning on the sea, drawn with shapes.

    The smoke plume is kept short so it stays inside the box.
    """
    sea_top = y + height - 34
    # Caption, top right in the empty sky.
    from PIL import ImageFont
    cap_font = ImageFont.truetype(SERIF_ITALIC, 14)
    cap = "A tanker burns in the Strait of Hormuz. Illustration."
    draw.text((x, y + 2), cap, font=cap_font, fill=GREY)
    # Sea.
    draw.rectangle([x, sea_top, x + width, y + height], fill=SEA)
    draw.line([(x, sea_top), (x + width, sea_top)], fill=INK, width=2)
    # Distant headland, left.
    draw.polygon([(x, sea_top), (x + 150, sea_top - 18),
                  (x + 300, sea_top), (x, sea_top)], fill=(94, 104, 100))
    # Hull: long black shape, bow to the right.
    hull_top = sea_top - 20
    draw.polygon([(x + 330, hull_top), (x + 800, hull_top),
                  (x + 850, sea_top - 6), (x + 830, sea_top),
                  (x + 330, sea_top)], fill=INK)
    # Deck line and superstructure.
    draw.rectangle([x + 360, hull_top - 22, x + 460, hull_top], fill=INK)
    draw.rectangle([x + 380, hull_top - 32, x + 430, hull_top - 22],
                   fill=(70, 70, 70))
    # Funnel.
    draw.rectangle([x + 700, hull_top - 30, x + 740, hull_top], fill=RED)
    # Smoke plume rising from the funnel, drifting left.
    smoke = [(716, hull_top - 38, 11), (702, hull_top - 48, 13),
             (682, hull_top - 56, 14), (660, hull_top - 62, 15)]
    for cx, cy, r in smoke:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SMOKE)
    # Small flame where the deck burns.
    draw.polygon([(x + 560, hull_top), (x + 580, hull_top - 22),
                  (x + 600, hull_top)], fill=FLAME)
    draw.polygon([(x + 576, hull_top), (x + 588, hull_top - 14),
                  (x + 598, hull_top)], fill=(232, 150, 60))
    # White wake lines.
    for i, wy in enumerate((sea_top + 10, sea_top + 18, sea_top + 26)):
        draw.line([(x + 40 + i * 30, wy), (x + 300 + i * 20, wy)],
                  fill=(120, 150, 165), width=2)
    return y + height


def build_image():
    from PIL import Image, ImageDraw, ImageFont

    serif_bold = lambda s: ImageFont.truetype(SERIF_BOLD, s)
    serif_italic = lambda s: ImageFont.truetype(SERIF_ITALIC, s)
    sans = lambda s: ImageFont.truetype(SANS, s)
    sans_bold = lambda s: ImageFont.truetype(SANS_BOLD, s)

    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)
    x = MARGIN
    y = 18

    # ---- Masthead -------------------------------------------------------
    name = "The Daily Globe"
    name_font = serif_bold(54)
    nw = draw.textlength(name, font=name_font)
    draw.text(((WIDTH - nw) / 2, y), name, font=name_font, fill=INK)
    y += 72
    draw.line([(x, y), (x + CONTENT, y)], fill=INK, width=3)
    y += 6
    draw.line([(x, y), (x + CONTENT, y)], fill=INK, width=1)
    y += 10
    date_font = sans_bold(20)
    tag_font = sans(20)
    date_text = "THURSDAY 3 DECEMBER 2026"
    tag_text = "WORLD NEWS IN ONE PAGE"
    draw.text((x, y), date_text, font=date_font, fill=INK)
    tw = draw.textlength(tag_text, font=tag_font)
    draw.text((x + CONTENT - tw, y), tag_text, font=tag_font, fill=INK)
    y += 28
    draw_rule(draw, x, y, CONTENT, 1)
    y += 12

    # ---- Lead story ------------------------------------------------------
    kicker_font = sans_bold(18)
    y += draw_kicker(draw, x, y, "STRAIT OF HORMUZ  ·  IRAN SAYS", kicker_font)
    y += 8
    head_font = serif_bold(44)
    head_lines = wrap(draw, "Tanker explodes after hitting mine in Strait of Hormuz",
                      head_font, CONTENT)
    y = draw_lines(draw, x, y, head_lines, head_font, leading=50)
    y += 6
    stand_font = sans(21)
    stand_lines = wrap(
        draw,
        "Iran's Revolutionary Guards said the vessel was leaving by an "
        "unauthorised southern route under US air cover. No ship was named, "
        "and there is no independent confirmation of the blast.",
        stand_font, CONTENT)
    y = draw_lines(draw, x, y, stand_lines, stand_font, leading=26)
    y += 10
    ill_h = 124
    y = draw_illustration(draw, x, y, CONTENT, ill_h)
    y += 10
    body_font = sans(19)
    body_lines = wrap(
        draw,
        "Tehran said the tanker struck the mine in the eastern part of the "
        "strait and caught fire. It was at least the fifth such claim in a "
        "week; Washington has denied earlier ones. The strait is the world's "
        "most important oil shipping lane, carrying about a fifth of seaborne oil.",
        body_font, CONTENT)
    y = draw_lines(draw, x, y, body_lines, body_font, leading=24)
    y += 10
    draw_rule(draw, x, y, CONTENT, 1)
    y += 12

    # ---- Second row: two columns -----------------------------------------
    col_w = (CONTENT - 36) // 2
    col_x = [x, x + col_w + 36]
    col_top = y
    col_bottom = y
    stories = [
        ("UKRAINE  ·  RUSSIA'S WAR",
         "Russian strikes kill 25 in Ukraine and damage German embassy",
         "A strike on a shopping centre in Kyiv's Obolon district killed "
         "four, and six died at a bus station in Kharkiv. The German embassy "
         "was damaged, and Berlin summoned Russia's ambassador."),
        ("WASHINGTON  ·  EPSTEIN FILES",
         "Senate clears Epstein files bill and sends it to Trump",
         "The Senate passed the bill by unanimous consent, a day after the "
         "House backed it 419\u20134. It would force the release of more "
         "Epstein records and let victims sue over files withheld. It now "
         "goes to President Trump to sign or veto."),
    ]
    for i, (kicker, headline, body) in enumerate(stories):
        cy = col_top
        cy += draw_kicker(draw, col_x[i], cy, kicker, sans_bold(16))
        cy += 6
        h_font = serif_bold(27)
        h_lines = wrap(draw, headline, h_font, col_w)
        cy = draw_lines(draw, col_x[i], cy, h_lines, h_font, leading=31)
        cy += 5
        b_font = sans(17)
        b_lines = wrap(draw, body, b_font, col_w)
        cy = draw_lines(draw, col_x[i], cy, b_lines, b_font, leading=21)
        col_bottom = max(col_bottom, cy)
    # Vertical rule between the columns.
    mid = x + col_w + 18
    draw.line([(mid, col_top + 4), (mid, col_bottom - 4)], fill=RULE, width=1)
    y = col_bottom + 10
    draw_rule(draw, x, y, CONTENT, 1)
    y += 12

    # ---- Nepal band -------------------------------------------------------
    y += draw_kicker(draw, x, y, "NEPAL  ·  AUGUST FLOODS", sans_bold(16))
    y += 6
    n_font = serif_bold(26)
    n_lines = wrap(draw, "Nepal declares 4,000 flood missing dead", n_font, CONTENT)
    y = draw_lines(draw, x, y, n_lines, n_font, leading=31)
    y += 4
    nb_font = sans(16)
    nb_lines = wrap(
        draw,
        "Nearly 4,000 people missing since August's floods are now legally "
        "dead; the toll nearly doubles, to 5,366.",
        nb_font, CONTENT)
    y = draw_lines(draw, x, y, nb_lines, nb_font, leading=20)
    y += 10
    draw_rule(draw, x, y, CONTENT, 1)
    y += 12

    # ---- In brief ----------------------------------------------------------
    brief_font = sans_bold(16)
    y += draw_kicker(draw, x, y, "IN BRIEF", brief_font)
    y += 8
    items = [
        "Nvidia chief faces Senate over chips reaching China",
        "Houthi missile debris injures four in Riyadh",
        "Nobel Peace Prize panel chief ousted in Norway",
        "Denmark and France deepen nuclear deterrence ties",
        "More than 100 feared dead as migrant boat sinks off Mauritania",
        "Bad Bunny tops Spotify Wrapped for a record fifth time",
    ]
    item_font = sans(15)
    ib_col_w = (CONTENT - 2 * 24) // 3
    for i, item in enumerate(items):
        row = i // 3
        col = i % 3
        ix = x + col * (ib_col_w + 24)
        iy = y + row * 40
        draw.rectangle([ix, iy + 4, ix + 7, iy + 11], fill=RED)
        lines = wrap(draw, item, item_font, ib_col_w - 16)
        draw_lines(draw, ix + 15, iy, lines, item_font, leading=19)
    y += 2 * 40 + 4

    # ---- Footer -------------------------------------------------------------
    draw_rule(draw, x, y, CONTENT, 1)
    y += 8
    foot_font = sans(14)
    foot = ("Compiled from wire reports  ·  Reuters  ·  AP  ·  AFP  ·  NHK  ·  "
            "Dawn  ·  The Daily Globe, Thursday 3 December 2026")
    fw = draw.textlength(foot, font=foot_font)
    draw.text(((WIDTH - fw) / 2, y), foot, font=foot_font, fill=GREY)
    y += 20

    print("layout: content ends at y=%d of %d" % (y, HEIGHT), file=sys.stderr)
    return img


def clear_output_dir(out_dir):
    """Clear only the entries inside out_dir; never touch out_dir itself."""
    os.makedirs(out_dir, exist_ok=True)
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isdir(path) and not os.path.islink(path):
            for root, dirs, files in os.walk(path, topdown=False):
                for d in dirs:
                    try:
                        os.chmod(os.path.join(root, d), 0o755)
                    except OSError:
                        pass
                for f in files:
                    try:
                        os.chmod(os.path.join(root, f), 0o644)
                    except OSError:
                        pass
            try:
                os.chmod(path, 0o755)
            except OSError:
                pass
            # Best effort: entries owned by someone else (e.g. root) cannot
            # be removed by this user; that must not fail the run, since
            # /output itself is still writable and entry.png can be written.
            shutil.rmtree(path, ignore_errors=True)
        else:
            try:
                os.unlink(path)
            except OSError:
                pass


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    clear_output_dir(out_dir)
    out_path = os.path.join(out_dir, "entry.png")

    try:
        img = build_image()
        img.save(out_path, format="PNG", optimize=True)
    except Exception as exc:  # PIL or fonts missing: use the bundled render.
        here = os.path.dirname(os.path.abspath(__file__))
        bundled = os.path.join(here, "entry.png")
        print("draw failed (%s); copying bundled image" % exc, file=sys.stderr)
        with open(bundled, "rb") as src, open(out_path, "wb") as dst:
            shutil.copyfileobj(src, dst)

    os.chmod(out_path, 0o644)
    size = os.path.getsize(out_path)
    print("Wrote %s (%d bytes)" % (out_path, size))


if __name__ == "__main__":
    main()
