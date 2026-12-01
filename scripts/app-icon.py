"""Draws the app icon into src-tauri/icons: a pixel-art pine-and-lighthouse
island resting on calm twilight sea under a golden sun, matching Islet's
forest-and-pixel visual identity without resembling any official game icon.
Every size is drawn on its own whole-pixel grid so small icons stay sharp.

    python3 scripts/app-icon.py        (needs Pillow; macOS for the .icns)
"""
import io
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    uv = shutil.which("uv")
    if uv and os.environ.get("_ISLET_ICON_UV") != "1":
        env = dict(os.environ, _ISLET_ICON_UV="1")
        os.execve(uv, [uv, "run", "--with", "pillow", "python3", str(Path(__file__).resolve()), *sys.argv[1:]], env)
    raise

ICONS = Path(__file__).resolve().parent.parent / "src-tauri" / "icons"

# Colour palette harmonised with web/src/styles/tokens.css.
HEX = {
    "K": "#17321f",  # deep twilight sky
    "k": "#1e4027",  # upper horizon glow
    "S": "#efc63f",  # golden sun
    "T": "#f7dc6a",  # sunlit highlight / lantern glow
    "R": "#d8b44c",  # sun glint on water
    "o": "#d3e6b4",  # bright star
    "O": "#4f7a57",  # dim star
    "p": "#2b6334",  # pine shadow
    "P": "#4a8e3d",  # pine mid
    "g": "#7fb238",  # island grass
    "G": "#5c8c2a",  # island grass shadow
    "h": "#9ccb52",  # sunlit foliage / grass tip
    "w": "#6e472b",  # pine trunk
    "n": "#e2c47d",  # warm sandy shore
    "N": "#b89552",  # shaded shore
    "W": "#eef2e6",  # lighthouse cream wall
    "C": "#c5d0bc",  # lighthouse shaded wall
    "r": "#c9583c",  # lighthouse lantern roof
    "a": "#1a4d5c",  # deep sea
    "b": "#276b7e",  # mid sea
    "c": "#59adc0",  # sea foam / wave highlight
}
RGBA = {k: (int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16), 255) for k, v in HEX.items()}


def rounded_corners(cells, radius):
    n = len(cells)
    for k in range(radius):
        for j in range(radius - k):
            for y, x in ((k, j), (k, n - 1 - j), (n - 1 - k, j), (n - 1 - k, n - 1 - j)):
                cells[y][x] = None


def island_32():
    """32x32 pixel-art pine-and-lighthouse island on calm twilight sea."""
    n = 32
    cells = [["K" if y < 16 else "k" for _ in range(n)] for y in range(n)]

    # Golden sun in upper right + a few quiet stars.
    for y in range(4, 8):
        for x in range(23, 27):
            cells[y][x] = "S"
    for y, x in ((4, 23), (4, 24), (5, 23)):
        cells[y][x] = "T"
    for y, x, ch in ((4, 6, "o"), (7, 17, "O"), (3, 14, "O"), (11, 27, "o"), (12, 4, "O"), (9, 6, "O")):
        cells[y][x] = ch

    # Ocean horizon (rows 22..31) with gentle horizontal wave highlights.
    for y in range(22, n):
        base = "b" if y < 25 else "a"
        for x in range(n):
            cells[y][x] = base
    for y, xs in (
        (23, range(2, 6)),
        (23, range(26, 30)),
        (25, range(4, 10)),
        (25, range(19, 25)),
        (27, range(8, 15)),
        (27, range(23, 28)),
        (29, range(5, 11)),
        (29, range(15, 22)),
    ):
        for x in xs:
            cells[y][x] = "c" if y <= 25 else "b"
    # Soft water shimmer beneath the sun and lighthouse.
    for y, xs in ((24, (22, 23)), (26, (21, 22)), (28, (22,))):
        for x in xs:
            cells[y][x] = "R"

    # Layered pine tree (left-center, cols 8..16, rows 7..18).
    pine_rows = [
        (7,  "....h...."),
        (8,  "...Phh..."),
        (9,  "..pPPhh.."),
        (10, "...PPh..."),
        (11, "..pPPhh.."),
        (12, ".ppPPPhh."),
        (13, "..pPPPh.."),
        (14, ".ppPPPhh."),
        (15, "pppPPPPhh"),
        (16, ".ppPPPhh."),
        (17, "...ww...."),
        (18, "...ww...."),
    ]
    for y, row in pine_rows:
        for dx, ch in enumerate(row):
            if ch != ".":
                cells[y][8 + dx] = ch

    # Symmetric cream-and-terracotta island lighthouse (right-center, cols 19..22, rows 11..18).
    lighthouse_rows = [
        (11, ".rr."),
        (12, "rrrr"),
        (13, "CTTW"),
        (14, "CWWW"),
        (15, "rrrr"),
        (16, "CWWW"),
        (17, "CWWW"),
        (18, "CWWW"),
    ]
    for y, row in lighthouse_rows:
        for dx, ch in enumerate(row):
            if ch != ".":
                cells[y][19 + dx] = ch

    # Curved mossy island dome + warm sandy shore sitting on the sea (rows 18..22).
    island_rows = [
        (18, "....hhgggg....gggg.."),
        (19, "..hhgggggggggggggg.."),
        (20, ".hggggGGggggggGGggg."),
        (21, "gGGggGGGGggggGGggGGg"),
        (22, ".nnNNNnnnnnnnnNNNnn."),
    ]
    for y, row in island_rows:
        for dx, ch in enumerate(row):
            if ch != ".":
                cells[y][6 + dx] = ch
    # Re-stamp pine trunk base & lighthouse base cleanly onto top of mound.
    cells[18][11] = cells[18][12] = "w"
    cells[18][19] = "C"
    cells[18][20] = cells[18][21] = cells[18][22] = "W"

    rounded_corners(cells, 2)
    return cells


def island_16():
    """Compact 16x16 pixel-art pine island on sea for small tray/Explorer icons."""
    rows = [
        "..KKKKKKKKKKKK..",
        ".KKKKKKKKKKKKKK.",
        "KKKKKKKTTTTKKKKK",
        "KKoKKKKTSSSKKKKK",
        "KKKKhKKKKKKKKKKK",
        "KKKPhhKKKKrKKKKK",
        "KKpPPhhKKrTrKKKK",
        "KpPPPPhKKCWWKKKK",
        "KKpPPhhKKCWWKKKK",
        "KKKwwKKKKCWWKKKK",
        "kkhggggggggggkkk",
        "kggggGGggGGgggk.",
        "abnnnnnnnnnnnnba",
        "bbcbbbbbbRRbbbbb",
        ".aaaaaacccaaaaa.",
        "..aaaaaaaaaaaa..",
    ]
    cells = [[None if ch == "." else ch for ch in row] for row in rows]
    # Keep right side sky intact at row 11.
    cells[11][15] = "k"
    return cells


def render(cells, scale, size):
    """Cells at a whole-pixel scale, centred on a transparent square."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    off = (size - len(cells) * scale) // 2
    px = img.load()
    for y, row in enumerate(cells):
        for x, ch in enumerate(row):
            if ch:
                for yy in range(scale):
                    for xx in range(scale):
                        px[off + x * scale + xx, off + y * scale + yy] = RGBA[ch]
    return img


def icon(size, margin=0.0):
    """`margin` is the share of the canvas left empty on each side (macOS
    icons sit inside a margin; Windows icons fill the square)."""
    inner = size - 2 * round(size * margin)
    if inner < 32:
        return render(island_16(), max(1, inner // 16), size)
    return render(island_32(), inner // 32, size)


def png(img):
    out = io.BytesIO()
    img.save(out, "PNG", optimize=True)
    return out.getvalue()


def write_ico(path, sizes):
    images = [png(icon(s)) for s in sizes]
    header = struct.pack("<HHH", 0, 1, len(sizes))
    offset = 6 + 16 * len(sizes)
    entries = b""
    for size, data in zip(sizes, images):
        dim = 0 if size >= 256 else size
        entries += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    path.write_bytes(header + entries + b"".join(images))


def write_icns(path):
    mac = 0.09  # the usual macOS icon margin
    with tempfile.TemporaryDirectory() as tmp:
        iconset = Path(tmp) / "icon.iconset"
        iconset.mkdir()
        for base in (16, 32, 128, 256, 512):
            icon(base, mac).save(iconset / f"icon_{base}x{base}.png")
            icon(base * 2, mac).save(iconset / f"icon_{base}x{base}@2x.png")
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(path)], check=True)


def main():
    icon(32).save(ICONS / "32x32.png")
    icon(128).save(ICONS / "128x128.png")
    icon(256).save(ICONS / "128x128@2x.png")
    icon(512).save(ICONS / "icon.png")
    write_ico(ICONS / "icon.ico", [16, 20, 24, 32, 40, 48, 64, 256])
    if shutil.which("iconutil"):
        write_icns(ICONS / "icon.icns")
    else:
        print("iconutil not found (macOS only); icon.icns left as it was")


if __name__ == "__main__":
    main()
