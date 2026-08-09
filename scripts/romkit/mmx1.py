#!/usr/bin/env python3
"""Mega Man X (SNES) stage asset extractor.

Clean-room Python implementation based on the community-documented data
layout of Mega Man X (LoROM). Extracts, per stage:

  - decompressed VRAM tileset (4bpp) rendered with the stage palette
  - full stage map reconstructed from layout -> scenes -> blocks -> maps
  - palette swatches

Usage:
    python3 mmx1.py <rom.sfc> <outdir> [--levels 0-12]

Extracted art remains (c) Capcom. Use for study/reference only — do not
redistribute or ship it in another product.
"""
import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import snesgfx
import snespng

# Pointer tables in bank $86 (MMX1 USA rev 1) — SNES addresses.
P_LAYOUT = 0x868D24
P_SCENES = 0x868D93
P_BLOCKS = 0x868E02
P_MAPS = 0x868E71
P_CHECKP = 0x86A780
P_PALETT = 0x868133
P_FONT = 0x86F744
P_GFXCFG = 0x86F56F
P_GFXPOS = 0x86F6F7
DYN_TILES = 0x321D5  # PC offset of dynamic tile-load table
DYN_PALS = 0x32260  # PC offset of dynamic palette-load table

LEVEL_NAMES = {
    0: "intro_highway", 1: "launch_octopus", 2: "sting_chameleon",
    3: "armored_armadillo", 4: "flame_mammoth", 5: "storm_eagle",
    6: "spark_mandrill", 7: "boomer_kuwanger", 8: "chill_penguin",
    9: "sigma_1", 10: "sigma_2", 11: "sigma_3", 12: "sigma_4",
}


def snes2pc(addr):
    return ((addr >> 16) & 0x7F) * 0x8000 + (addr & 0x7FFF)


class Rom:
    def __init__(self, data):
        if len(data) % 0x8000 == 0x200:
            data = data[0x200:]
        self.data = data

    def u8(self, pc):
        return self.data[pc]

    def u16(self, pc):
        return struct.unpack_from("<H", self.data, pc)[0]

    def u24(self, pc):
        return self.data[pc] | (self.data[pc + 1] << 8) | (self.data[pc + 2] << 16)

    def s8(self, snes):
        return self.u8(snes2pc(snes))

    def s16(self, snes):
        return self.u16(snes2pc(snes))

    def s24(self, snes):
        return self.u24(snes2pc(snes))


def gfx_decompress(rom, pos, out_size):
    """Capcom control-byte codec: per 8 output bytes, a control byte and a
    'common' byte; control bit set (MSB first) = literal from stream,
    clear = repeat the common byte."""
    out = bytearray()
    data = rom.data
    while len(out) < out_size:
        control = data[pos]
        common = data[pos + 1]
        pos += 2
        for bit in range(8):
            if control & (0x80 >> bit):
                out.append(data[pos])
                pos += 1
            else:
                out.append(common)
    return bytes(out[:out_size])


class Stage:
    def __init__(self, rom, level, point=0):
        self.rom, self.level, self.point = rom, level, point
        self.vram = bytearray(0x8000)
        self.pal = [(255, 0, 255)] * 128  # 8 rows of 16
        cp = self._checkpoint_ptr()
        self.tile_load = rom.u8(cp + 1)
        self.pal_load = rom.u8(cp + 2)
        self._load_palettes()
        self._load_palette_dynamic()
        self._load_gfx()
        self._load_tiles_dynamic()
        self._load_layout()

    def _checkpoint_ptr(self):
        r, base = self.rom, P_CHECKP
        a = r.s16(base + r.s16(base + self.level * 2) + self.point * 2)
        return snes2pc(base + a)

    def _load_palettes(self):
        r = self.rom
        cfg = snes2pc(r.s16(P_PALETT + self.level * 2 + 0x60) | 0x860000)
        count = r.u8(cfg)
        p_pal = snes2pc(r.u16(cfg + 1) | 0x850000)
        for i in range(min(count, 128)):
            self.pal[i] = snesgfx.bgr555_to_rgb(r.u16(p_pal + i * 2) & 0x7FFF)

    def _load_palette_dynamic(self):
        r = self.rom
        base_index = r.u16(DYN_PALS + (self.level & 0xFF) * 2) + self.pal_load * 2
        main = r.u16(DYN_PALS + base_index)
        while True:
            color_ptr = r.u16(DYN_PALS + main)
            if color_ptr == 0xFFFF:
                return
            write_to = r.u16(DYN_PALS + main + 2) & 0xFF
            if write_to > 0x7F:
                return
            for i in range(16):
                w = r.u16(snes2pc(0x850000 | ((color_ptr + i * 2) & 0xFFFF)))
                self.pal[write_to + i] = snesgfx.bgr555_to_rgb(w & 0x7FFF)
            main += 3

    def _load_gfx(self):
        r = self.rom
        cfg = snes2pc(r.s16(P_GFXCFG + self.level * 2 + 4) | 0x860000)
        gfx_id = r.u8(cfg)
        cmp_size = r.u16(cfg + 1)
        # 16-bit wraparound is intentional: dest is a VRAM word address
        dest = (((r.u16(cfg + 3) << 1) & 0xFFFF) - 0x2000) & 0xFFFF
        pos = snes2pc(r.s24(P_GFXPOS + gfx_id * 5 + 2))
        data = gfx_decompress(r, pos, cmp_size)
        self.vram[dest : dest + cmp_size] = data

    def _load_tiles_dynamic(self):
        r = self.rom
        base_index = r.u16(DYN_TILES + self.level * 2) + self.tile_load * 2
        main = r.u16(DYN_TILES + base_index)
        size = r.u16(DYN_TILES + main)
        if size == 0:
            return
        dest = (((r.u16(DYN_TILES + main + 2) << 1) & 0xFFFF) - 0x2000) & 0xFFFF
        pos = snes2pc(r.u24(DYN_TILES + main + 4) & 0xFFFFFF)
        if dest + size <= 0x8000:
            self.vram[dest : dest + size] = r.data[pos : pos + size]

    def _load_layout(self):
        r = self.rom
        lv3 = self.level * 3
        self.p_layout = snes2pc(r.s24(P_LAYOUT + lv3))
        self.p_scenes = snes2pc(r.s24(P_SCENES + lv3))
        self.p_blocks = snes2pc(r.s24(P_BLOCKS + lv3))
        self.p_maps = snes2pc(r.s24(P_MAPS + lv3))
        p = self.p_layout
        self.width = r.u8(p)
        self.height = r.u8(p + 1)
        self.scene_used = r.u8(p + 2)
        p += 3
        layout = []
        while True:
            ctrl = r.u8(p)
            if ctrl == 0xFF:
                break
            val = r.u8(p + 1)
            p += 2
            for _ in range(ctrl & 0x7F):
                layout.append(val)
                if not ctrl & 0x80:
                    val += 1
        self.scene_layout = layout

    # -- rendering -----------------------------------------------------
    def tile_pixels(self, tile_index):
        return snesgfx.decode_tile_4bpp(self.vram, (tile_index & 0x3FF) << 5)

    def draw_tile(self, canvas, cw, px, py, tile_word):
        pixels = self.tile_pixels(tile_word)
        pal_row = (tile_word >> 6) & 0x70
        hflip = tile_word & 0x4000
        vflip = tile_word & 0x8000
        for y in range(8):
            sy = 7 - y if vflip else y
            row = (py + y) * cw
            for x in range(8):
                sx = 7 - x if hflip else x
                canvas[row + px + x] = pal_row | pixels[sy * 8 + sx]

    def draw_map16(self, canvas, cw, px, py, map_index):
        base = self.p_maps + map_index * 8
        for i, (dx, dy) in enumerate(((0, 0), (8, 0), (0, 8), (8, 8))):
            self.draw_tile(canvas, cw, px + dx, py + dy, self.rom.u16(base + i * 2))

    def draw_block32(self, canvas, cw, px, py, block_index):
        base = self.p_blocks + block_index * 8
        for i, (dx, dy) in enumerate(((0, 0), (16, 0), (0, 16), (16, 16))):
            self.draw_map16(canvas, cw, px + dx, py + dy, self.rom.u16(base + i * 2))

    def draw_scene(self, canvas, cw, px, py, scene_index):
        for y in range(8):
            for x in range(8):
                idx = self.rom.u16(self.p_scenes + scene_index * 0x80 + y * 0x10 + x * 2)
                self.draw_block32(canvas, cw, px + x * 32, py + y * 32, idx)

    def render_stage(self):
        w, h = self.width * 256, self.height * 256
        canvas = bytearray(w * h)
        for sy in range(self.height):
            for sx in range(self.width):
                i = sy * self.width + sx
                scene = self.scene_layout[i] if i < len(self.scene_layout) else 0
                self.draw_scene(canvas, w, sx * 256, sy * 256, scene)
        return canvas, w, h

    def render_tileset(self, pal_row=1):
        w, h = 256, 256  # 32x32 tiles of 8px
        canvas = bytearray(w * h)
        for t in range(0x400):
            px, py = (t % 32) * 8, (t // 32) * 8
            pixels = self.tile_pixels(t)
            for y in range(8):
                row = (py + y) * w
                for x in range(8):
                    canvas[row + px + x] = (pal_row << 4) | pixels[y * 8 + x]
        return canvas, w, h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("outdir")
    ap.add_argument("--levels", default="0-12")
    args = ap.parse_args()

    rom = Rom(open(args.rom, "rb").read())
    lo, _, hi = args.levels.partition("-")
    levels = range(int(lo), int(hi or lo) + 1)
    os.makedirs(args.outdir, exist_ok=True)

    for level in levels:
        name = "%02d_%s" % (level, LEVEL_NAMES.get(level, "level"))
        try:
            st = Stage(rom, level)
        except Exception as e:
            print("level %d FAILED: %s" % (level, e))
            continue
        pal = list(st.pal)
        canvas, w, h = st.render_stage()
        snespng.write_indexed(os.path.join(args.outdir, name + "_map.png"), w, h, canvas, pal)
        ts, tw, th = st.render_tileset()
        snespng.write_indexed(os.path.join(args.outdir, name + "_tiles.png"), tw, th, ts, pal)
        print("level %-22s %dx%d scenes, %d used" % (name, st.width, st.height, st.scene_used))


if __name__ == "__main__":
    main()
