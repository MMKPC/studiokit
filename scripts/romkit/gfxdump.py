#!/usr/bin/env python3
"""Dump every compressed graphics archive from Mega Man X (SNES).

The game stores its art as ~169 separately-compressed archives listed in a
5-bytes-per-entry pointer table (`p_gfxpos`). Entry N's compressed stream runs
until entry N+1 begins, so the archives can be walked end to end without
knowing each decompressed size in advance — the decoder simply consumes input
until it reaches the next archive's start.

Usage:
    python3 gfxdump.py <rom.sfc> <outdir> [--sheets]

Writes outdir/gfxNN.bin (raw 4bpp tiles) and, with --sheets, grayscale
gfxNN.png contact sheets for visual identification.

Extracted art is (c) Capcom — for study only, do not redistribute or ship.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import snesgfx
import snespng
from mmx1 import P_GFXPOS, Rom, snes2pc

SHEET_W = 16  # tiles per row in contact sheets


def archive_table(rom):
    """Walk p_gfxpos until the entries stop being valid, ascending ROM addresses."""
    base = snes2pc(P_GFXPOS)
    entries = []
    for i in range(256):
        e = rom.data[base + i * 5 : base + i * 5 + 5]
        if len(e) < 5:
            break
        addr = e[2] | (e[3] << 8) | (e[4] << 16)
        if not 0x800000 <= addr <= 0xFFFFFF:
            break
        pc = snes2pc(addr)
        if pc >= len(rom.data) or (entries and pc <= entries[-1][1]):
            break
        entries.append((i, pc))
    return entries


def decompress_range(data, pos, end):
    """Capcom control-byte codec, consuming input until `end`."""
    out = bytearray()
    while pos < end - 1:
        control, common = data[pos], data[pos + 1]
        pos += 2
        for bit in range(8):
            if control & (0x80 >> bit):
                if pos >= len(data):
                    return out
                out.append(data[pos])
                pos += 1
            else:
                out.append(common)
    return out


def write_sheet(path, tiles):
    ntiles = len(tiles) // 32
    if ntiles == 0:
        return
    rows = (ntiles + SHEET_W - 1) // SHEET_W
    w, h = SHEET_W * 8, rows * 8
    canvas = bytearray(w * h)
    for t in range(ntiles):
        px = snesgfx.decode_tile_4bpp(tiles, t * 32)
        tx, ty = (t % SHEET_W) * 8, (t // SHEET_W) * 8
        for y in range(8):
            row = (ty + y) * w
            for x in range(8):
                canvas[row + tx + x] = px[y * 8 + x]
    palette = list(snesgfx.GRAYSCALE_16)
    palette[0] = (0, 0, 60)  # mark transparent index
    snespng.write_indexed(path, w, h, canvas, palette)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("outdir")
    ap.add_argument("--sheets", action="store_true", help="also write PNG contact sheets")
    args = ap.parse_args()

    rom = Rom(open(args.rom, "rb").read())
    entries = archive_table(rom)
    os.makedirs(args.outdir, exist_ok=True)

    total = 0
    for i, (gfx_id, pc) in enumerate(entries):
        end = entries[i + 1][1] if i + 1 < len(entries) else min(pc + 0x8000, len(rom.data))
        tiles = decompress_range(rom.data, pc, end)
        total += len(tiles)
        with open(os.path.join(args.outdir, "gfx%02x.bin" % gfx_id), "wb") as f:
            f.write(bytes(tiles))
        if args.sheets:
            write_sheet(os.path.join(args.outdir, "gfx%02x.png" % gfx_id), tiles)

    print("archives: %d" % len(entries))
    print("decompressed: %d bytes = %d 8x8 4bpp tiles" % (total, total // 32))
    print("SNES VRAM holds %d tiles at once" % (0x8000 // 32))


if __name__ == "__main__":
    main()
