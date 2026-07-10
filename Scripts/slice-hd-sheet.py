#!/usr/bin/env python3
"""Split the generated 3x3 transparent sprite sheet into nine HD frames."""

from pathlib import Path
from PIL import Image


root = Path(__file__).resolve().parent.parent
source = root / "Sources/NailongPet/Resources/laugh-hd-sheet.png"
output = root / "Sources/NailongPet/Resources/laugh-hd"
output.mkdir(parents=True, exist_ok=True)

sheet = Image.open(source).convert("RGBA")
cell_w, cell_h = sheet.width // 3, sheet.height // 3
for index in range(9):
    col, row = index % 3, index // 3
    box = (col * cell_w, row * cell_h, (col + 1) * cell_w, (row + 1) * cell_h)
    sheet.crop(box).save(output / f"frame-{index:03d}.png", optimize=True)

print(f"Sliced 9 HD frames at {cell_w}x{cell_h} into {output}")
