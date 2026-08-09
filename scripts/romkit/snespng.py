"""Minimal dependency-free PNG writer (8-bit RGB / indexed)."""
import struct
import zlib


def _chunk(tag: bytes, payload: bytes) -> bytes:
    return (
        struct.pack(">I", len(payload))
        + tag
        + payload
        + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
    )


def write_rgb(path: str, width: int, height: int, pixels: bytearray) -> None:
    """pixels: width*height*3 bytes, row-major RGB."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter: none
        raw += pixels[y * stride : (y + 1) * stride]
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)))
        f.write(_chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
        f.write(_chunk(b"IEND", b""))


def write_indexed(path: str, width: int, height: int, pixels: bytearray, palette) -> None:
    """pixels: width*height palette indices; palette: list of (r,g,b)."""
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        raw += pixels[y * width : (y + 1) * width]
    plte = bytearray()
    for r, g, b in palette:
        plte += bytes((r, g, b))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 3, 0, 0, 0)))
        f.write(_chunk(b"PLTE", bytes(plte)))
        # index 0 transparent (SNES color 0 is transparent for sprites)
        f.write(_chunk(b"tRNS", b"\x00"))
        f.write(_chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
        f.write(_chunk(b"IEND", b""))
