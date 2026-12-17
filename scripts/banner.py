"""Generate the pixel-font name banner.  Usage: python scripts/banner.py "MOHAMED" """
import sys
from pathlib import Path

G = {
 "A": ["01110","10001","10001","11111","10001","10001","10001"],
 "D": ["11110","10001","10001","10001","10001","10001","11110"],
 "E": ["11111","10000","10000","11110","10000","10000","11111"],
 "H": ["10001","10001","10001","11111","10001","10001","10001"],
 "I": ["11111","00100","00100","00100","00100","00100","11111"],
 "M": ["10001","11011","10101","10101","10001","10001","10001"],
 "N": ["10001","11001","10101","10011","10001","10001","10001"],
 "O": ["01110","10001","10001","10001","10001","10001","01110"],
 "R": ["11110","10001","10001","11110","10100","10010","10001"],
 "S": ["01111","10000","10000","01110","00001","00001","11110"],
 "T": ["11111","00100","00100","00100","00100","00100","00100"],
 "Y": ["10001","10001","01010","00100","00100","00100","00100"],
 " ": ["000"]*7,
}

def build(text, cell=10):
    text = text.upper()
    miss = [c for c in text if c not in G]
    if miss:
        sys.exit(f"Add glyphs for: {miss} in G (5x7 grid)")
    pad = 20
    cols = sum(len(G[c][0]) + 1 for c in text) - 1
    w, h = cols * cell + pad * 2, 7 * cell + pad * 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           f'<rect width="{w}" height="{h}" rx="6" fill="#0d1117"/>']
    x0 = 0
    for c in text:
        g = G[c]
        for r, row in enumerate(g):
            for k, bit in enumerate(row):
                if bit == "1":
                    x, y = pad + (x0 + k) * cell, pad + r * cell
                    out.append(f'<rect x="{x}" y="{y}" width="{cell-1}" height="{cell-1}" fill="#ff3b3b"/>')
        x0 += len(g[0]) + 1
    # a few dim "ghost" squares for the glitchy look
    for i in range(18):
        gx = (i * 37 + 11) % (cols + 4) - 2
        gy = (i * 53 + 5) % 9 - 1
        if 0 <= gy < 7 and 0 <= gx < cols:
            continue
        x, y = pad + gx * cell, pad + gy * cell
        out.append(f'<rect x="{x}" y="{y}" width="{cell-1}" height="{cell-1}" fill="#7f1d1d" opacity="0.45"/>')
    out.append("</svg>")
    return "\n".join(out)

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "MOHAMED"
    p = Path(__file__).resolve().parent.parent / "assets" / "banner.svg"
    p.write_text(build(name))
    print("wrote", p)
