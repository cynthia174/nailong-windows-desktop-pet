#!/usr/bin/env python3
"""Extract eight generated in-betweens and align each between its key poses."""

from pathlib import Path
from PIL import Image


root = Path(__file__).resolve().parent.parent
resources = root / "Sources/NailongPet/Resources"
sheet = Image.open(resources / "laugh-inbetweens.png").convert("RGBA")
frames_dir = resources / "laugh-hd"

# The generator kept the first six poses in a 3x2 grid and placed the first
# two required return poses at the left of the final row. Extra final poses
# at the right of that row are intentionally ignored.
w, h = sheet.size
cell_w, cell_h = w // 3, h // 3
zones = [
    (0, 0, cell_w, cell_h),
    (cell_w, 0, cell_w * 2, cell_h),
    (cell_w * 2, 0, w, cell_h),
    (0, cell_h, cell_w, cell_h * 2),
    (cell_w, cell_h, cell_w * 2, cell_h * 2),
    (cell_w * 2, cell_h, w, cell_h * 2),
    (0, cell_h * 2, int(w * 0.28), h),
    (int(w * 0.28), cell_h * 2, int(w * 0.54), h),
]


def alpha_bbox(image):
    return image.getchannel("A").getbbox()


for index, zone in enumerate(zones):
    region = sheet.crop(zone)
    bbox = alpha_bbox(region)
    if not bbox:
        raise RuntimeError(f"No subject found in in-between zone {index}")
    subject = region.crop(bbox)

    before = Image.open(frames_dir / f"frame-{index:03d}.png").convert("RGBA")
    after = Image.open(frames_dir / f"frame-{index + 1:03d}.png").convert("RGBA")
    box_a, box_b = alpha_bbox(before), alpha_bbox(after)
    target = tuple(round((a + b) / 2) for a, b in zip(box_a, box_b))
    target_w, target_h = target[2] - target[0], target[3] - target[1]

    # Fit without changing aspect ratio, align to the target bottom baseline.
    scale = min(target_w / subject.width, target_h / subject.height)
    size = (max(1, round(subject.width * scale)), max(1, round(subject.height * scale)))
    subject = subject.resize(size, Image.Resampling.LANCZOS)
    x = round((target[0] + target[2] - size[0]) / 2)
    y = target[3] - size[1]
    canvas = Image.new("RGBA", before.size, (0, 0, 0, 0))
    canvas.alpha_composite(subject, (x, y))
    canvas.save(frames_dir / f"mid-{index:03d}.png", optimize=True)

print(f"Extracted and aligned 8 in-between frames into {frames_dir}")
