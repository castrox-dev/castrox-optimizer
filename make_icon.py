"""Gera icone CASTROX para o exe."""
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Pillow nao instalado")
    raise

size = 256
img = Image.new("RGBA", (size, size), (30, 30, 46, 255))
draw = ImageDraw.Draw(img)
# Circulo accent
draw.ellipse([20, 20, 236, 236], fill=(137, 180, 250, 255))
draw.ellipse([40, 40, 216, 216], fill=(30, 30, 46, 255))
# C estilizado
draw.arc([70, 60, 186, 196], start=45, end=315, fill=(137, 180, 250, 255), width=18)
draw.text((118, 108), "X", fill=(166, 227, 161, 255))

out = Path(__file__).parent / "assets" / "castrox.ico"
out.parent.mkdir(exist_ok=True)
img.save(out, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
print(f"Icone salvo: {out}")
