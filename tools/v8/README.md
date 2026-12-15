# v8-voorbeeldpagina's (vanaf 15-12-2026)

Standaard voor elke nieuwe voorbeeldpagina. Pagina's die al verstuurd zijn (v3, v6, v7) blijven zoals ze zijn; niet opnieuw bouwen.

Wat anders is dan v7: de advertenties staan meteen bovenaan (als gesponsorde Instagram-posts in telefoonframes), daarna de persoonlijke noot van Issey met "Wat me opviel", één lijst "waarom deze vijf" (de vraag van de klant per advertentie, in plaats van de aparte uitleg over invalshoeken en funnel), de nieuwsbrieven als inbox, drie stappen "Hoe we starten" met een klein rekenvoorbeeld, en een afspraak-knop in de header. Op mobiel ongeveer half zo lang als v7.

Huisstijl: Soulful Agency (soulfulagency.com), zoals Issey vroeg op 15-12-2026. Schreefloos (Care Sans VF als die geladen is, anders Figtree van Google Fonts), donkere kaarten met een binnenpaneel, pilknoppen in geel, wit en inkt, zachte blauwe vlakken. Geen schreefletters, geen tekst in hoofdletters, geen badges of labels met achtergrond. Logo "Soulful", afspraaklink https://calendar.app.google/8tEMigygbhJpxmRa7, mail issey@soulfulagency.com.

In de hero staat een hand met telefoon (Issey's eigen beeld van de site, `assets/sa/hand-light.png`); `tools/v8/phone.py` plakt daar automatisch advertentie 1 in → `img/hand.webp`. Logo in inkt, knoppen wit of inkt (geen geel).

Volgorde: hero (over de volle breedte, zonder knoppen; begint als kleine kaart met de hand en telefoon tussen "Vijf advertenties" en "voor {merk}." en groeit bij het scrollen uit tot het hele scherm, net als de afsluiter), de advertenties (horizontale rij Instagram-posts om doorheen te swipen, met pijltjes; 15-12 ronde 7, de meescrollende telefoon is weg), "Zo groeien …merken op Instagram" (uit JSON `waarom`: kop, tekst, drie cijfers met haarlijnen, bron; wordt overgeslagen zonder `waarom.stats`), persoonlijke noot als nagebouwde WhatsApp-chat (de `noot` en `funnel_obs` worden in berichtjes van max. ~150 tekens geknipt die een voor een binnenkomen met "typt..."; het invoerveld linkt naar Issey's WhatsApp), de nieuwsbrieven in een nagebouwde Gmail-inbox met de enveloppen van soulfulagency.com (`assets/sa/envelopes.webp`) als intro, drie stappen met rekenvoorbeeld, "Zo kan een week eruitzien" (tijdlijn Ma–Vr die zich vult, plus drie korte afspraken), "Wat kan het opleveren?" als gewone donkere kaart, diensten (pillen klikbaar, alleen voor het effect; Meta en e-mailmarketing staan aan), afsluiter zonder foto (klein kaartje met de knoppen tussen "Zullen we" en "30 minuten bellen?", dat bij het scrollen uitgroeit tot de hele kaart). Geen vaste balk onderin; footertekst klein en gecentreerd. Gesprek = 30 minuten (Issey, 15-12). De losse sectie "waarom deze advertenties" is weg (15-12, Issey: wordt niet gelezen).

Werkwijze:
1. Maak de advertenties, nieuwsbrieven en `brands/<slug>.json` precies zoals in `tools/v7/README.md` (stap 1 t/m 4, zelfde JSON-velden, `"v":7` of `"v":8`).
2. Optioneel in de JSON: `"kop_kort"`, een korte kop bovenaan (max. ±8 woorden). Zonder kop_kort: "Vijf advertenties voor <merk>, klaar om te testen."
   `funnel_obs` wordt het blok "Wat me opviel" (een begin "Wat ik zag:" valt weg). Het veld `waarom` (stats) gebruikt v8 niet.
3. `python3 tools/v8/build_page.py <slug>` → `<slug>/index.html` en `<slug>/img/`. Met `--preview` schrijft hij `<slug>/v8.html` om te bekijken (staat in .gitignore). Let op: --preview maakt ook `img/hand.webp`; bij een al verstuurde pagina die weer weggooien.
4. Controleer op iPhone-formaat (Playwright via `python3 -m http.server`), dan committen en pushen naar main zoals in v7.

v8-pagina's laden alleen `assets/v8.css` en `assets/v8.js` (los van site.css/site.js, zodat oudere pagina's niet veranderen).
