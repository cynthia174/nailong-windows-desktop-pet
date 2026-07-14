from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

root = Path(__file__).resolve().parents[1]
source = root / "Sources/NailongPet/Resources/laugh-hd"
out = root / "previews"
out.mkdir(exist_ok=True)

sheet = Image.new("RGBA", (660, 660), (245, 245, 245, 255))
draw = ImageDraw.Draw(sheet)
frames = []
for i in range(9):
    frame = Image.open(source / f"frame-{i:03d}.png").convert("RGBA")
    thumb = ImageOps.contain(frame, (180, 180))
    x, y = (i % 3) * 220, (i // 3) * 220
    sheet.alpha_composite(thumb, (x + (180 - thumb.width) // 2, y + 24))
    draw.text((x + 8, y + 5), f"Frame {i}", fill=(40, 40, 40, 255))
    frames.append(frame.resize((192, 192), Image.Resampling.LANCZOS))
sheet.convert("RGB").save(out / "belly-laugh-preview.jpg", quality=92)
frames[0].save(out / "belly-laugh.gif", save_all=True,
               append_images=frames[1:], duration=120, loop=0, disposal=2)
