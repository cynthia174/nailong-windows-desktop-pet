#!/usr/bin/env python3
"""Extract the reference laugh GIF and flood-fill its pale background to alpha."""

from collections import deque
from pathlib import Path
import shutil
import sys

from PIL import Image


def is_background(pixel):
    r, g, b, _ = pixel
    return (r + g + b) / 3 > 90 and max(r, g, b) - min(r, g, b) < 70


def remove_connected_background(image):
    rgba = image.convert("RGBA")
    pixels = rgba.load()
    width, height = rgba.size
    queue = deque()
    seen = set()

    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))
    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))

    while queue:
        x, y = queue.popleft()
        if (x, y) in seen or not is_background(pixels[x, y]):
            continue
        seen.add((x, y))
        r, g, b, _ = pixels[x, y]
        pixels[x, y] = (r, g, b, 0)
        if x: queue.append((x - 1, y))
        if x + 1 < width: queue.append((x + 1, y))
        if y: queue.append((x, y - 1))
        if y + 1 < height: queue.append((x, y + 1))
    return rgba


def main():
    root = Path(__file__).resolve().parent.parent
    source = root / "捧腹大笑.gif"
    output = root / "Sources/NailongPet/Resources/laugh"
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)

    gif = Image.open(source)
    for index in range(gif.n_frames):
        gif.seek(index)
        frame = remove_connected_background(gif.convert("RGBA"))
        frame.save(output / f"frame-{index:03d}.png", optimize=True)
    print(f"Extracted {gif.n_frames} transparent frames to {output}")


if __name__ == "__main__":
    sys.exit(main())
