const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, small = matchMedia('(max-width: 900px)');

// Menu
const bar = $('.top'), nav = $('#nav'), burger = $('.burger'), drop = $('.drop'), more = $('.more');
const toggle = (box, btn, on) => { box.classList.toggle('open', on); btn.setAttribute('aria-expanded', on); };
burger.addEventListener('click', () => toggle(nav, burger, !nav.classList.contains('open')));
more.addEventListener('click', () => toggle(drop, more, small.matches || !drop.matches(':hover') ? !drop.classList.contains('open') : true));
let leave;
drop.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse' && !small.matches) { clearTimeout(leave); toggle(drop, more, true); } });
drop.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse' && !small.matches) leave = setTimeout(() => toggle(drop, more, false), 220); });
drop.addEventListener('focusout', e => { if (e.relatedTarget && !drop.contains(e.relatedTarget) && !small.matches) toggle(drop, more, false); });
document.addEventListener('pointerdown', e => { if (!small.matches && !drop.contains(e.target)) toggle(drop, more, false); if (small.matches && !bar.contains(e.target)) toggle(nav, burger, false); });
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  if (drop.classList.contains('open')) { toggle(drop, more, false); more.focus(); }
  else if (nav.classList.contains('open')) { toggle(nav, burger, false); burger.focus(); }
});

if (!still && scrollY < 10) { bar.classList.add('land'); bar.addEventListener('animationend', e => { if (e.target === bar) bar.classList.remove('land'); }); }

// Headings: words rise from behind a mask; one headline fills with colour as you scroll
const el = (t, c) => { const n = document.createElement(t); if (c) n.className = c; return n; };
const split = (h, mask) => { let i = 0; const walk = n => [...n.childNodes].forEach(c => {
  if (c.nodeType === 1) return c.matches('.ip') ? 0 : walk(c);
  const f = document.createDocumentFragment();
  c.textContent.split(/(\s+)/).forEach(t => { if (!t.trim()) return f.append(t); const s = el('span', 'w'); s.style.setProperty('--i', i++); if (mask) { const k = el('i'); k.textContent = t; s.append(k); } else s.textContent = t; f.append(s); });
  c.replaceWith(f); }); walk(h); };
const fill = $('.fill'); if (fill) split(fill); const lit = fill ? $$('.w', fill) : [];
if (!still) {
  $$('main h2:not(.fill):not(.form h2), main h1').forEach(h => { split(h, true); h.classList.add('words'); });
  // Card titles roll letter by letter, on arrival and on hover
  $$('.promise h3').forEach(h => { const t = h.textContent, say = el('span', 'vh'), show = el('span', 'flip'); say.textContent = t; show.setAttribute('aria-hidden', 'true'); let i = 0; t.split(' ').forEach((w, n) => { const word = el('span', 'nb'); if (n) show.append(' '); [...w].forEach(c => { const k = el('i'); k.textContent = c; k.style.setProperty('--i', i++); word.append(k); }); show.append(word); }); h.replaceChildren(say, show); });
}

// Buttons: colour sweeps in from the left and the label changes at its edge
$$('.btn').forEach(b => { const s = el('span', 'sweep'); s.setAttribute('aria-hidden', 'true'); s.append(...$('b', b).cloneNode(true).childNodes); b.append(s); });

// Things that arrive one after another
$$('.form,.slate,.ticks,dl,.line').forEach(b => [...b.children].forEach((c, k) => c.style.setProperty('--k', k)));

// Scroll: returning menu, photo drift, colour fill
$$('.chips span').forEach(c => c.style.setProperty('--d', c.dataset.d));
const stairs = still ? [] : $$('.cards,.shots,.facts.four,.cells,.stage ul').map(u => { u.classList.add('stair'); const top = []; [...u.children].forEach(c => { const n = top.filter(x => Math.abs(x.offsetTop - c.offsetTop) < 4).length; c.style.setProperty('--col', u.matches('.cells') ? 0 : n); top.push(c); }); return u; });
const hero = $('.hero'), mark = $('.mark');
const moving = [...$$('[data-drift]').map(p => [$('img', p), p, p.dataset.drift === 'top']), ...$$('.chips').map(c => [c, c.parentNode, false])];
let y0 = scrollY, queued = false;
const frame = () => {
  queued = false; const y = scrollY, H = innerHeight, stuck = y > 260;
  if (stuck !== bar.classList.contains('stuck')) { bar.classList.add('still'); bar.classList.toggle('stuck', stuck); bar.classList.remove('back'); bar.offsetWidth; bar.classList.remove('still'); }
  if (Math.abs(y - y0) > 6) { bar.classList.toggle('back', y < y0 || nav.classList.contains('open') || bar.contains(document.activeElement)); if (y > y0 && !small.matches && !drop.contains(document.activeElement)) toggle(drop, more, false); y0 = y; }
  if (!still) moving.forEach(([m, box, top]) => { const r = box.getBoundingClientRect(); if (r.bottom > 0 && r.top < H) m.style.setProperty('--p', (top ? -r.top / r.height : (r.top + r.height / 2 - H / 2) / (H / 2 + r.height / 2)).toFixed(3)); });
  if (!still && hero && !small.matches) { const v = Math.min(1, Math.max(0, y / hero.offsetHeight)); hero.style.setProperty('--p', v.toFixed(3)); hero.style.setProperty('--away', 90); }
  if (!still && mark) { const r = mark.getBoundingClientRect(); mark.style.setProperty('--rise', Math.min(1, Math.max(0, (r.top + r.height - H) / (r.height * 1.6) + .35)).toFixed(3)); }
  stairs.forEach(u => { const r = u.getBoundingClientRect(); if (r.top < H * 1.3 && r.bottom > 0) u.style.setProperty('--st', (52 * (1 - Math.min(1, Math.max(0, (H - r.top) / (H * .72))))).toFixed(1)); });
  if (fill) { const r = fill.getBoundingClientRect(), seen = (H * .85 - r.top) / (H * .45); lit.forEach((w, i) => w.classList.toggle('lit', still || seen > (i + .5) / lit.length)); }
};
const tick = () => { if (!queued) { queued = true; requestAnimationFrame(frame); } };
addEventListener('scroll', tick, { passive: true }); addEventListener('resize', tick); frame();
bar.addEventListener('focusin', () => bar.classList.add('back'));

// Glide scrolling for a mouse wheel or trackpad. Touch, keyboard, zoom and scrolling boxes keep their normal behaviour
if (!still && matchMedia('(hover: hover) and (pointer: fine)').matches) {
  let at = scrollY, to = at, last = 0, run = 0;
  const end = () => { cancelAnimationFrame(run); run = 0; };
  const step = t => {
    if (Math.abs(scrollY - at) > 3) return end(); // something else moved the page
    at += (to - at) * (1 - Math.exp(-Math.min(50, Math.max(8, t - last)) / 125)); last = t;
    if (Math.abs(to - at) < .5) at = to;
    scrollTo({ top: at, behavior: 'instant' });
    if (at === to) run = 0; else run = requestAnimationFrame(step);
  };
  const inner = e => { for (let n = e.target; n && n !== document.body && n.nodeType === 1; n = n.parentElement) if (n.scrollHeight > n.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(n).overflowY)) return true; };
  addEventListener('wheel', e => {
    if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY) || inner(e)) return;
    e.preventDefault();
    if (!run) { at = to = scrollY; last = performance.now(); }
    const max = document.documentElement.scrollHeight - innerHeight;
    to = Math.max(0, Math.min(max, to + e.deltaY * (e.deltaMode === 1 ? 34 : e.deltaMode === 2 ? innerHeight : 1)));
    if (!run) run = requestAnimationFrame(step);
  }, { passive: false });
  addEventListener('keydown', end); addEventListener('pointerdown', end);
}

// Reveal on scroll
const io = still ? { observe: n => n.classList.add('in') } : new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -10% 0px' });
$$('.facts li,.card,.cells li,.stage li,.shots li,.doors li,.tri li,.acc details,.rows li,.vow li,.mint').forEach(n => { n.classList.add('rise'); n.style.setProperty('--w', Math.min([...n.parentNode.children].indexOf(n) % 3, 2) * .08 + 's'); io.observe(n); });
$$('.offices .wide').forEach(n => { n.classList.add('unveil'); io.observe(n); });
$$('.head,.line,.center .tag,.slate,.ticks,dl,.say,.top-line .wrap,.mid,.txt,.band .wrap,.intro2 .l,.vow>div,.aside,.state-s .wrap,.ask .l,.form').forEach(n => io.observe(n));

// Enquiry form
const form = $('#enquiry');
if (form) {
  const out = $('.status', form), send = $('button', form);
  form.noValidate = true;
  form.addEventListener('input', e => e.target.removeAttribute('aria-invalid'));
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const bad = $$('input,textarea', form).filter(f => !f.checkValidity());
    bad.forEach(f => f.setAttribute('aria-invalid', 'true'));
    if (bad.length) { out.textContent = bad[0].validity.typeMismatch ? 'Please check your email address.' : 'Please fill in your name, email and message.'; return bad[0].focus(); }
    send.disabled = true; out.textContent = 'Sending…';
    try {
      const r = await fetch(form.action, { method: 'POST', headers: { Accept: 'application/json' }, body: new FormData(form) });
      if (!r.ok) throw 0;
      form.reset(); out.textContent = 'Thank you. Your enquiry has been sent.';
    } catch { out.textContent = 'Sorry, your enquiry could not be sent. Please try again later.'; }
    send.disabled = false;
  });
}
window.siteReady = true;
