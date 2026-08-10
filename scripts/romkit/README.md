# romkit — SNES ROM asset study tools

Dependency-free Python tools for surveying and extracting graphics data from
SNES ROM images, built for studying how classic games structured their assets
(tile budgets, palette organization, level data layout) as reference for our
own engine work.

## Tools

| Tool | Purpose |
| --- | --- |
| `extract.py` | Generic survey: grayscale 4bpp/2bpp tile sheets per 64 KiB, heuristic palette scan, colorized preview sheets |
| `mmx1.py` | Mega Man X (SNES) stage extractor: decompresses stage tilesets, applies real palettes, reconstructs full stage maps |
| `gfxdump.py` | Dumps all 169 compressed graphics archives (24,021 tiles) with optional contact sheets |
| `snesgfx.py` | SNES primitives: 2bpp/4bpp planar tile decode, BGR555 color, palette scan heuristic |
| `snespng.py` | Minimal PNG writer (RGB + indexed), no dependencies |

## Usage

```sh
# Generic survey of any SNES ROM
python3 extract.py game.sfc outdir --bpp 4

# Mega Man X stage extraction (all 13 stages)
python3 mmx1.py mmx.sfc outdir
# -> NN_name_map.png (full stage), NN_name_tiles.png (VRAM tileset)

# Dump every compressed graphics archive in the ROM
python3 gfxdump.py mmx.sfc outdir --sheets
```

## Mega Man X data format notes

- **Compression** (graphics): per 8 output bytes, one control byte plus one
  "common" byte; control bits MSB-first select literal-from-stream (1) or
  repeat-common-byte (0). Decompressed size comes from the caller's config.
- **Stage structure**: layout (RLE runs of scene ids, `0xFF`-terminated,
  preceded by width/height/sceneCount bytes) → scenes (8×8 grid of 16-bit
  block ids) → blocks (2×2 map ids, 32×32 px) → maps (2×2 SNES tilemap words,
  16×16 px) → 8×8 4bpp tiles in a 32 KiB VRAM window.
- **Tilemap words** are standard SNES: bits 0-9 tile, 10-12 palette row,
  14 h-flip, 15 v-flip.
- **Pointer tables** live in bank `$86`; palettes in bank `$85`. Dynamic
  per-checkpoint tile/palette overlays are indexed from PC offsets `0x321D5`
  and `0x32260`. Several VRAM destination computations rely on 16-bit
  wraparound — emulate it or graphics land outside the buffer.

Format knowledge derived from the ROM-hacking community's documentation,
notably the GPL [MegaEdX](https://github.com/Xeeynamo/MegaEdX) level editor
(this is an independent Python implementation, not a port of its code).

## Legal

These tools read ROM images you must legally own. Extracted graphics,
palettes, and level data remain the property of their copyright holder
(e.g. Capcom) and are for private study/reference only — do **not** commit
extracted assets to this repository, redistribute them, or ship them in any
product. ROMs and extraction output are gitignored.
