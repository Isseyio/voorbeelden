// v8-voorbeeldpagina's: foto van Issey, lightbox, Gmail-inbox met nieuwsbrieven, vaste knop onderin, rekenvoorbeeld.
document.documentElement.classList.add('js');

(() => {
  // Advertenties: één telefoon blijft staan tijdens het scrollen; de advertenties schuiven erdoor (met even rust per advertentie),
  // de vorige en volgende staan half erachter, en fase, titel en reden wisselen mee.
  const sc = document.querySelector('.sc');
  if (!sc) return;
  const stick = sc.querySelector('.sc-stick'), phone = sc.querySelector('.sc-phone');
  const cards = [...sc.querySelectorAll('.sc-card')], caps = [...sc.querySelectorAll('.sc-cap')];
  const dots = [...sc.querySelectorAll('.sc-dots li')], bars = [...sc.querySelectorAll('.sc-bars b')];
  const n = caps.length;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const top = () => parseFloat(getComputedStyle(stick).top) || 0;
  let cur = -1;
  const set = i => {
    if (i === cur) return;
    cur = i;
    cards.forEach((c, k) => { c.classList.toggle('prev', k === i - 1); c.classList.toggle('next', k === i + 1); });
    caps.forEach((c, k) => c.classList.toggle('on', k === i));
    dots.forEach((d, k) => d.classList.toggle('on', k === i));
    phone.dataset.i = i;
  };
  const update = () => {
    const range = sc.offsetHeight - stick.offsetHeight;
    const t = range > 0 ? clamp((top() - sc.getBoundingClientRect().top) / range, 0, 1) : 0;
    const raw = t * (n - 1), i = Math.floor(raw), f = raw - i;
    const p = raw >= n - 1 ? n - 1 : i + ease(clamp((f - .3) / .4, 0, 1));
    sc.style.setProperty('--p', p.toFixed(4));
    const s = t * n;
    bars.forEach((b, k) => b.style.setProperty('--f', clamp(s - k, 0, 1).toFixed(3)));
    set(Math.round(p));
  };
  dots.forEach((d, k) => d.querySelector('button').addEventListener('click', () => {
    const range = sc.offsetHeight - stick.offsetHeight;
    const y = sc.getBoundingClientRect().top + window.scrollY - top() + range * (k / Math.max(1, n - 1));
    window.scrollTo({ top: y, behavior: 'smooth' });
  }));
  window.addEventListener('scroll', () => requestAnimationFrame(update), { passive: true });
  window.addEventListener('resize', update);
  update();
})();

(() => {
  // Diensten: de pillen komen één voor één binnen.
  const sv = document.querySelector('.sv-sec');
  if (!sv) return;
  if (!('IntersectionObserver' in window)) return sv.classList.add('in');
  const io = new IntersectionObserver(([en]) => { if (en.isIntersecting) { sv.classList.add('in'); io.disconnect(); } }, { threshold: .3 });
  io.observe(sv);
})();

(() => {
  // Afsluiter: kleine kaart (hand met telefoon) tussen "Zullen we" en "30 minuten bellen?", die bij het scrollen uitgroeit tot de hele kaart.
  // De hero (data-full) doet hetzelfde, maar groeit uit tot de volle breedte zonder ronde hoeken.
  document.querySelectorAll('.zm').forEach(zm => {
  const full = zm.dataset.full === '1';
  const stick = zm.querySelector('.zm-stick'), card = zm.querySelector('.end'), hand = zm.querySelector('.end-hand');
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => 1 - Math.pow(1 - t, 3);
  const update = () => {
    const range = zm.offsetHeight - stick.offsetHeight;
    const top = parseFloat(getComputedStyle(stick).top) || 0;
    const t = range > 0 ? clamp((top - zm.getBoundingClientRect().top) / range, 0, 1) : 1;
    const e = ease(clamp(t / .7, 0, 1)), k = 1 - e;
    const W = card.offsetWidth, H = card.offsetHeight, cardTop = card.offsetTop, S = stick.offsetHeight;
    const pad = Math.min(32, W * .06);
    const wl = Math.max(0, hand.offsetLeft - pad), wr = Math.min(W, hand.offsetLeft + hand.offsetWidth + pad);
    const wt = Math.max(0, hand.offsetTop - pad * 1.6), wb = H;
    const dy = (S / 2 - (cardTop + (wt + wb) / 2)) * k;
    const dx = (W / 2 - (wl + wr) / 2) * k;
    const st = card.style;
    st.setProperty('--dx', dx.toFixed(1) + 'px');
    st.setProperty('--ct', (wt * k).toFixed(1) + 'px');
    st.setProperty('--cr', ((W - wr) * k).toFixed(1) + 'px');
    st.setProperty('--cb', '0px');
    st.setProperty('--cl', (wl * k).toFixed(1) + 'px');
    st.setProperty('--dy', dy.toFixed(1) + 'px');
    st.setProperty('--c', clamp((t - .6) / .3, 0, 1).toFixed(3));
    if (full) st.setProperty('--zr', (28 * k).toFixed(1) + 'px');
    const winTop = cardTop + dy + wt * k, winBot = cardTop + dy + H;
    zm.style.setProperty('--wt', (winTop - 14) + 'px');
    zm.style.setProperty('--wb', (winBot + 14) + 'px');
    zm.style.setProperty('--w', clamp(1 - e * 2.2, 0, 1).toFixed(3));
  };
  window.addEventListener('scroll', () => requestAnimationFrame(update), { passive: true });
  window.addEventListener('resize', update);
  window.addEventListener('load', update);
  update();
  });
})();

(() => {
  // Nieuwsbrieven: enveloppen en inbox komen binnen zodra de sectie in beeld is; tik op een mail om hem te openen.
  const sec = document.querySelector('.mails-sec'), gm = document.querySelector('.gm');
  if (!sec || !gm) return;
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(([en]) => { if (en.isIntersecting) { sec.classList.add('in'); io.disconnect(); } }, { threshold: .2 });
    io.observe(sec);
  } else sec.classList.add('in');
  const rows = [...gm.querySelectorAll('.gm-row')], msgs = [...gm.querySelectorAll('.gm-msg')];
  const wide = window.matchMedia('(min-width: 1000px)');
  const open = (k, scroll) => {
    msgs.forEach(m => { m.hidden = m.dataset.m !== String(k); });
    rows.forEach(r => r.classList.toggle('sel', r.dataset.m === String(k)));
    gm.classList.add('reading');
    if (scroll && !wide.matches) gm.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };
  const back = () => {
    if (wide.matches) return;
    msgs.forEach(m => { m.hidden = true; });
    rows.forEach(r => r.classList.remove('sel'));
    gm.classList.remove('reading');
  };
  rows.forEach(r => r.addEventListener('click', () => open(r.dataset.m, true)));
  gm.querySelectorAll('.gm-back').forEach(b => b.addEventListener('click', back));
  const init = () => { if (wide.matches) open(gm.querySelector('.gm-row.sel')?.dataset.m ?? rows[0]?.dataset.m ?? 0, false); };
  init();
  wide.addEventListener?.('change', () => { if (wide.matches) init(); else back(); });
})();
(() => {
  // Foto van Issey vervangt het monogram zodra assets/issey.jpg bestaat.
  const monos = document.querySelectorAll('.me-mono');
  if (!monos.length) return;
  const im = new Image();
  im.onload = () => monos.forEach(el => {
    const i = document.createElement('img');
    i.className = 'me-photo'; i.src = im.src; i.alt = 'Issey Kooijmans'; i.width = 104; i.height = 104;
    el.replaceWith(i);
  });
  const fallback = 'https://framerusercontent.com/images/XVQUjl2gQ9UFJzeQzPjpBYq510.jpg?scale-down-to=256';
  im.onerror = () => { if (im.src !== fallback) im.src = fallback; };
  im.src = new URL('../assets/issey.jpg', document.baseURI).href;
})();

(() => {
  // Header-lijn en vaste knop onderin zodra de bezoeker voorbij de advertenties scrolt.
  const top = document.querySelector('.top'), dock = document.querySelector('.dock');
  const phones = document.querySelector('#advertenties'), end = document.querySelector('.end-sec');
  let endVisible = false;
  if (end && 'IntersectionObserver' in window) {
    new IntersectionObserver(([en]) => { endVisible = en.isIntersecting; onScroll(); }).observe(end);
  }
  const onScroll = () => {
    const y = window.scrollY;
    top && top.classList.toggle('scrolled', y > 8);
    if (dock && phones) {
      const past = phones.getBoundingClientRect().bottom < 0;
      const show = past && !endVisible;
      dock.classList.toggle('show', show);
      dock.setAttribute('aria-hidden', show ? 'false' : 'true');
      dock.querySelectorAll('a').forEach(a => a.tabIndex = show ? 0 : -1);
    }
  };
  window.addEventListener('scroll', () => requestAnimationFrame(onScroll), { passive: true });
  onScroll();

  // Lightbox
  const dlg = document.querySelector('.lb');
  if (!dlg) return;
  const track = dlg.querySelector('.lb-track');
  const slides = [...dlg.querySelectorAll('.lb-slide')];
  const count = dlg.querySelector('.lb-count');
  const cur = () => Math.round(track.scrollLeft / track.clientWidth);
  const label = () => { count.textContent = `${cur() + 1} / ${slides.length}`; };
  const go = (i, smooth = true) => {
    i = Math.max(0, Math.min(slides.length - 1, i));
    track.scrollTo({ left: i * track.clientWidth, behavior: smooth ? 'smooth' : 'auto' });
  };
  document.querySelectorAll('.ph-btn').forEach(b => b.addEventListener('click', () => {
    slides.forEach(s => { const i = s.querySelector('img'); if (i) i.loading = 'eager'; });
    dlg.showModal();
    document.documentElement.style.overflow = 'hidden';
    requestAnimationFrame(() => { go(+b.dataset.i, false); label(); });
  }));
  dlg.addEventListener('close', () => { document.documentElement.style.overflow = ''; });
  dlg.querySelector('.lb-close').addEventListener('click', () => dlg.close());
  dlg.querySelector('.lb-prev').addEventListener('click', () => go(cur() - 1));
  dlg.querySelector('.lb-next').addEventListener('click', () => go(cur() + 1));
  track.addEventListener('scroll', () => requestAnimationFrame(label), { passive: true });
  track.addEventListener('click', e => { if (e.target === track || e.target.classList.contains('lb-slide')) dlg.close(); });
  dlg.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight') go(cur() + 1);
    if (e.key === 'ArrowLeft') go(cur() - 1);
  });
})();

(() => {
  // Rekenvoorbeeld advertenties: budget per dag → omzet per maand (branchegemiddelde e-commerce, ROAS 2–3).
  const slot = document.querySelector('.calc-slot');
  if (!slot) return;
  const eur = new Intl.NumberFormat('nl-NL', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 });
  const nice = v => Math.round(v / (v < 20000 ? 50 : 100)) * (v < 20000 ? 50 : 100);
  const ROAS = [2, 2.5, 3], DAGEN = 30;
  slot.outerHTML = `
    <div class="calc" id="rekenvoorbeeld">
      <div>
        <h3>Wat kan het opleveren?</h3>
        <label for="calc-budget">Advertentiebudget per dag <output id="calc-budget-v"></output></label>
        <input type="range" id="calc-budget" min="10" max="300" step="5" value="50">
      </div>
      <div class="calc-out"><strong id="calc-ads"></strong><span>omzet per maand, ongeveer</span>
      <em id="calc-ads-sub"></em></div>
    </div>`;
  const $ = id => document.getElementById(id);
  const update = () => {
    const b = +$('calc-budget').value, m = b * DAGEN;
    $('calc-budget-v').textContent = eur.format(b);
    $('calc-ads').textContent = eur.format(nice(m * ROAS[1]));
    $('calc-ads-sub').textContent = `Vaak tussen ${eur.format(nice(m * ROAS[0]))} en ${eur.format(nice(m * ROAS[2]))} bij ${eur.format(m)} budget per maand. Gebaseerd op gemiddelden voor webshops op Instagram en Facebook (2 tot 3 keer het budget); geen garantie.`;
  };
  $('calc-budget').addEventListener('input', update);
  update();
})();

(() => {
  // WhatsApp-berichtjes van Issey komen een voor een binnen, met "typt..." ertussen.
  const sec = document.querySelector('.wa-sec');
  if (!sec) return;
  const msgs = [...sec.querySelectorAll('.wa-msg')], status = sec.querySelector('.wa-status');
  const all = () => { msgs.forEach(m => m.classList.add('show')); sec.classList.remove('typing'); if (status) status.textContent = 'online'; };
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) { all(); return; }
  let i = 0;
  const next = () => {
    if (i >= msgs.length) { sec.classList.remove('typing'); if (status) status.textContent = 'online'; return; }
    sec.classList.add('typing'); if (status) status.textContent = 'typt...';
    const m = msgs[i];
    setTimeout(() => { sec.classList.remove('typing'); if (status) status.textContent = 'online'; m.classList.add('show'); i++; setTimeout(next, 250); },
      700 + Math.min(m.textContent.length * 8, 900));
  };
  const io = new IntersectionObserver(([en]) => { if (en.isIntersecting) { io.disconnect(); next(); } }, { threshold: .35 });
  io.observe(sec.querySelector('.wa') || sec);
})();
