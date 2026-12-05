/* Agnus Travels — mobile menu, quick search hand-off and the enquiry form. No backend needed. */
(function () {
  var WHATSAPP = '94775200029';
  var EMAIL = 'reservations@agnushotels.com';

  // Mobile menu
  var btn = document.querySelector('.menu');
  var nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) {
        nav.classList.remove('open');
        btn.setAttribute('aria-expanded', 'false');
        btn.focus();
      }
    });
  }

  // Year in footer
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();

  // Enquiry form
  var form = document.getElementById('enquiry');
  if (!form) return;

  // Prefill from ?interest=&arrival=&adults= (quick search and tour buttons link here)
  var params = new URLSearchParams(location.search);
  ['interest', 'arrival', 'adults'].forEach(function (k) {
    var v = params.get(k);
    var el = form.elements[k];
    if (!v || !el) return;
    if (el.tagName === 'SELECT' && !Array.prototype.some.call(el.options, function (o) { return o.value === v; })) {
      el.add(new Option(v, v));
    }
    el.value = v;
  });

  var err = document.getElementById('form-error');

  function compose() {
    var f = form.elements;
    var lines = [
      'Trip enquiry – Agnus Travels website',
      '',
      'Name: ' + f.name.value.trim(),
      'Email: ' + f.email.value.trim(),
      f.phone.value.trim() ? 'Phone / WhatsApp: ' + f.phone.value.trim() : '',
      f.country.value.trim() ? 'Country: ' + f.country.value.trim() : '',
      f.interest.value ? 'Interested in: ' + f.interest.value : '',
      f.arrival.value ? 'Arrival: ' + f.arrival.value : '',
      f.nights.value ? 'Nights: ' + f.nights.value : '',
      'Travellers: ' + (f.adults.value || 0) + ' adult(s), ' + (f.children.value || 0) + ' child(ren)',
      f.message.value.trim() ? '\n' + f.message.value.trim() : ''
    ];
    return lines.filter(function (l) { return l !== ''; }).join('\n');
  }

  function valid() {
    if (form.checkValidity()) { err.textContent = ''; return true; }
    form.reportValidity();
    err.textContent = 'Please complete the required fields marked *.';
    return false;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!valid()) return;
    var via = (e.submitter && e.submitter.value) || 'whatsapp';
    var text = compose();
    if (via === 'email') {
      var subject = 'Trip enquiry: ' + (form.elements.interest.value || 'Sri Lanka') + ' – ' + form.elements.name.value.trim();
      location.href = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(text);
    } else {
      var a = document.createElement('a');
      a.href = 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(text);
      a.target = '_blank'; a.rel = 'noopener';
      document.body.appendChild(a); a.click(); a.remove();
    }
    document.getElementById('form-done').hidden = false;
  });
})();
