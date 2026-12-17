"""Turn your photo into a red pixel-square portrait.
Usage: python scripts/pixelate.py me.jpg   (needs: pip install pillow)"""
import sys
from pathlib import Path
from PIL import Image, ImageOps

N = 36          # grid size, raise for more detail
CELL = 8
REDS = ["#2a0f12", "#5c1519", "#8f1d22", "#c62828", "#ff4d4d"]

def build(path):
    im = Image.open(path).convert("L")
    im = ImageOps.fit(im, (N, N), Image.LANCZOS)
    im = ImageOps.autocontrast(im, cutoff=2)
    w = N * CELL
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{w}" viewBox="0 0 {w} {w}">',
           f'<rect width="{w}" height="{w}" rx="6" fill="#0d1117"/>']
    for y in range(N):
        for x in range(N):
            v = im.getpixel((x, y))
            lvl = min(4, v * 5 // 256)
            if lvl == 0:
                continue
            out.append(f'<rect x="{x*CELL}" y="{y*CELL}" width="{CELL-1}" height="{CELL-1}" fill="{REDS[lvl]}"/>')
    out.append("</svg>")
    return "\n".join(out)

if __name__ == "__main__":
    dst = Path(__file__).resolve().parent.parent / "assets" / "face.svg"
    dst.write_text(build(sys.argv[1]))
    print("wrote", dst)
