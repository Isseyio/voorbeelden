// v8-voorbeeldpagina's: foto van Issey, lightbox, nieuwsbrief openklappen, vaste knop onderin, rekenvoorbeeld.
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
  document.querySelectorAll('.mail-more').forEach(b => b.addEventListener('click', () => b.closest('.mail').classList.add('open')));

  // Header-lijn en vaste knop onderin zodra de bezoeker voorbij de advertenties scrolt.
  const top = document.querySelector('.top'), dock = document.querySelector('.dock');
  const phones = document.querySelector('.phones'), end = document.querySelector('.end-sec');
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
