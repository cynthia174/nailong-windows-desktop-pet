from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
source = root / "Sources/NailongPet/Resources/laugh-hd/frame-000.png"
target = root / "Sources/NailongPet/Resources/windows-idle.png"
image = Image.open(source).convert("RGBA")

# Enlarge only the two eyes, keeping the original hands-on-belly pose and material.
for box in ((168, 62, 207, 94), (218, 62, 257, 94)):
    crop = image.crop(box)
    scale = 1.28
    enlarged = crop.resize((round(crop.width * scale), round(crop.height * scale)), Image.Resampling.LANCZOS)
    cx = (box[0] + box[2]) // 2
    cy = (box[1] + box[3]) // 2
    image.alpha_composite(enlarged, (round(cx - enlarged.width / 2), round(cy - enlarged.height / 2)))

image.save(target, optimize=True)
print(target)
