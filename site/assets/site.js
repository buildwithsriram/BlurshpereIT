const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, small = matchMedia('(max-width: 900px)');

// Navigation
const bar = $('.top'), nav = $('#nav'), burger = $('.burger'), drop = $('.drop'), more = $('.more');
const toggle = (box, btn, on) => { box.classList.toggle('open', on); btn.setAttribute('aria-expanded', on); };
burger.addEventListener('click', () => toggle(nav, burger, !nav.classList.contains('open')));
more.addEventListener('click', () => toggle(drop, more, small.matches || !drop.matches(':hover') ? !drop.classList.contains('open') : true));
let leave;
drop.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse' && !small.matches) { clearTimeout(leave); toggle(drop, more, true); } });
drop.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse' && !small.matches) leave = setTimeout(() => toggle(drop, more, false), 180); });
drop.addEventListener('focusout', e => { if (!drop.contains(e.relatedTarget) && !small.matches) toggle(drop, more, false); });
document.addEventListener('pointerdown', e => { if (!small.matches && !drop.contains(e.target)) toggle(drop, more, false); if (small.matches && !bar.contains(e.target)) toggle(nav, burger, false); });
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  if (drop.classList.contains('open')) { toggle(drop, more, false); more.focus(); }
  else if (nav.classList.contains('open')) { toggle(nav, burger, false); burger.focus(); }
});

// Headings arrive word by word; one fills with colour as you scroll
const split = h => { let i = 0; const walk = n => [...n.childNodes].forEach(c => { if (c.nodeType === 1) return walk(c); const f = document.createDocumentFragment(); c.textContent.split(/(\s+)/).forEach(t => { if (!t.trim()) return f.append(t); const s = document.createElement('span'); s.textContent = t; s.style.setProperty('--i', i++); f.append(s); }); c.replaceWith(f); }); walk(h); };
const fill = $('.fill'); split(fill); const words = $$('span', fill);
if (!still) $$('main h2:not(.fill)').forEach(h => { split(h); h.classList.add('words'); });

// Button labels roll over on hover
$$('.btn b').forEach(b => { const r = document.createElement('span'); r.className = 'roll'; r.innerHTML = `<span style="display:block">${b.innerHTML}</span><span style="display:block" aria-hidden="true">${b.innerHTML}</span>`; b.replaceChildren(r); });

// Scroll: returning header, parallax, colour fill
$$('.chips span').forEach(c => c.style.setProperty('--d', c.dataset.drift));
const moving = [$('.hero .photo img'), $('.why .photo img'), $('.cta .photo img'), $('.chips')];
let y0 = scrollY, queued = false;
const frame = () => {
  queued = false; const y = scrollY, H = innerHeight, stuck = y > 260;
  if (stuck !== bar.classList.contains('stuck')) { bar.classList.add('still'); bar.classList.toggle('stuck', stuck); bar.classList.remove('back'); bar.offsetWidth; bar.classList.remove('still'); }
  if (Math.abs(y - y0) > 6) { bar.classList.toggle('back', y < y0 || nav.classList.contains('open') || bar.contains(document.activeElement)); y0 = y; }
  if (!still) moving.forEach((m, i) => { const r = m.closest('section,.intro').getBoundingClientRect(); if (r.bottom > 0 && r.top < H) m.style.setProperty('--p', i ? ((r.top + r.height / 2 - H / 2) / (H / 2 + r.height / 2)).toFixed(3) : (-r.top / r.height).toFixed(3)); });
  const r = fill.getBoundingClientRect(), seen = (H * .85 - r.top) / (H * .45);
  words.forEach((w, i) => w.classList.toggle('lit', still || seen > (i + .5) / words.length));
};
const tick = () => { if (!queued) { queued = true; requestAnimationFrame(frame); } };
addEventListener('scroll', tick, { passive: true }); addEventListener('resize', tick); frame();
bar.addEventListener('focusin', () => bar.classList.add('back'));

// Reveal on scroll
const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
$$('.facts li,.card,.cells li,.stage li').forEach((n, i, a) => { n.classList.add('rise'); n.style.setProperty('--w', ([...n.parentNode.children].indexOf(n) % 3) * .09 + 's'); io.observe(n); });
$$('.head,.line,.ticks,.why .txt,.cta .txt,.intro .tag').forEach(n => io.observe(n));
