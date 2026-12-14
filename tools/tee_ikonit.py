"""Piirtää Ruokaseurannan sovellusikonit (kotivalikko / PWA).

Käyttö:
    python3 tools/tee_ikonit.py <kohdekansio> [--dev]

--dev lisää ikoniin punaisen DEV-raidan, jotta testiversion erottaa
kotivalikossa tuotantoversiosta.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BG = (15, 15, 15)        # --bg (tumma teema)
ACCENT = (200, 169, 110) # --accent
DEV_RED = (176, 64, 64)

S = 1024  # piirretään isona ja pienennetään -> pehmeät reunat


def draw_symbol(d, cx, cy, scale):
    """Lautanen + haarukka ja veitsi, keskitettynä pisteeseen (cx, cy)."""
    def r(v):
        return int(v * scale)
    # Lautanen: kaksi sisäkkäistä rengasta
    d.ellipse([cx - r(300), cy - r(300), cx + r(300), cy + r(300)], outline=ACCENT, width=r(34))
    d.ellipse([cx - r(205), cy - r(205), cx + r(205), cy + r(205)], outline=ACCENT, width=r(14))
    # Haarukka (vasen)
    fx = cx - r(400)
    d.rounded_rectangle([fx - r(14), cy - r(70), fx + r(14), cy + r(300)], radius=r(14), fill=ACCENT)
    for dx in (-45, 0, 45):
        d.rounded_rectangle([fx + r(dx) - r(9), cy - r(300), fx + r(dx) + r(9), cy - r(130)], radius=r(9), fill=ACCENT)
    d.rounded_rectangle([fx - r(54), cy - r(150), fx + r(54), cy - r(60)], radius=r(40), fill=ACCENT)
    # Veitsi (oikea)
    kx = cx + r(400)
    d.rounded_rectangle([kx - r(14), cy - r(20), kx + r(14), cy + r(300)], radius=r(14), fill=ACCENT)
    d.pieslice([kx - r(70), cy - r(300), kx + r(30), cy + r(40)], 180, 360, fill=ACCENT)
    d.rectangle([kx - r(20), cy - r(130), kx + r(30), cy - r(10)], fill=ACCENT)


def make(size_px, dev, maskable=False, rounded=False):
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if rounded:
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=BG)
    else:
        d.rectangle([0, 0, S, S], fill=BG)
    # Maskable-ikonissa sisältö pidetään keskellä olevan turva-alueen (80 %) sisällä
    scale = 0.78 if maskable else 0.92
    draw_symbol(d, S // 2, S // 2, scale * S / 1024)
    if dev:
        band_h = int(S * (0.15 if maskable else 0.17))
        y0 = S - band_h - (int(S * 0.1) if maskable else 0)
        d.rectangle([0, y0, S, y0 + band_h], fill=DEV_RED)
        try:
            font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', int(band_h * 0.7))
        except OSError:
            font = ImageFont.load_default()
        d.text((S // 2, y0 + band_h // 2), 'DEV', fill=(255, 255, 255), font=font, anchor='mm')
    return img.resize((size_px, size_px), Image.LANCZOS)


def main():
    out = Path(sys.argv[1])
    dev = '--dev' in sys.argv
    out.mkdir(parents=True, exist_ok=True)
    make(192, dev).save(out / 'icon-192.png')
    make(512, dev).save(out / 'icon-512.png')
    make(512, dev, maskable=True).save(out / 'icon-maskable-512.png')
    # iOS pyöristää kulmat itse, joten taustan pitää olla täysi neliö ilman läpinäkyvyyttä
    make(180, dev).convert('RGB').save(out / 'apple-touch-icon.png')
    make(64, dev, rounded=True).save(out / 'favicon.png')
    print('Ikonit kirjoitettu:', out)


if __name__ == '__main__':
    main()
