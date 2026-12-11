// Agnus Unawatuna — small progressive enhancements. Everything works without this file.
{
  // Cloudbeds booking page. Keep this the same as BOOK near the top of build.py.
  // This file is hand-written: build.py does not create it. After changing it, run
  // `python3 build.py` so the pages load the new version (the ?v= number changes).
  const BOOKING = 'https://hotels.cloudbeds.com/en/reservation/nVLZPO';

  // Mobile menu: the "Menu" button opens and closes the links; Esc closes them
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
      let url = form.action || BOOKING; // the form's own booking page, in the page's language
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
    if (l) l.textContent = l.closest('.book__widget').dataset.label || 'Check availability';
  });

  // Ride-app cards (guest Wi-Fi page): put the store for this phone first, and dim the other one
  {
    const ua = navigator.userAgent;
    const os = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ? 'ios' : /Android/.test(ua) ? 'android' : '';
    if (os) document.querySelectorAll('.store-btns').forEach((g) => {
      g.querySelectorAll('.store-btn').forEach((b) => {
        if (b.dataset.store === os) g.prepend(b); else b.classList.add('is-other');
      });
    });
  }

  // Live Unawatuna weather (guest Wi-Fi page), from Open-Meteo: free, no key needed
  {
    const box = document.querySelector('[data-weather]');
    if (box) {
      const $ = (k) => box.querySelector('[data-wx-' + k + ']');
      // Translated words on the /fr/, /de/, /ru/ and /zh/ Wi-Fi pages (added by build.py); English otherwise
      const T = JSON.parse(box.dataset.wxWords || '{}');
      const say = (s) => T[s] || s;
      const locale = document.documentElement.lang || 'en-GB';
      // Weather codes from Open-Meteo -> words and an emoji
      const WX = {0: ['Clear sky', '☀️'], 1: ['Mainly clear', '🌤️'], 2: ['Partly cloudy', '⛅'], 3: ['Overcast', '☁️'],
        45: ['Fog', '🌫️'], 48: ['Fog', '🌫️'], 51: ['Light drizzle', '🌦️'], 53: ['Drizzle', '🌦️'], 55: ['Heavy drizzle', '🌧️'],
        61: ['Light rain', '🌦️'], 63: ['Rain', '🌧️'], 65: ['Heavy rain', '🌧️'], 80: ['Light showers', '🌦️'], 81: ['Showers', '🌧️'],
        82: ['Heavy showers', '⛈️'], 95: ['Thunderstorms', '⛈️'], 96: ['Thunderstorms', '⛈️'], 99: ['Thunderstorms', '⛈️']};
      const wx = (c) => { const w = WX[c] || ['Mixed weather', '🌥️']; return [say(w[0]), w[1]]; };
      const hm = (t) => t ? t.slice(11, 16) : '–';
      const day = (d) => new Date(d + 'T12:00:00').toLocaleDateString(locale, { weekday: 'short' });
      const LAT = 6.0096, LON = 80.2497; // the hotel's position on Rumassala
      const get = (url) => {
        const c = new AbortController(); const t = setTimeout(() => c.abort(), 10000);
        return fetch(url, { signal: c.signal }).then((r) => { clearTimeout(t); if (!r.ok) throw new Error(r.status); return r.json(); });
      };
      // Today's weather and the next three days
      get('https://api.open-meteo.com/v1/forecast?latitude=' + LAT + '&longitude=' + LON +
        '&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m' +
        '&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,uv_index_max,sunset' +
        '&timezone=Asia%2FColombo&forecast_days=4')
        .then((d) => {
          const c = d.current, w = wx(c.weather_code), dy = d.daily;
          $('icon').textContent = w[1];
          $('temp').textContent = Math.round(c.temperature_2m);
          $('desc').textContent = w[0] + ' · ' + say('today') + ' ' + Math.round(dy.temperature_2m_max[0]) + '° / ' + Math.round(dy.temperature_2m_min[0]) + '°';
          $('feels').textContent = Math.round(c.apparent_temperature) + '°C';
          $('hum').textContent = c.relative_humidity_2m + '%';
          $('wind').textContent = Math.round(c.wind_speed_10m) + ' km/h';
          $('rain').textContent = (dy.precipitation_probability_max[0] ?? '–') + '%';
          $('uv').textContent = Math.round(dy.uv_index_max[0]);
          $('sunset').textContent = hm(dy.sunset[0]);
          $('days').innerHTML = dy.time.slice(1).map((t, i) => {
            const x = wx(dy.weather_code[i + 1]);
            return '<li><span>' + day(t) + '</span><span aria-hidden="true">' + x[1] + '</span><span>' +
              Math.round(dy.temperature_2m_max[i + 1]) + '° / ' + Math.round(dy.temperature_2m_min[i + 1]) + '°</span>' +
              '<span class="muted">' + (dy.precipitation_probability_max[i + 1] ?? '–') + '% ' + say('rain') + '</span></li>';
          }).join('');
        })
        .catch(() => { $('desc').textContent = say('The forecast isn’t available right now. Please ask reception.'); });
      // Sea temperature and wave height; those two rows stay hidden if the sea forecast is unavailable
      get('https://marine-api.open-meteo.com/v1/marine?latitude=' + LAT + '&longitude=' + LON +
        '&current=wave_height,sea_surface_temperature&timezone=Asia%2FColombo')
        .then((d) => {
          const c = d.current;
          if (c.sea_surface_temperature == null && c.wave_height == null) return;
          $('sea').textContent = c.sea_surface_temperature != null ? Math.round(c.sea_surface_temperature) + '°C' : '–';
          $('waves').textContent = c.wave_height != null ? c.wave_height.toFixed(1) + ' m' : '–';
          box.querySelectorAll('[data-sea]').forEach((el) => { el.hidden = false; });
        })
        .catch(() => {});
    }
  }

  // Latest Instagram posts (Gallery page), from the hotel's Behold.so feed. The section stays hidden if it fails.
  {
    const box = document.querySelector('[data-insta]');
    if (box) {
      fetch(box.dataset.insta).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((d) => {
        const grid = box.querySelector('.insta');
        (d.posts || []).slice(0, 6).forEach((p) => {
          const src = p.sizes && p.sizes.medium && p.sizes.medium.mediaUrl;
          if (!src || !/^https:\/\/www\.instagram\.com\//.test(p.permalink || '')) return;
          const a = document.createElement('a');
          a.href = p.permalink; a.target = '_blank'; a.rel = 'noopener';
          if (p.mediaType === 'VIDEO') a.className = 'is-video';
          const img = document.createElement('img');
          img.src = src; img.loading = 'lazy'; img.width = 700; img.height = 700;
          img.alt = (p.prunedCaption || 'Instagram post').split('\n')[0].slice(0, 140);
          a.append(img); grid.append(a);
        });
        if (grid.children.length) box.hidden = false;
      }).catch(() => {});
    }
  }

  // YouTube videos: swap the poster for the player only when the visitor presses play (nothing loads from YouTube before that).
  document.querySelectorAll('[data-yt]').forEach((a) => {
    a.addEventListener('click', (ev) => {
      if (!/^[\w-]{11}$/.test(a.dataset.yt)) return;
      ev.preventDefault();
      const f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + a.dataset.yt + '?autoplay=1&rel=0';
      f.title = a.getAttribute('aria-label') || 'YouTube video';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.allowFullscreen = true;
      a.replaceWith(f);
      f.focus();
    });
  });
}
