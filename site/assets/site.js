const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = matchMedia('(max-width: 860px)');
const el = (tag, cls, html = '') => { const n = document.createElement(tag); n.className = cls; n.innerHTML = html; if (tag === 'button') n.type = 'button'; return n; };

// Navigation
const top_ = $('.top'), nav = $('#nav'), burger = $('.burger'), drop = $('.drop'), more = $('.more');
const toggle = (box, btn, on) => { box.classList.toggle('open', on); btn.setAttribute('aria-expanded', on); };
burger.addEventListener('click', () => { const on = !nav.classList.contains('open'); toggle(nav, burger, on); document.body.style.overflow = on ? 'hidden' : ''; });
more.addEventListener('click', () => toggle(drop, more, small.matches || !drop.matches(':hover') ? !drop.classList.contains('open') : true));
let leave;
drop.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse' && !small.matches) { clearTimeout(leave); toggle(drop, more, true); } });
drop.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse' && !small.matches) leave = setTimeout(() => toggle(drop, more, false), 180); });
drop.addEventListener('focusout', e => { if (!drop.contains(e.relatedTarget) && !small.matches) toggle(drop, more, false); });
document.addEventListener('pointerdown', e => { if (!small.matches && !drop.contains(e.target)) toggle(drop, more, false); });
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  if (drop.classList.contains('open')) { toggle(drop, more, false); more.focus(); }
  else if (nav.classList.contains('open')) { burger.click(); burger.focus(); }
});

// Closing headline lights up word by word
const last = $('.cta h2');
last.innerHTML = last.textContent.split(' ').map(w => `<span>${w}</span>`).join(' ');
const words = $$('span', last);

// Header hides going down, returns going up, and matches the section beneath it
const dark = $$('[data-dark]'), up = $('.up');
let y0 = scrollY;
const onScroll = () => {
  const y = scrollY;
  if (Math.abs(y - y0) > 6) { top_.classList.toggle('gone', y > y0 && y > 300 && !nav.classList.contains('open') && !top_.contains(document.activeElement)); y0 = y; }
  top_.classList.toggle('on-dark', dark.some(d => { const r = d.getBoundingClientRect(); return r.top <= 40 && r.bottom > 40; }));
  up.classList.toggle('show', y > innerHeight);
  const seen = (innerHeight * .95 - last.getBoundingClientRect().top) / (innerHeight * .4);
  words.forEach((w, i) => w.classList.toggle('lit', still || seen > i / words.length));
};
addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', onScroll); onScroll();
top_.addEventListener('focusin', () => top_.classList.remove('gone'));

// Dot-matrix section numbers (decorative)
const glyph = { 0: '01110100011000110001100011000101110', 1: '00100011000010000100001000010001110', 2: '01110100010000100110010001000011111', 3: '01110100010000100110000011000101110', 4: '00010001100101010010111110001000010', 5: '11111100001111000001000011000101110' };
$$('section[data-n]').forEach(s => {
  let r = ''; [...s.dataset.n].forEach((d, k) => [...glyph[d]].forEach((b, i) => { if (b === '1') r += `<rect x="${(i % 5 + k * 7) * 8}" y="${(i / 5 | 0) * 8}" width="5.4" height="5.4" rx="1"/>`; }));
  const box = $('.tag', s), t = document.createElement('template');
  t.innerHTML = `<svg class="dots" viewBox="0 0 94 54" aria-hidden="true">${r}</svg>`; box.before(t.content);
});

// Autoplay that stops for hover, focus, off-screen, or the pause button
const autoplay = (box, btn, ms, next, label) => {
  let user = still, hover = false, focus = false, seen = false, t;
  const sync = () => {
    clearTimeout(t); const on = !user && !hover && !focus && seen && !document.hidden;
    box.classList.toggle('run', on); if (on) t = setTimeout(() => { next(); sync(); }, ms);
    btn.classList.toggle('paused', user); btn.setAttribute('aria-label', (user ? 'Play ' : 'Pause ') + label);
  };
  box.style.setProperty('--t', ms + 'ms');
  btn.addEventListener('click', () => { user = !user; hover = focus = false; sync(); });
  box.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { hover = true; sync(); } });
  box.addEventListener('pointerleave', () => { hover = false; sync(); });
  box.addEventListener('focusin', e => { focus = e.target !== btn && e.target.matches(':focus-visible'); sync(); });
  box.addEventListener('focusout', () => { focus = false; sync(); });
  document.addEventListener('visibilitychange', sync);
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; sync(); }, { threshold: .3 }).observe(box);
  sync(); return sync;
};
const mark = (list, i) => list.forEach((b, k) => k === i ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'));

// Hero deck
const slides = $$('.slide'); let s = 0;
const deal = i => { const was = s; s = i % slides.length; slides.forEach((c, k) => { c.className = 'slide' + (k === s ? ' on' : k === (s + 1) % slides.length ? ' next' : k === was && was !== s ? ' off' : ''); c.tabIndex = k === s ? 0 : -1; }); };
deal(0); autoplay($('.deck'), $('.hold'), 4200, () => deal(s + 1), 'slides');

// Services carousel: rail, segments, arrows, drag and native scroll share one index
const cards = $('.cards'), items = $$('.card', cards), N = items.length;
const names = items.map(c => $('h3', c).innerHTML);
const rail = el('div', 'rail'), lens = el('span', 'lens'); rail.append(lens);
const tabs = names.map((n, i) => { const b = el('button', '', n); b.onclick = () => go(i); rail.append(b); return b; });
$('.services .head').after(rail);
const seg = (n, i, fn) => { const b = el('button', 'seg', '<i></i>'); b.setAttribute('aria-label', n.replace('&amp;', '&')); b.onclick = () => fn(i); return b; };
const chev = d => `<svg viewBox="0 0 16 16" aria-hidden="true"><path d="${d}"/></svg>`;
const ctl = el('div', 'wrap ctl'), track = el('div', 'track'), play = el('button', 'play'), segs = names.map((n, i) => seg(n, i, i => go(i)));
const prev = el('button', 'step', chev('M10 3L5 8l5 5')), next = el('button', 'step', chev('M6 3l5 5-5 5'));
prev.setAttribute('aria-label', 'Previous service'); next.setAttribute('aria-label', 'Next service');
track.append(play, ...segs); ctl.append(track, prev, next); cards.after(ctl);
let c = 0, lock = 0;
const paint = i => { c = i; mark(tabs, i); mark(segs, i); items.forEach((n, k) => n.classList.toggle('on', k === i)); prev.disabled = !i; next.disabled = i === N - 1; const b = tabs[i]; lens.style.width = b.offsetWidth + 'px'; lens.style.transform = `translateX(${b.offsetLeft}px)`; };
const span = () => cards.scrollWidth - cards.clientWidth;
const go = i => { lock = Date.now() + 900; paint(i); cards.scrollTo({ left: span() * i / (N - 1), behavior: still ? 'auto' : 'smooth' }); again(); };
prev.onclick = () => go(Math.max(0, c - 1)); next.onclick = () => go(Math.min(N - 1, c + 1));
cards.addEventListener('scroll', () => { if (Date.now() > lock) { const i = Math.round(cards.scrollLeft / span() * (N - 1)); if (i !== c) paint(i); } }, { passive: true });
let down = null, moved = 0;
cards.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && e.button === 0) { down = [e.clientX, cards.scrollLeft]; moved = 0; lock = 0; } });
addEventListener('pointermove', e => { if (!down) return; moved = Math.max(moved, Math.abs(e.clientX - down[0])); if (moved > 5) { cards.classList.add('drag'); cards.scrollLeft = down[1] - (e.clientX - down[0]); } });
addEventListener('pointerup', () => { if (down) { down = null; cards.classList.remove('drag'); if (moved > 5) go(c); } });
cards.addEventListener('click', e => { if (moved > 5) { e.preventDefault(); moved = 0; } }, true);
cards.addEventListener('dragstart', e => e.preventDefault());
let again = () => {}; again = autoplay($('.services'), play, 5000, () => { lock = Date.now() + 900; const i = (c + 1) % N; paint(i); cards.scrollTo({ left: span() * i / (N - 1), behavior: 'smooth' }); }, 'services');
paint(0); addEventListener('resize', () => paint(c)); document.fonts.ready.then(() => paint(c));

// Dark showcase
const who = $('.who'), panels = $$('.panel', who), strip = el('div', 'names'), wplay = el('button', 'play'); let w = 0;
const backs = panels.map(p => { const b = el('span', 'back'); b.style.backgroundImage = `url(${$('img', p).getAttribute('src')})`; who.prepend(b); return b; });
const labels = panels.map((p, i) => { const b = seg('', i, i => { show(i); wsync(); }); b.removeAttribute('aria-label'); b.prepend(document.createRange().createContextualFragment($('h3', p).innerHTML)); return b; });
strip.append(wplay, ...labels); $('.panels').after(strip);
const show = i => { w = i; panels.forEach((p, k) => p.classList.toggle('on', k === i)); backs.forEach((b, k) => b.classList.toggle('on', k === i)); mark(labels, i); };
let wsync = () => {}; show(0); wsync = autoplay(who, wplay, 6000, () => show((w + 1) % panels.length), 'panels');

// Pointer effects: glass case, image tilt, cursor ring
if (matchMedia('(hover: hover) and (pointer: fine)').matches && !still) {
  const box = $('.case'); let from = null, ry = -9;
  const turn = v => { ry = Math.max(-26, Math.min(26, v)); box.style.setProperty('--ry', ry + 'deg'); };
  box.addEventListener('pointerdown', e => { from = [e.clientX, ry]; box.classList.add('drag'); });
  addEventListener('pointermove', e => { if (from) turn(from[1] + (e.clientX - from[0]) / 16); });
  addEventListener('pointerup', () => { from = null; box.classList.remove('drag'); });
  const vis = $('.vis');
  vis.addEventListener('pointermove', e => { const r = vis.getBoundingClientRect(); $('img', vis).style.transform = `rotateY(${((e.clientX - r.left) / r.width - .5) * 7}deg) rotateX(${(.5 - (e.clientY - r.top) / r.height) * 5}deg)`; });
  vis.addEventListener('pointerleave', () => $('img', vis).style.transform = '');
  const ring = el('span', 'ring'); document.body.append(ring); let x = 0, y = 0, X = 0, Y = 0, live = false;
  const follow = () => { x += (X - x) * .2; y += (Y - y) * .2; ring.style.transform = `translate(${x}px,${y}px)`; live = Math.abs(X - x) + Math.abs(Y - y) > .3; if (live) requestAnimationFrame(follow); };
  addEventListener('pointermove', e => { X = e.clientX; Y = e.clientY; ring.classList.add('show'); ring.classList.toggle('over', !!e.target.closest?.('a,button,summary,.case,.cards')); if (!live) { live = true; follow(); } }, { passive: true });
  document.documentElement.addEventListener('mouseleave', () => ring.classList.remove('show'));
}

// Reveal on scroll
const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
$$('.say,.deck,.head,.rail,.panels,.why .split>div,.ticks,.pillars,.case,.stick,.acc,.cta p,.cta .btn').forEach(n => { n.classList.add('rise'); io.observe(n); });
