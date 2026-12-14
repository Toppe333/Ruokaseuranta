"""Rakentaa tuotantoversion (repon juuri) dev3-versiosta.

Käyttö (repon juuresta):
    python3 tools/tee_tuotanto.py

Mitä tekee:
- index.html: dev3/index.html, jossa DEV-asetukset vaihdetaan tuotannon
  asetuksiin (otetaan dev3:n kommentoiduilta "Tuotantoon vietäessä" -riveiltä),
  DEV-banneri ja (DEV)-otsikko poistetaan, versiomerkintä → "Tuotanto"
- manifest.webmanifest: tuotannon nimet
- sw.js: oma välimuistin nimi tuotannolle
- icons/: ikonit ilman DEV-raitaa

Jokainen vaihdettava kohta tarkistetaan: jos sitä ei löydy täsmälleen kerran,
skripti pysähtyy eikä kirjoita mitään.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEV = ROOT / 'dev3'


def replace_once(text, pattern, repl, what, flags=0):
    new, n = re.subn(pattern, repl, text, count=0, flags=flags)
    if n != 1:
        sys.exit(f'VIRHE: {what}: löytyi {n} kertaa (pitää olla 1). Mitään ei kirjoitettu.')
    return new


def build_index():
    s = (DEV / 'index.html').read_text(encoding='utf-8')
    prod_url = re.search(r"^// const SUPABASE_URL = '([^']+)';", s, re.M)
    prod_key = re.search(r"^// const SUPABASE_KEY = '([^']+)';", s, re.M)
    if not (prod_url and prod_key):
        sys.exit('VIRHE: dev3:sta ei löytynyt tuotannon osoitetta ja avainta kommenteista.')

    prod_block = (
        "// ── TUOTANTO ──\n"
        f"const SUPABASE_URL = '{prod_url.group(1)}';\n"
        f"const SUPABASE_KEY = '{prod_key.group(1)}';\n"
    )
    # DEV-lohko: asetukset + kommentit + otsikko + banneri
    s = replace_once(
        s,
        r"// ── DEV-YMPÄRISTÖ ──\n.*?document\.body\.prepend\(banner\);\n\}\n",
        lambda m: prod_block,
        'DEV-asetuslohko',
        flags=re.S,
    )
    s = replace_once(s, r'(<meta name="apple-mobile-web-app-title" content=")[^"]*(">)',
                     r'\1Ruokaseuranta\2', 'kotivalikon nimi')
    s = replace_once(s, r'(<p>v[\d.]+ — )DEV(</p>)', r'\1Tuotanto\2', 'versiomerkintä')

    # Varmistukset: ei DEV-jäänteitä
    for bad in ('slgmbhinbjybvcsxnogl', 'DEV-YMPÄRISTÖ', '(DEV)'):
        if bad in s:
            sys.exit(f'VIRHE: tuotantoversioon jäi DEV-jäänne: {bad!r}. Mitään ei kirjoitettu.')
    return s


def build_manifest():
    m = json.loads((DEV / 'manifest.webmanifest').read_text(encoding='utf-8'))
    m['name'] = 'Ruokaseuranta'
    m['short_name'] = 'Ruoka'
    return json.dumps(m, ensure_ascii=False, indent=2) + '\n'


def build_sw():
    s = (DEV / 'sw.js').read_text(encoding='utf-8')
    return replace_once(s, r"const VERSION = 'ruoka-dev-(v\d+)';", r"const VERSION = 'ruoka-\1';", 'SW-versio')


def main():
    index = build_index()
    manifest = build_manifest()
    sw = build_sw()
    # Kaikki tarkistukset läpi → kirjoitetaan
    (ROOT / 'index.html').write_text(index, encoding='utf-8')
    (ROOT / 'manifest.webmanifest').write_text(manifest, encoding='utf-8')
    (ROOT / 'sw.js').write_text(sw, encoding='utf-8')
    sys.path.insert(0, str(ROOT / 'tools'))
    import tee_ikonit
    out = ROOT / 'icons'
    out.mkdir(exist_ok=True)
    tee_ikonit.make(192, False).save(out / 'icon-192.png')
    tee_ikonit.make(512, False).save(out / 'icon-512.png')
    tee_ikonit.make(512, False, maskable=True).save(out / 'icon-maskable-512.png')
    tee_ikonit.make(180, False).convert('RGB').save(out / 'apple-touch-icon.png')
    tee_ikonit.make(64, False, rounded=True).save(out / 'favicon.png')
    print('Tuotantoversio rakennettu: index.html, manifest.webmanifest, sw.js, icons/')


if __name__ == '__main__':
    main()
