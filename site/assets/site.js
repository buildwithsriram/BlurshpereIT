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
