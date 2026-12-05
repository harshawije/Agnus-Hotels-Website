// Agnus Unawatuna — small progressive enhancements. Everything works without this file.
{
  const BOOKING = 'https://hotels.cloudbeds.com/en/reservation/nVLZPO';

  // Mobile menu
  const nav = document.querySelector('.nav');
  const menuBtn = document.querySelector('.menu-btn');
  if (nav && menuBtn) {
    menuBtn.addEventListener('click', () => {
      const open = nav.toggleAttribute('data-open');
      menuBtn.setAttribute('aria-expanded', String(open));
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && nav.hasAttribute('data-open')) {
        nav.removeAttribute('data-open');
        menuBtn.setAttribute('aria-expanded', 'false');
        menuBtn.focus();
      }
    });
  }

  // Local date as YYYY-MM-DD (not toISOString, which is UTC)
  const iso = (d) => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');

  // Quick booking forms: open Cloudbeds with the guest's dates, in the same
  // #checkin=…&checkout=… format the official Cloudbeds widget uses.
  document.querySelectorAll('form.quickbook').forEach((form) => {
    const inEl = form.querySelector('[name=checkin]');
    const outEl = form.querySelector('[name=checkout]');
    const today = new Date();
    inEl.min = iso(today);
    inEl.addEventListener('change', () => {
      if (!inEl.value) return;
      const next = new Date(inEl.value + 'T12:00:00');
      next.setDate(next.getDate() + 1);
      outEl.min = iso(next);
      if (!outEl.value || outEl.value <= inEl.value) outEl.value = iso(next);
    });
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      let url = BOOKING;
      if (inEl.value && outEl.value && outEl.value > inEl.value) {
        url += '#checkin=' + inEl.value + '&checkout=' + outEl.value;
      }
      window.open(url, '_blank', 'noopener');
    });
  });

  // Room photo galleries: previous / next buttons and a counter
  document.querySelectorAll('[data-gallery]').forEach((g) => {
    const track = g.querySelector('.gallery-track');
    const count = g.querySelector('[data-count]');
    const slides = track.children.length;
    const index = () => Math.round(track.scrollLeft / track.clientWidth);
    const go = (d) => track.scrollTo({ left: (index() + d) * track.clientWidth, behavior: 'smooth' });
    g.querySelector('[data-prev]').addEventListener('click', () => go(-1));
    g.querySelector('[data-next]').addEventListener('click', () => go(1));
    track.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
    });
    const update = () => { if (count) count.textContent = (index() + 1) + ' / ' + slides; };
    track.addEventListener('scroll', () => requestAnimationFrame(update), { passive: true });
    update();
  });

  // Horizontal room scroller on the home page
  document.querySelectorAll('[data-scroller]').forEach((s) => {
    const track = s.querySelector('.scroller__track');
    const step = () => (track.firstElementChild ? track.firstElementChild.getBoundingClientRect().width + 20 : 400);
    s.querySelector('[data-prev]')?.addEventListener('click', () => track.scrollBy({ left: -step(), behavior: 'smooth' }));
    s.querySelector('[data-next]')?.addEventListener('click', () => track.scrollBy({ left: step(), behavior: 'smooth' }));
  });

  // Give the Cloudbeds widget button a clearer label once it has drawn
  window.addEventListener('load', () => {
    const l = document.querySelector('.book__widget .submit_link');
    if (l) l.textContent = 'Check availability';
  });
}
