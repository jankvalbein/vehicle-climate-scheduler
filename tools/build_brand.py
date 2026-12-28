"""Generate local Home Assistant branding from the existing VCS artwork."""
from pathlib import Path
from PIL import Image, ImageOps

root = Path(__file__).resolve().parents[1]
target = root / "custom_components" / "vehicle_climate_scheduler" / "brand"
target.mkdir(parents=True, exist_ok=True)
with Image.open(root / "docs" / "assets" / "icon.jpg") as source:
    source = ImageOps.exif_transpose(source).convert("RGB")
    for size, name in ((256, "icon.png"), (512, "icon@2x.png")):
        image = ImageOps.contain(source, (size, size), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (size, size))
        canvas.paste(image, ((size-image.width)//2, (size-image.height)//2))
        canvas.save(target / name, format="PNG")
