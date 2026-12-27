// Navigation
const nav = document.getElementById('nav');
const burger = document.querySelector('.burger');
const drop = document.querySelector('.drop');
const more = document.querySelector('.more');
const toggle = (el, btn, on) => { el.classList.toggle('open', on); btn.setAttribute('aria-expanded', on); };
burger.addEventListener('click', () => toggle(nav, burger, !nav.classList.contains('open')));
more.addEventListener('click', () => toggle(drop, more, !drop.classList.contains('open')));
drop.addEventListener('focusout', e => { if (!drop.contains(e.relatedTarget)) toggle(drop, more, false); });
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  if (drop.classList.contains('open')) { toggle(drop, more, false); more.focus(); }
  else if (nav.classList.contains('open')) { toggle(nav, burger, false); burger.focus(); }
});

// Hero sphere: a slowly turning field of dots over the CSS-shaded ball
const canvas = document.querySelector('.sphere canvas');
if (canvas) {
  const ctx = canvas.getContext('2d');
  const N = 1100, golden = Math.PI * (3 - Math.sqrt(5));
  const pts = Array.from({ length: N }, (_, i) => {
    const y = 1 - 2 * (i + .5) / N;
    return [Math.sqrt(1 - y * y), y, i * golden];
  });
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let size = 0, visible = true, raf = 0;
  const draw = t => {
    const R = size / 2, spin = t / 26000;
    ctx.clearRect(0, 0, size, size);
    ctx.fillStyle = '#fff';
    for (const [r, y, a] of pts) {
      const z = r * Math.cos(a + spin);
      if (z < .04) continue;
      const x = r * Math.sin(a + spin);
      // dots brighten to the right, staying faint behind the service names
      ctx.globalAlpha = (.08 + .5 * Math.max(0, .3 + .7 * x)) * Math.min(1, z * 2);
      ctx.beginPath();
      ctx.arc(R + x * R, R + y * R, size * .0022 * (.5 + z), 0, 7);
      ctx.fill();
    }
  };
  const loop = t => { draw(t); raf = visible && !still ? requestAnimationFrame(loop) : 0; };
  new ResizeObserver(() => {
    size = canvas.width = canvas.height = Math.round(canvas.clientWidth * Math.min(devicePixelRatio, 2));
    draw(performance.now());
  }).observe(canvas);
  new IntersectionObserver(([e]) => {
    visible = e.isIntersecting;
    if (visible && !raf && !still) raf = requestAnimationFrame(loop);
  }).observe(canvas);
}
