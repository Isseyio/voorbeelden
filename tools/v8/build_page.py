#!/usr/bin/env python3
"""v8-voorbeeldpagina (12-2026): korter en beeld-eerst.

De advertenties staan meteen bovenaan, daarna een persoonlijke noot van Issey,
waarom deze vijf, de nieuwsbrieven, een rekenvoorbeeld en één duidelijke afspraak-knop.

Gebruik:  python3 tools/v8/build_page.py <slug> [--preview]
Invoer:   brands/<slug>.json in het v7-formaat (zie tools/v7/README.md). v8 leest dezelfde velden;
          optioneel extra: "kop_kort" (korte kop bovenaan, max. ±8 woorden).
          Beelden: <slug>/src/*.png (zoals v7) of, als die er niet zijn, de bestaande <slug>/img/*.jpg.
Uitvoer:  <slug>/index.html (of <slug>/v8.html met --preview, niet committen) en <slug>/img/.
"""
import html, json, sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "v7"))
BASE = "https://voorbeelden.digitalessence.io"
WA = "31643003935"
MEET = "https://calendar.app.google/CyLvHxXww7ogm8699"
MAIL = "issey@digitalessence.io"
FASE = {
    "TOF": ("tof", "Kennismaken", "voor wie {merk} nog niet kent"),
    "MOF": ("mof", "Overtuigen", "voor wie twijfelt"),
    "BOF": ("bof", "Kopen", "voor wie bijna bestelt"),
}
TELWOORD = {1: "Eén", 2: "Twee", 3: "Drie", 4: "Vier", 5: "Vijf", 6: "Zes", 7: "Zeven", 8: "Acht"}
e = lambda s: html.escape(str(s or ""), quote=True)
cap = lambda s: (s or "")[:1].upper() + (s or "")[1:]


def build(slug, preview=False):
    d = json.loads((ROOT / "brands" / f"{slug}.json").read_text())
    assert d.get("v") in (7, 8), "geen v7/v8-json"
    ads = d["advertenties"]
    order = {"TOF": 0, "MOF": 1, "BOF": 2}
    assert all(a["fase"] in order for a in ads), "fase moet TOF/MOF/BOF zijn"
    if (ROOT / slug / "src" / "ad1.png").exists():
        from build_page import imgs  # tools/v7/build_page.py: zelfde beeldformaten
        imgs(slug, d)
    assert (ROOT / slug / "img" / "ad1.jpg").exists(), f"geen beelden in {slug}/img/"

    merk, url, accent = d["merk"], f"{BASE}/{slug}/", d.get("accent", "#0F1433")
    n = len(ads)
    tw = TELWOORD.get(n, str(n))
    wa = f"https://wa.me/{WA}?text=" + quote(f"Hoi Issey, ik heb de voorbeelden voor {merk} gezien.")
    mailto = f"mailto:{MAIL}?subject=" + quote(f"Voorbeelden voor {merk}")
    kop = d.get("kop_kort") or f"{tw} advertenties voor {merk}, klaar om te testen."
    mails = d.get("nieuwsbrieven", [])[:2]
    intro = f"{tw} advertenties{' en ' + TELWOORD.get(len(mails), '').lower() + ' nieuwsbrie' + ('f' if len(mails) == 1 else 'ven') if mails else ''}, gemaakt met jullie eigen foto's en productinformatie."
    ini = e(merk[:1].upper())

    # 1. Advertenties als telefoons, meteen in beeld
    phones = ""
    for i, a in enumerate(ads, 1):
        cls, lab, _ = FASE[a["fase"]]
        phones += (
            f'<li class="ph"><button class="ph-btn" data-i="{i-1}" aria-label="Bekijk advertentie {i} groot">'
            f'<span class="ph-bar"><span class="ph-av">{ini}</span><span class="ph-name">{e(merk)}<small>Gesponsord</small></span></span>'
            f'<img src="img/ad{i}-s.jpg" srcset="img/ad{i}-s.jpg 540w, img/ad{i}.jpg 1080w" sizes="(min-width: 1100px) 216px, (min-width: 700px) 28vw, 64vw" '
            f'width="540" height="960" alt="Advertentie {i} voor {e(merk)}: {e(a.get("alt") or a["titel"])}" loading="{"eager" if i <= 3 else "lazy"}" decoding="async"></button>'
            f'<div class="ph-cap"><span class="chip {cls}"><i></i>{lab}</span><strong>{e(a["titel"])}</strong></div></li>'
        )

    # 3. Waarom deze vijf: één rij per advertentie, de vraag van de klant voorop
    rows = ""
    for i, a in enumerate(ads, 1):
        cls, lab, _ = FASE[a["fase"]]
        rows += (
            f'<li><button class="why-thumb ph-btn" data-i="{i-1}" aria-label="Bekijk advertentie {i} groot"><img src="img/ad{i}-s.jpg" width="540" height="960" alt="" loading="lazy" decoding="async"></button>'
            f'<div><p class="q">“{e(a["vraag"])}”</p><p class="why-meta"><span class="chip {cls}"><i></i>{lab}</span> {i:02d} · {e(a["titel"])} · invalshoek: {e(a["invalshoek"])}</p>'
            f'<p class="why-txt">{e(a["waarom"])}</p></div></li>'
        )
    stage_legend = "".join(
        f'<li><span class="chip {c}"><i></i>{l}</span>{e(s.format(merk=merk))}</li>'
        for f, (c, l, s) in FASE.items() if any(a["fase"] == f for a in ads)
    )

    # 4. Nieuwsbrieven als inbox
    mail_html = ""
    for k, m in enumerate(mails):
        f = "mail.jpg" if k == 0 else "mail2.jpg"
        if not (ROOT / slug / "img" / f).exists():
            continue
        mail_html += (
            f'<article class="mail"><div class="mail-row"><span class="ph-av" style="background:{e(accent)}">{ini}</span>'
            f'<div><strong>{e(merk)}</strong><span class="subj">{e(m["onderwerp"])}</span></div><span class="mail-type">{e(m.get("type", ""))}</span></div>'
            f'<div class="mail-view"><img src="img/{f}" width="1200" alt="Voorbeeldnieuwsbrief voor {e(merk)}: {e(m["onderwerp"])}" loading="lazy" decoding="async"></div>'
            f'<p class="mail-txt">{e(m["tekst"])}</p><button class="mail-more" type="button">Lees de hele nieuwsbrief</button></article>'
        )

    slides = "".join(
        f'<figure class="lb-slide"><img src="img/ad{i}.jpg" width="1080" height="1920" alt="Advertentie {i}: {e(a["titel"])}" loading="lazy" decoding="async">'
        f'<figcaption><b>{i:02d} · {FASE[a["fase"]][1]}</b> {e(a["titel"])}</figcaption></figure>'
        for i, a in enumerate(ads, 1)
    )
    obs = d.get("funnel_obs", "")
    if obs.lower().startswith("wat ik zag:"):
        obs = obs[11:].strip()
    obs_html = f'<div class="seen"><span class="seen-lab">Wat me opviel</span><p>{e(cap(obs))}</p></div>' if obs else ""
    ai = (" Sommige sfeerbeelden zijn deels met AI gemaakt; de producten zijn jullie eigen productfoto's." if d.get("ai_sfeer") else "")
    avatar = '<span class="me-photo me-mono" aria-hidden="true">IK</span>'

    page = f'''<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow, noarchive">
<title>Voorbeelden voor {e(merk)} · Digital Essence</title>
<meta name="description" content="{e(intro)}">
<meta property="og:type" content="website">
<meta property="og:title" content="Voorbeelden voor {e(merk)}">
<meta property="og:description" content="{e(intro)}">
<meta property="og:image" content="{url}img/ad1-s.jpg">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F7F4EC">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..600&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/v8.css?v=1">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<style>:root{{--brand:{e(accent)}}}</style>
</head>
<body>
<header class="top"><div class="wrap top-in"><a class="logo" href="https://digitalessence.io" aria-label="Digital Essence">digital essence</a>
<a class="btn btn-sm btn-dark" href="{MEET}">Plan 15 minuten</a></div></header>
<main>

<section class="hero"><div class="wrap">
<p class="eyebrow"><span class="for">Voor {e(merk)}</span> · gemaakt door Issey Kooijmans</p>
<h1>{e(kop)}</h1>
<p class="lead">{e(intro)}</p>
</div>
<ul class="phones" role="list" style="--n:{n}">{phones}</ul>
<div class="wrap"><ul class="legend" role="list">{stage_legend}</ul></div>
</section>

<section class="sec note-sec"><div class="wrap"><div class="note">
<div class="me">{avatar}<div><strong>Issey Kooijmans</strong><span>Digital Essence · Utrecht</span></div></div>
<p class="note-txt">{e(d["noot"])}</p>
{obs_html}
<div class="cta-row"><a class="btn btn-dark" href="{MEET}">Plan 15 minuten met Issey</a><a class="btn btn-ghost" href="{wa}">Stuur een WhatsApp</a></div>
</div></div></section>

<section class="sec" id="waarom"><div class="wrap">
<p class="eyebrow">Waarom deze {tw.lower()}</p>
<h2>Elke advertentie beantwoordt een <em>andere vraag</em> van een klant.</h2>
<p class="lead">Niet iedereen koopt om dezelfde reden, en niet iedereen is meteen klaar om te kopen. Daarom testen we verschillende invalshoeken naast elkaar, van eerste blik tot bestelling. Wat het meest verkoopt, krijgt meer budget.</p>
<ol class="why" role="list">{rows}</ol>
</div></section>
{f"""
<section class="sec mails-sec" id="nieuwsbrief"><div class="wrap">
<p class="eyebrow">Nieuwsbrieven</p>
<h2>En zo ziet het eruit <em>in de inbox</em>.</h2>
<div class="mails">{mail_html}</div>
</div></section>""" if mail_html else ""}

<section class="sec start-sec"><div class="wrap">
<p class="eyebrow">Hoe we starten</p>
<h2>Van dit voorbeeld naar <em>live</em>, zonder gedoe.</h2>
<ol class="steps" role="list">
<li><span>1</span><strong>15 minuten bellen</strong><p>We kijken samen of het past bij {e(merk)}. Geen verplichtingen.</p></li>
<li><span>2</span><strong>Eerste ronde live</strong><p>Deze advertenties, bijgeschaafd met jullie feedback, en de eerste nieuwsbrief.</p></li>
<li><span>3</span><strong>Elke week beter</strong><p>Nieuwe invalshoeken testen, budget naar wat werkt en een korte update van wat we zien.</p></li>
</ol>
<div class="calc-slot"></div>
</div></section>

<section class="sec end-sec" id="contact"><div class="wrap"><div class="end">
<div class="me">{avatar}<div><strong>Issey Kooijmans</strong><span>Founder Digital Essence · Utrecht</span></div></div>
<h2>Zullen we 15 minuten bellen over {e(merk)}?</h2>
<p class="lead">Kies zelf een moment. Liever eerst even appen of mailen kan natuurlijk ook.</p>
<div class="cta-row"><a class="btn btn-yellow" href="{MEET}">Plan een videogesprek</a><a class="btn btn-wa" href="{wa}">WhatsApp</a><a class="btn btn-line" href="{mailto}">{MAIL}</a></div>
<p class="small"><a href="tel:+31643003935">+31 6 43003935</a> · <a href="https://www.linkedin.com/in/isseyk">LinkedIn</a> · <a href="https://digitalessence.io">digitalessence.io</a></p>
</div></div></section>
</main>
<footer class="foot"><div class="wrap"><p>Deze voorbeelden zijn gemaakt door Digital Essence, niet door of in opdracht van {e(merk)}. Foto's, namen, reviews en productinformatie zijn van {e(merk)} ({e(d["domein"])}) en alleen gebruikt om te laten zien wat er kan.{ai} Liever dat deze pagina verdwijnt? Mail <a href="mailto:{MAIL}">{MAIL}</a>, dan haal ik hem dezelfde dag offline.</p></div></footer>

<div class="dock" aria-hidden="true"><a class="btn btn-dark" href="{MEET}" tabindex="-1">Plan 15 minuten met Issey</a><a class="btn btn-wa btn-icon" href="{wa}" tabindex="-1" aria-label="WhatsApp">WA</a></div>

<dialog class="lb" aria-label="Advertenties groot"><div class="lb-track">{slides}</div>
<div class="lb-bar"><button class="lb-prev" aria-label="Vorige">‹</button><span class="lb-count"></span><button class="lb-next" aria-label="Volgende">›</button></div>
<button class="lb-close" aria-label="Sluiten">✕</button></dialog>
<script src="../assets/v8.js?v=1" defer></script>
</body>
</html>
'''
    out = ROOT / slug / ("v8.html" if preview else "index.html")
    out.write_text(page)
    print("ok", url + (out.name if preview else ""))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for s in args:
        build(s, preview="--preview" in sys.argv)
