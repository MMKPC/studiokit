#!/usr/bin/env python3
"""ROM asset survey tool: rip SNES tile sheets and palettes from a ROM image.

Usage:
    python3 extract.py <rom.sfc> <outdir> [--bpp 4] [--start 0x0] [--end 0x180000]

Renders:
  outdir/sheets/sheet_XXXXXX.png   grayscale tile sheets (one per 64 KiB)
  outdir/palettes.png              swatch grid of detected palettes
  outdir/palettes.txt              offsets + scores of detected palettes
  outdir/colored/                  top-palette colorized sheets for eyeballing

Intended for studying game data layout of ROMs you legally own. Extracted
art/audio remains the property of its copyright holder and must not be
redistributed or shipped in another product.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import snesgfx
import snespng

SHEET_TILES_W = 32  # 32 tiles across = 256 px, matches VRAM viewer conventions
SHEET_BYTES = 0x10000  # one sheet per 64 KiB of ROM


def strip_copier_header(rom: bytes) -> bytes:
    if len(rom) % 0x8000 == 0x200:
        return rom[0x200:]
    return rom


def render_sheet(rom, start, end, bpp, palette, scale=2):
    tile_size = 32 if bpp == 4 else 16
    decode = snesgfx.decode_tile_4bpp if bpp == 4 else snesgfx.decode_tile_2bpp
    ntiles = (end - start) // tile_size
    if ntiles == 0:
        return None, 0, 0
    rows = (ntiles + SHEET_TILES_W - 1) // SHEET_TILES_W
    w, h = SHEET_TILES_W * 8, rows * 8
    idx = bytearray(w * h)
    for t in range(ntiles):
        px = decode(rom, start + t * tile_size)
        tx, ty = (t % SHEET_TILES_W) * 8, (t // SHEET_TILES_W) * 8
        for y in range(8):
            row = (ty + y) * w + tx
            for x in range(8):
                idx[row + x] = px[y * 8 + x]
    if scale > 1:
        sw, sh = w * scale, h * scale
        big = bytearray(sw * sh)
        for y in range(sh):
            src = (y // scale) * w
            for x in range(sw):
                big[y * sw + x] = idx[src + x // scale]
        idx, w, h = big, sw, sh
    return idx, w, h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("outdir")
    ap.add_argument("--bpp", type=int, default=4, choices=(2, 4))
    ap.add_argument("--start", type=lambda s: int(s, 0), default=0)
    ap.add_argument("--end", type=lambda s: int(s, 0), default=None)
    ap.add_argument("--palettes", type=int, default=24, help="top-N palettes to keep")
    args = ap.parse_args()

    rom = strip_copier_header(open(args.rom, "rb").read())
    end = min(args.end or len(rom), len(rom))
    os.makedirs(os.path.join(args.outdir, "sheets"), exist_ok=True)
    os.makedirs(os.path.join(args.outdir, "colored"), exist_ok=True)

    # 1. grayscale sheets over the whole range
    for base in range(args.start, end, SHEET_BYTES):
        stop = min(base + SHEET_BYTES, end)
        idx, w, h = render_sheet(rom, base, stop, args.bpp, None)
        if idx is None:
            continue
        snespng.write_indexed(
            os.path.join(args.outdir, "sheets", "sheet_%06x.png" % base),
            w, h, idx, snesgfx.GRAYSCALE_16,
        )
    print("sheets written:", len(range(args.start, end, SHEET_BYTES)))

    # 2. palette scan
    found = snesgfx.scan_palettes(rom)
    # dedupe overlapping hits (keep best-scoring per 32-byte neighborhood)
    kept, used = [], set()
    for off, score, pal in found:
        key = off // 32
        if key in used:
            continue
        used.add(key)
        kept.append((off, score, pal))
        if len(kept) >= args.palettes:
            break

    with open(os.path.join(args.outdir, "palettes.txt"), "w") as f:
        for off, score, _ in kept:
            f.write("0x%06x score=%.1f\n" % (off, score))

    if kept:
        # swatch grid: each palette one row, 16 swatches of 16x16
        sw, sh = 16 * 16, 16 * len(kept)
        pix = bytearray(sw * sh * 3)
        for row, (_, _, pal) in enumerate(kept):
            for ci, (r, g, b) in enumerate(pal):
                for y in range(16):
                    base_i = ((row * 16 + y) * sw + ci * 16) * 3
                    for x in range(16):
                        pix[base_i + x * 3 : base_i + x * 3 + 3] = bytes((r, g, b))
        snespng.write_rgb(os.path.join(args.outdir, "palettes.png"), sw, sh, pix)
    print("palettes found:", len(kept))

    # 3. colorized sheets with the top few palettes (for visual identification)
    for pi, (off, _, pal) in enumerate(kept[:4]):
        pal = list(pal)
        pal[0] = (34, 34, 34)  # visible background for transparent color
        for base in range(args.start, end, SHEET_BYTES):
            stop = min(base + SHEET_BYTES, end)
            idx, w, h = render_sheet(rom, base, stop, args.bpp, None)
            if idx is None:
                continue
            snespng.write_indexed(
                os.path.join(args.outdir, "colored", "pal%d_%06x_sheet_%06x.png" % (pi, off, base)),
                w, h, idx, pal,
            )
    print("done ->", args.outdir)


if __name__ == "__main__":
    main()
