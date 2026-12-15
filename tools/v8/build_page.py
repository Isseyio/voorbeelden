#!/usr/bin/env python3
"""v8-voorbeeldpagina (12-2026) in de huisstijl van Soulful Agency (soulfulagency.com).

Kort en beeld-eerst: een hand met telefoon met hun eigen advertentie bovenaan, de advertenties,
een persoonlijke noot van Issey, waarom deze advertenties, de nieuwsbrieven, hoe we starten en één afspraak-knop.
Stijl: Care Sans-achtig schreefloos (Figtree als webfont), inkt/wit, gele en blauwe knoppen,
geen schreefletters, geen hoofdletters, geen badges.

Gebruik:  python3 tools/v8/build_page.py <slug> [--preview]
Invoer:   brands/<slug>.json in het v7-formaat (zie tools/v7/README.md). Optioneel extra: "kop_kort".
          Beelden: <slug>/src/*.png (zoals v7) of, als die er niet zijn, de bestaande <slug>/img/*.jpg.
Uitvoer:  <slug>/index.html (of <slug>/v8.html met --preview, niet committen) en <slug>/img/
          (o.a. hand.webp en hand-mail.jpg: hand met telefoon, gemaakt met tools/v8/phone.py).
"""
import html, json, sys
from pathlib import Path
from urllib.parse import quote

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "v7"))
sys.path.insert(0, str(ROOT / "tools" / "v8"))
from phone import compose, restore_dark  # noqa: E402

BASE = "https://voorbeelden.digitalessence.io"
WA = "31643003935"
MEET = "https://calendar.app.google/8tEMigygbhJpxmRa7"
MAIL = "issey@soulfulagency.com"
AGENCY = "Soulful Agency"
SITE = "https://soulfulagency.com"
FASE = {
    "TOF": ("tof", "Kennismaken", "voor wie {merk} nog niet kent"),
    "MOF": ("mof", "Overtuigen", "voor wie twijfelt"),
    "BOF": ("bof", "Kopen", "voor wie bijna bestelt"),
}
TELWOORD = {1: "Eén", 2: "Twee", 3: "Drie", 4: "Vier", 5: "Vijf", 6: "Zes", 7: "Zeven", 8: "Acht"}
e = lambda s: html.escape(str(s or ""), quote=True)
cap = lambda s: (s or "")[:1].upper() + (s or "")[1:]
SA = ROOT / "assets" / "sa"


def phones(slug, mail_file):
    """Hand met telefoon: advertentie 1 (licht, transparant) en de eerste nieuwsbrief (donker)."""
    img = ROOT / slug / "img"
    tmp = img / "_hand.png"
    compose(str(SA / "hand-light.png"), str(img / "ad1.jpg"), (249, 29, 718, 1030), 64, island=(410, 41, 556, 84), out=str(tmp))
    Image.open(tmp).save(img / "hand.webp", "WEBP", quality=84, method=6)
    tmp.unlink()
    if mail_file and (img / mail_file).exists():
        tmp = img / "_hand-mail.png"
        compose(str(SA / "hand-dark.png"), str(img / mail_file), (288, 322, 751, 1363), 52, out=str(tmp), top_pad=44)
        restore_dark(str(tmp), str(SA / "hand-dark.png"), (370, 318, 670, 364))
        Image.open(tmp).convert("RGB").resize((768, 1152), Image.LANCZOS).save(img / "hand-mail.jpg", quality=84, optimize=True, progressive=True)
        tmp.unlink()
        return True
    return False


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
    has_mail_phone = phones(slug, "mail.jpg")

    merk, url, accent = d["merk"], f"{BASE}/{slug}/", d.get("accent", "#0B0B0C")
    n = len(ads)
    tw = TELWOORD.get(n, str(n))
    wa = f"https://wa.me/{WA}?text=" + quote(f"Hoi Issey, ik heb de voorbeelden voor {merk} gezien.")
    mailto = f"mailto:{MAIL}?subject=" + quote(f"Voorbeelden voor {merk}")
    kop = d.get("kop_kort") or f"{tw} advertenties voor {merk}, klaar om te testen."
    mails = d.get("nieuwsbrieven", [])[:2]
    extra = ""
    if mails:
        extra = " en " + TELWOORD.get(len(mails), str(len(mails))).lower() + (" nieuwsbrief" if len(mails) == 1 else " nieuwsbrieven")
    intro = f"{tw} advertenties{extra}, gemaakt met jullie eigen foto's en productinformatie. Niets hiervan is gepubliceerd."
    ini = e(merk[:1].upper())

    cards = ""
    for i, a in enumerate(ads, 1):
        _, lab, _ = FASE[a["fase"]]
        cards += (
            f'<li class="ph"><button class="ph-btn" data-i="{i-1}" aria-label="Bekijk advertentie {i} groot">'
            f'<span class="ph-bar"><span class="ph-av">{ini}</span><span class="ph-name">{e(merk)}<small>Gesponsord</small></span></span>'
            f'<img src="img/ad{i}-s.jpg" srcset="img/ad{i}-s.jpg 540w, img/ad{i}.jpg 1080w" sizes="(min-width: 1100px) 216px, (min-width: 700px) 28vw, 64vw" '
            f'width="540" height="960" alt="Advertentie {i} voor {e(merk)}: {e(a.get("alt") or a["titel"])}" loading="{"eager" if i <= 3 else "lazy"}" decoding="async"></button>'
            f'<p class="ph-cap"><span>{lab}</span>{e(a["titel"])}</p></li>'
        )

    rows = ""
    for i, a in enumerate(ads, 1):
        _, lab, _ = FASE[a["fase"]]
        rows += (
            f'<li><button class="why-thumb ph-btn" data-i="{i-1}" aria-label="Bekijk advertentie {i} groot"><img src="img/ad{i}-s.jpg" width="540" height="960" alt="" loading="lazy" decoding="async"></button>'
            f'<div><p class="why-q">{e(a["vraag"])}</p><p class="why-meta">{lab} · {e(a["titel"])}</p>'
            f'<p class="why-txt">{e(a["waarom"])}</p></div></li>'
        )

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
        f'<figcaption>{i} van {n} · {FASE[a["fase"]][1]} · {e(a["titel"])}</figcaption></figure>'
        for i, a in enumerate(ads, 1)
    )
    obs = d.get("funnel_obs", "")
    if obs.lower().startswith("wat ik zag:"):
        obs = obs[11:].strip()
    obs_html = f'<p class="seen"><b>Wat me opviel.</b> {e(cap(obs))}</p>' if obs else ""
    ai = (" Sommige sfeerbeelden zijn deels met AI gemaakt; de producten zijn jullie eigen productfoto's." if d.get("ai_sfeer") else "")
    avatar = '<span class="me-photo me-mono" aria-hidden="true">IK</span>'
    end_img = (f'<img class="end-phone" src="img/hand-mail.jpg" width="768" height="1152" alt="De nieuwsbrief voor {e(merk)} op een telefoon" loading="lazy" decoding="async">'
               if has_mail_phone else "")

    page = f'''<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow, noarchive">
<title>Voorbeelden voor {e(merk)} · {AGENCY}</title>
<meta name="description" content="{e(intro)}">
<meta property="og:type" content="website">
<meta property="og:title" content="Voorbeelden voor {e(merk)}">
<meta property="og:description" content="{e(intro)}">
<meta property="og:image" content="{url}img/ad1-s.jpg">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0A0E17">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/v8.css?v=2">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
</head>
<body>
<header class="top"><div class="wrap top-in"><a class="logo" href="{SITE}">Soulful</a>
<a class="btn btn-sm btn-ink" href="{MEET}">Plan een gesprek</a></div></header>
<main>

<section class="hero"><div class="hero-card">
<div class="hero-copy">
<p class="for">Voor {e(merk)}, van Issey Kooijmans</p>
<h1>{e(kop)}</h1>
<p class="lead">{e(intro)}</p>
<div class="cta-row"><a class="btn btn-yellow" href="{MEET}">Plan 15 minuten</a><a class="btn btn-glass" href="#advertenties">Bekijk de advertenties</a></div>
</div>
<button class="hero-phone ph-btn" data-i="0" aria-label="Bekijk advertentie 1 groot"><img src="img/hand.webp" width="850" height="1236" alt="Advertentie 1 voor {e(merk)} op een telefoon" decoding="async" fetchpriority="high"></button>
</div></section>

<section class="sec" id="advertenties"><div class="wrap center">
<h2>{tw} advertenties, elk met een eigen reden om te kopen.</h2>
<p class="lead">Tik op een advertentie om hem groot te bekijken.</p>
</div>
<ul class="phones" role="list" style="--n:{n}">{cards}</ul>
</section>

<section class="sec note-sec"><div class="wrap narrow center">
<div class="me">{avatar}<div><strong>Issey Kooijmans</strong><span>{AGENCY} · Utrecht</span></div></div>
<p class="note-txt">{e(d["noot"])}</p>
{obs_html}
</div></section>

<section class="sec" id="waarom"><div class="wrap">
<h2 class="center">Elke advertentie beantwoordt een andere vraag.</h2>
<p class="lead center">Niet iedereen koopt om dezelfde reden, en niet iedereen is meteen klaar om te kopen. Daarom testen we verschillende invalshoeken naast elkaar, van eerste blik tot bestelling. Wat het meest verkoopt, krijgt meer budget.</p>
<ol class="why" role="list">{rows}</ol>
</div></section>
{f"""
<section class="sec mails-sec" id="nieuwsbrief"><div class="wrap">
<h2 class="center">En zo ziet het eruit in de inbox.</h2>
<p class="lead center">Met jullie eigen lettertypes, kleuren en foto's, zodat het voelt als {e(merk)}.</p>
<div class="mails">{mail_html}</div>
</div></section>""" if mail_html else ""}

<section class="sec start-sec"><div class="wrap">
<h2 class="center">Van dit voorbeeld naar live, zonder gedoe.</h2>
<ol class="steps" role="list">
<li><span>1</span><strong>15 minuten bellen</strong><p>We kijken samen of het past bij {e(merk)}. Geen verplichtingen.</p></li>
<li><span>2</span><strong>Eerste ronde live</strong><p>Deze advertenties, bijgeschaafd met jullie feedback, en de eerste nieuwsbrief.</p></li>
<li><span>3</span><strong>Elke week beter</strong><p>Nieuwe invalshoeken testen, budget naar wat werkt en een korte update van wat we zien.</p></li>
</ol>
<div class="calc-slot"></div>
</div></section>

<section class="end-sec" id="contact"><div class="end"><div class="end-in">
<h2>Zullen we 15 minuten bellen over {e(merk)}?</h2>
<p class="lead">Kies zelf een moment. Liever eerst appen of mailen kan ook.</p>
<div class="cta-row center"><a class="btn btn-white" href="{MEET}">Plan een gesprek</a><a class="btn btn-glass" href="{wa}">WhatsApp</a></div>
<p class="small"><a href="{mailto}">{MAIL}</a> · <a href="tel:+31643003935">+31 6 43003935</a></p>
{end_img}
</div>
<footer class="foot"><p>Deze voorbeelden zijn gemaakt door {AGENCY}, niet door of in opdracht van {e(merk)}. Foto's, namen, reviews en productinformatie zijn van {e(merk)} ({e(d["domein"])}) en alleen gebruikt om te laten zien wat er kan.{ai} Liever dat deze pagina verdwijnt? Mail <a href="mailto:{MAIL}">{MAIL}</a>, dan haal ik hem dezelfde dag offline.</p>
<p>{AGENCY}. Onderdeel van Digital Essence · KVK 86724363</p></footer>
</div></section>
</main>

<div class="dock" aria-hidden="true"><a class="btn btn-yellow" href="{MEET}" tabindex="-1">Plan 15 minuten met Issey</a><a class="btn btn-wa btn-icon" href="{wa}" tabindex="-1" aria-label="WhatsApp"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3-.2.2-.8.8-.8 2s.8 2.3.9 2.5c.1.2 1.6 2.5 4 3.5 1.5.6 2.1.7 2.8.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.2-.2-.4-.3Z"/></svg></a></div>

<dialog class="lb" aria-label="Advertenties groot"><div class="lb-track">{slides}</div>
<div class="lb-bar"><button class="lb-prev" aria-label="Vorige">‹</button><span class="lb-count"></span><button class="lb-next" aria-label="Volgende">›</button></div>
<button class="lb-close" aria-label="Sluiten">✕</button></dialog>
<script src="../assets/v8.js?v=2" defer></script>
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
