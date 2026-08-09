"""SNES graphics primitives: planar tile decoding and BGR555 palettes."""
import struct


def decode_tile_4bpp(data: bytes, offset: int):
    """Decode one 8x8 4bpp planar tile (32 bytes) -> list of 64 pixel indices."""
    pixels = [0] * 64
    for y in range(8):
        p0 = data[offset + y * 2]
        p1 = data[offset + y * 2 + 1]
        p2 = data[offset + 16 + y * 2]
        p3 = data[offset + 16 + y * 2 + 1]
        for x in range(8):
            bit = 7 - x
            v = (
                ((p0 >> bit) & 1)
                | (((p1 >> bit) & 1) << 1)
                | (((p2 >> bit) & 1) << 2)
                | (((p3 >> bit) & 1) << 3)
            )
            pixels[y * 8 + x] = v
    return pixels


def decode_tile_2bpp(data: bytes, offset: int):
    """Decode one 8x8 2bpp planar tile (16 bytes) -> list of 64 pixel indices."""
    pixels = [0] * 64
    for y in range(8):
        p0 = data[offset + y * 2]
        p1 = data[offset + y * 2 + 1]
        for x in range(8):
            bit = 7 - x
            pixels[y * 8 + x] = ((p0 >> bit) & 1) | (((p1 >> bit) & 1) << 1)
    return pixels


def bgr555_to_rgb(word: int):
    """SNES CGRAM color word -> (r, g, b) 8-bit, with 5->8 bit expansion."""
    r = word & 0x1F
    g = (word >> 5) & 0x1F
    b = (word >> 10) & 0x1F
    return ((r << 3) | (r >> 2), (g << 3) | (g >> 2), (b << 3) | (b >> 2))


def read_palette(data: bytes, offset: int, colors: int = 16):
    """Read a run of BGR555 words as an RGB palette."""
    words = struct.unpack_from("<%dH" % colors, data, offset)
    return [bgr555_to_rgb(w & 0x7FFF) for w in words]


GRAYSCALE_16 = [(v * 17, v * 17, v * 17) for v in range(16)]


def scan_palettes(data: bytes, colors: int = 16, step: int = 2, min_score: float = 6.0):
    """Heuristically find palette-like runs of BGR555 words in a ROM.

    A plausible palette block: all words have bit 15 clear, decent color
    variety, not all-black / all-white. Returns [(offset, score, palette)],
    best first, deduplicated by offset alignment.
    """
    out = []
    n = len(data)
    size = colors * 2
    for off in range(0, n - size, step):
        ok = True
        words = []
        for i in range(colors):
            w = data[off + i * 2] | (data[off + i * 2 + 1] << 8)
            if w & 0x8000:
                ok = False
                break
            words.append(w)
        if not ok:
            continue
        uniq = len(set(words))
        if uniq < colors * 0.6:
            continue
        # variety score: distinct colors + channel spread, penalize gray ramps
        spread = 0
        for w in words:
            r, g, b = w & 0x1F, (w >> 5) & 0x1F, (w >> 10) & 0x1F
            spread += max(r, g, b) - min(r, g, b)
        score = uniq + spread / colors
        if score >= min_score + colors:
            out.append((off, score, [bgr555_to_rgb(w) for w in words]))
    out.sort(key=lambda t: -t[1])
    return out
