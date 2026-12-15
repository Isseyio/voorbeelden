#!/usr/bin/env python3
"""v8-voorbeeldpagina (12-2026) in de huisstijl van Soulful Agency (soulfulagency.com).

Kort en beeld-eerst: een hand met telefoon met hun eigen advertentie bovenaan, de advertenties,
een persoonlijke noot van Issey als WhatsApp-chat, de nieuwsbrieven in een nagebouwde Gmail-inbox (met de enveloppen van soulfulagency.com als intro),
hoe we starten en één afspraak-knop.
Stijl: Care Sans-achtig schreefloos (Figtree als webfont), inkt/wit, gele en blauwe knoppen,
geen schreefletters, geen hoofdletters, geen badges.

Gebruik:  python3 tools/v8/build_page.py <slug> [--preview]
Invoer:   brands/<slug>.json in het v7-formaat (zie tools/v7/README.md). Optioneel extra: "kop_kort".
          Beelden: <slug>/src/*.png (zoals v7) of, als die er niet zijn, de bestaande <slug>/img/*.jpg.
Uitvoer:  <slug>/index.html (of <slug>/v8.html met --preview, niet committen) en <slug>/img/
          (o.a. hand.webp: hand met telefoon en advertentie 1, gemaakt met tools/v8/phone.py).
"""
import html, json, re, sys
from pathlib import Path
from urllib.parse import quote

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "v7"))
sys.path.insert(0, str(ROOT / "tools" / "v8"))
from phone import compose  # noqa: E402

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


def phones(slug):
    """Hand met telefoon (Issey's eigen beeld van soulfulagency.com) met advertentie 1 erin."""
    img = ROOT / slug / "img"
    tmp = img / "_hand.png"
    compose(str(SA / "hand-light.png"), str(img / "ad1.jpg"), (249, 29, 718, 1030), 64, island=(410, 41, 556, 84), out=str(tmp))
    Image.open(tmp).save(img / "hand.webp", "WEBP", quality=84, method=6)
    tmp.unlink()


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
    phones(slug)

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

    sc_caps = "".join(
        f'<div class="sc-cap" data-i="{i-1}"><span>{FASE[a["fase"]][1]} · {i} van {n}</span><h3>{e(a["titel"])}</h3><p>{e(a.get("waarom", ""))}</p></div>'
        for i, a in enumerate(ads, 1)
    )
    sc_dots = "".join(f'<li><button type="button" data-i="{i}" aria-label="Advertentie {i+1}"></button></li>' for i in range(n))
    sc_cards = "".join(
        f'<img class="sc-card" data-i="{i-1}" src="img/ad{i}-s.jpg" width="540" height="960" alt="" loading="lazy" decoding="async">'
        for i in range(1, n + 1)
    )
    sc_bars = "".join('<i><b></b></i>' for _ in range(n))
    sc_imgs = "".join(
        f'<img src="img/ad{i}-s.jpg" srcset="img/ad{i}-s.jpg 540w, img/ad{i}.jpg 1080w" sizes="300px" width="540" height="960" '
        f'alt="Advertentie {i} voor {e(merk)}: {e(a.get("alt") or a["titel"])}" loading="{"eager" if i <= 2 else "lazy"}" decoding="async">'
        for i, a in enumerate(ads, 1)
    )

    gm_rows, gm_msgs = "", ""
    tijden = ["09:41", "08:12"]
    for k, m in enumerate(mails):
        f = "mail.jpg" if k == 0 else "mail2.jpg"
        if not (ROOT / slug / "img" / f).exists():
            continue
        snip = " · ".join(m.get("punten", [])[:2]) or m.get("kop", "")
        av = f'<span class="gm-av" style="background:{e(accent)}">{ini}</span>'
        gm_rows += (
            f'<li><button class="gm-row" type="button" data-m="{k}">{av}<span class="gm-from">{e(merk)}</span>'
            f'<span class="gm-line"><b>{e(m["onderwerp"])}</b><span> – {e(snip)}</span></span><span class="gm-time">{tijden[k % 2]}</span></button></li>'
        )
        gm_msgs += (
            f'<article class="gm-msg" data-m="{k}" hidden><div class="gm-msg-head"><button class="gm-back" type="button" aria-label="Terug naar inbox">'
            f'<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M20 11H7.8l5.6-5.6L12 4l-8 8 8 8 1.4-1.4L7.8 13H20z"/></svg></button>'
            f'<h3>{e(m["onderwerp"])}</h3></div>'
            f'<div class="gm-sender">{av}<div><b>{e(merk)}</b><span>aan mij</span></div><span class="gm-time">{tijden[k % 2]}</span></div>'
            f'<div class="gm-mail"><img src="img/{f}" width="{Image.open(ROOT / slug / "img" / f).width}" height="{Image.open(ROOT / slug / "img" / f).height}" alt="Voorbeeldnieuwsbrief voor {e(merk)}: {e(m["onderwerp"])}" loading="lazy" decoding="async"></div></article>'
        )
    n_mail = gm_rows.count('class="gm-row"')
    gm_side = "".join(
        f'<li class="{c}"><span>{t}</span>{f"<b>{n_mail}</b>" if c == "on" else ""}</li>'
        for c, t in (("on", "Inbox"), ("", "Met ster"), ("", "Gesnoozed"), ("", "Verzonden"), ("", "Concepten"))
    )

    slides = "".join(
        f'<figure class="lb-slide"><img src="img/ad{i}.jpg" width="1080" height="1920" alt="Advertentie {i}: {e(a["titel"])}" loading="lazy" decoding="async">'
        f'<figcaption><span>{i} van {n} · {FASE[a["fase"]][1]} · {e(a["titel"])}</span>{e(a.get("waarom", ""))}</figcaption></figure>'
        for i, a in enumerate(ads, 1)
    )
    obs = d.get("funnel_obs", "")
    if obs.lower().startswith("wat ik zag:"):
        obs = obs[11:].strip()
    def chunks(text, maxlen=150):
        out, cur = [], ""
        for zin in re.split(r"(?<=[.!?])\s+", text.strip()):
            if cur and len(cur) + len(zin) + 1 > maxlen:
                out.append(cur)
                cur = zin
            else:
                cur = f"{cur} {zin}".strip()
        return out + ([cur] if cur else [])
    berichten = chunks(d["noot"]) + (chunks("Wat me opviel: " + obs[:1].lower() + obs[1:]) if obs else [])
    tijden_wa = ["09:38", "09:38", "09:39", "09:39", "09:40", "09:40", "09:41", "09:41"]
    wa_bubbles = "".join(
        f'<p class="wa-msg{" wa-first" if k == 0 else ""}">{e(t)}<time>{tijden_wa[min(k, 7)]}</time></p>' for k, t in enumerate(berichten)
    )
    ai = (" Sommige sfeerbeelden zijn deels met AI gemaakt; de producten zijn jullie eigen productfoto's." if d.get("ai_sfeer") else "")
    avatar = '<span class="me-photo me-mono wa-av" aria-hidden="true">IK</span>'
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
<link rel="stylesheet" href="../assets/v8.css?v=4">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
</head>
<body>
<header class="top"><div class="wrap top-in"><a class="logo" href="{SITE}">Soulful</a>
<a class="btn btn-sm btn-ink" href="{MEET}">Plan een gesprek</a></div></header>
<main>

<section class="hero-sec"><div class="zm zm-hero" data-full="1"><div class="zm-stick">
<p class="zm-word zm-top" aria-hidden="true">{tw} advertenties</p>
<div class="end hero-card">
<div class="end-copy">
<p class="for">Voor {e(merk)}, van Issey Kooijmans</p>
<h1>{e(kop)}</h1>
<p class="lead">{e(intro)}</p>
</div>
<img class="end-hand" src="img/hand.webp" width="850" height="1236" alt="Advertentie 1 voor {e(merk)} op een telefoon" decoding="async" fetchpriority="high">
</div>
<p class="zm-word zm-bot" aria-hidden="true">voor {e(merk)}.</p>
</div></div></section>

<section class="sec" id="advertenties"><div class="wrap center">
<h2>{tw} advertenties, elk met een eigen reden om te kopen.</h2>
<p class="lead sc-hint">Scroll door de advertenties. Tik op de telefoon om hem groot te bekijken.</p>
<p class="lead nojs-hint">Tik op een advertentie om hem groot te bekijken.</p>
</div>
<div class="sc" style="--n:{n}" aria-label="Advertenties voor {e(merk)}">
<div class="sc-stick"><div class="sc-stage">
<div class="sc-copy">{sc_caps}<ol class="sc-dots" role="list">{sc_dots}</ol></div>
<div class="sc-stack">{sc_cards}
<button class="sc-phone ph-btn" data-i="0" aria-label="Bekijk deze advertentie groot"><span class="sc-screen">
<span class="sc-bars">{sc_bars}</span>
<span class="sc-ig"><span class="ph-av">{ini}</span><span class="ph-name">{e(merk)}<small>Gesponsord</small></span></span>
<span class="sc-view"><span class="sc-strip">{sc_imgs}</span></span>
<span class="sc-cta">Meer informatie<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="m9 6 6 6-6 6-1.4-1.4 4.6-4.6-4.6-4.6z"/></svg></span>
</span></button>
</div>
</div></div>
</div>
<ul class="phones" role="list" style="--n:{n}">{cards}</ul>
</section>

<section class="sec wa-sec" id="bericht"><div class="wrap center">
<p class="sv-kicker">Een berichtje van Issey</p>
<div class="wa" aria-label="Bericht van Issey Kooijmans">
<div class="wa-top"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M20 11H7.8l5.6-5.6L12 4l-8 8 8 8 1.4-1.4L7.8 13H20z"/></svg>{avatar}<div><b>Issey Kooijmans</b><span class="wa-status">online</span></div></div>
<div class="wa-body"><p class="wa-day">Vandaag</p>{wa_bubbles}<div class="wa-typing" aria-hidden="true"><i></i><i></i><i></i></div></div>
<a class="wa-input" href="{wa}"><span>Stuur Issey een bericht</span><span class="wa-send"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M3.4 20.4 21 12 3.4 3.6 3.4 10l12.6 2-12.6 2z"/></svg></span></a>
</div>
</div></section>

{f"""<section class="sec mails-sec" id="nieuwsbrief"><div class="wrap center">
<img class="envelopes" src="../assets/sa/envelopes.webp" width="900" height="531" alt="" loading="lazy" decoding="async">
<h2>En dit komt binnen bij jullie klanten.</h2>
<p class="lead">{TELWOORD.get(n_mail, str(n_mail))} {"nieuwsbrief" if n_mail == 1 else "nieuwsbrieven"} in de stijl van {e(merk)}. Tik op een mail om hem te openen.</p>
</div>
<div class="wrap"><div class="gm" aria-label="Voorbeeld van een inbox">
<div class="gm-top"><span class="gm-burger" aria-hidden="true"></span><div class="gm-search"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M15.5 14h-.8l-.3-.3A6.5 6.5 0 1 0 14 15.5l.3.3v.8l5 5 1.5-1.5-5-5Zm-6 0a4.5 4.5 0 1 1 0-9 4.5 4.5 0 0 1 0 9Z"/></svg>Zoeken in e-mail</div><span class="gm-me" aria-hidden="true">{ini}</span></div>
<div class="gm-body"><ul class="gm-side" role="list"><li class="gm-compose">Opstellen</li>{gm_side}</ul>
<div class="gm-main"><div class="gm-inbox"><div class="gm-tabs"><span class="on">Primair</span><span>Promoties</span><span>Sociaal</span></div><ul class="gm-list" role="list">{gm_rows}</ul></div>{gm_msgs}</div></div>
</div></div>
</section>""" if gm_rows else ""}

<section class="sec start-sec"><div class="wrap">
<h2 class="center">Van dit voorbeeld naar live, zonder gedoe.</h2>
<ol class="steps" role="list">
<li><span>1</span><strong>30 minuten bellen</strong><p>We kijken samen of het past bij {e(merk)}. Geen verplichtingen.</p></li>
<li><span>2</span><strong>Eerste ronde live</strong><p>Deze advertenties, bijgeschaafd met jullie feedback, en de eerste nieuwsbrief.</p></li>
<li><span>3</span><strong>Elke week beter</strong><p>Nieuwe invalshoeken testen, budget naar wat werkt en een korte update van wat we zien.</p></li>
</ol>
<div class="calc-slot"></div>
</div></section>

<section class="sec sv-sec" id="diensten"><div class="wrap center">
<p class="sv-kicker"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M12 2l2.4 7.6H22l-6.2 4.5 2.4 7.6L12 17.2l-6.2 4.5 2.4-7.6L2 9.6h7.6z"/></svg>Meer dan advertenties</p>
<h2>Ook de rest van de winkel kan beter.</h2>
<p class="lead">Advertenties brengen bezoekers. Daarna helpen we ook met wat ze laat kopen, en met meer per bestelling.</p>
<ul class="sv-pills" role="list"><li class="sv-pill"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10v4h3l5 4V6L7 10H4Z"/><path d="M16 9a4 4 0 0 1 0 6"/></svg>Advertenties op Meta</li><li class="sv-pill sv-ink"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 17 10 11l4 4 6-7"/><path d="M15 8h5v5"/></svg>Hogere orderwaarde</li><li class="sv-pill"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>E-mailmarketing</li><li class="sv-pill sv-ink"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r=".6"/></svg>Conversie-optimalisatie</li><li class="sv-pill"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M7 6.5h.01M10 6.5h.01"/></svg>Webdesign</li><li class="sv-pill sv-ink"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 4 7v5c0 5 3.5 8 8 9 4.5-1 8-4 8-9V7l-8-4Z"/><path d="m9 12 2 2 4-4"/></svg>Branding</li></ul>
</div></section>

<section class="end-sec" id="contact"><div class="zm"><div class="zm-stick">
<p class="zm-word zm-top" aria-hidden="true">Zullen we</p>
<div class="end">
<div class="end-copy">
<p class="for">Voor {e(merk)}, van Issey Kooijmans</p>
<h2>Zullen we 30 minuten bellen over {e(merk)}?</h2>
<p class="lead">Kies zelf een moment. Liever eerst appen of mailen kan ook.</p>
<div class="cta-row"><a class="btn btn-white" href="{MEET}">Plan een gesprek</a><a class="btn btn-glass" href="{wa}">WhatsApp</a></div>
<p class="small"><a href="{mailto}">{MAIL}</a> · <a href="tel:+31643003935">+31 6 43003935</a></p>
</div>
<img class="end-hand" src="img/hand.webp" width="850" height="1236" alt="" loading="lazy" decoding="async">
</div>
<p class="zm-word zm-bot" aria-hidden="true">30 minuten bellen?</p>
</div></div>
<footer class="foot"><p>Deze voorbeelden zijn gemaakt door {AGENCY}, niet door of in opdracht van {e(merk)}. Foto's, namen, reviews en productinformatie zijn van {e(merk)} ({e(d["domein"])}) en alleen gebruikt om te laten zien wat er kan.{ai} Liever dat deze pagina verdwijnt? Mail <a href="mailto:{MAIL}">{MAIL}</a>, dan haal ik hem dezelfde dag offline.</p>
<p>{AGENCY}. Onderdeel van Digital Essence · KVK 86724363</p></footer>
</section>
</main>

<div class="dock" aria-hidden="true"><a class="btn btn-white" href="{MEET}" tabindex="-1">Plan 30 minuten met Issey</a><a class="btn btn-wa btn-icon" href="{wa}" tabindex="-1" aria-label="WhatsApp"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3-.2.2-.8.8-.8 2s.8 2.3.9 2.5c.1.2 1.6 2.5 4 3.5 1.5.6 2.1.7 2.8.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.2-.2-.4-.3Z"/></svg></a></div>

<dialog class="lb" aria-label="Advertenties groot"><div class="lb-track">{slides}</div>
<div class="lb-bar"><button class="lb-prev" aria-label="Vorige">‹</button><span class="lb-count"></span><button class="lb-next" aria-label="Volgende">›</button></div>
<button class="lb-close" aria-label="Sluiten">✕</button></dialog>
<script src="../assets/v8.js?v=4" defer></script>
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
