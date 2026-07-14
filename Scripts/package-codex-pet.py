from pathlib import Path
import json
from PIL import Image

source = Path.home() / ".codex" / "pets" / "bellylaugh" / "spritesheet.webp"
target_dir = Path.home() / ".codex" / "pets" / "nailong"
target = target_dir / "spritesheet.webp"
project_root = Path(__file__).resolve().parents[1]
laugh_dir = project_root / "Sources" / "NailongPet" / "Resources" / "laugh-hd"

atlas = Image.open(source).convert("RGBA")
if atlas.size != (1536, 1872):
    raise SystemExit(f"expected old 8x9 atlas, got {atlas.size}")

extended = Image.new("RGBA", (1536, 2288), (0, 0, 0, 0))
extended.alpha_composite(atlas, (0, 0))
# Some Codex builds inspect seven idle slots even though the nominal idle loop
# uses six; keep the final visible idle slot populated for compatibility.
extended.alpha_composite(atlas.crop((5 * 192, 0, 6 * 192, 208)), (6 * 192, 0))

# Codex rows 6-8 cover waiting, execution, and review during a task. Use the
# high-resolution belly-laugh frames for all three so the pet keeps laughing
# throughout the processing cycle instead of reverting to a static pose.
for row in (6, 7, 8):
  for col in range(6):
    frame = Image.open(laugh_dir / f"frame-{col:03d}.png").convert("RGBA")
    bbox = frame.getbbox()
    if bbox:
        frame = frame.crop(bbox)
    # Leave a generous safety margin inside each 192x208 Codex cell. This keeps
    # feet and wide laughing poses away from atlas boundaries.
    scale = min(160 / frame.width, 188 / frame.height)
    frame = frame.resize((round(frame.width * scale), round(frame.height * scale)), Image.Resampling.LANCZOS)
    cell = Image.new("RGBA", (192, 208), (0, 0, 0, 0))
    cell.alpha_composite(frame, ((192 - frame.width) // 2, (208 - frame.height) // 2))
    # Replace the old atlas cell completely; alpha-compositing here would leave
    # the previous pose visible around the new transparent margins as a ghost.
    extended.paste(cell, (col * 192, row * 208))

# Keep the existing approved standard animation rows. The directional rows use
# the neutral idle family until dedicated directional art is available.
for row in (9, 10):
    for col in range(8):
        source_col = min(col, 5)
        cell = atlas.crop((source_col * 192, 0, (source_col + 1) * 192, 208))
        extended.alpha_composite(cell, (col * 192, row * 208))

# Clear hidden RGB under transparent pixels so Codex does not treat old chroma
# residue as a contaminated edge.
pixels = extended.load()
for y in range(extended.height):
    for x in range(extended.width):
        r, g, b, a = pixels[x, y]
        if a == 0:
            pixels[x, y] = (0, 0, 0, 0)
extended.save(target, "WEBP", lossless=True, exact=True, method=6)

manifest = {
    "id": "nailong",
    "displayName": "奶龙",
    "description": "黄色 3D 奶龙桌宠，待机站立抱肚，执行任务时陪你捧腹大笑。",
    "spriteVersionNumber": 2,
    "spritesheetPath": "spritesheet.webp",
}
(target_dir / "pet.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(target)
