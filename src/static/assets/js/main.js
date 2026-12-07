(function () {
  // Mobile nav
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // Reveal on scroll
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -60px 0px' });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  // Before / after slider
  document.querySelectorAll('.ba').forEach(function (ba) {
    var range = ba.querySelector('input[type=range]');
    if (!range) return;
    var set = function () { ba.style.setProperty('--pos', range.value + '%'); };
    range.addEventListener('input', set);
    set();
  });

  // Sod cost calculator
  var calc = document.getElementById('sod-calc');
  if (calc) {
    var rates = {
      'st-augustine': [1.40, 2.20],
      'bermuda': [1.10, 1.80],
      'zoysia': [1.70, 2.70],
      'buffalo': [1.60, 2.50]
    };
    var prep = { none: 0, light: 0.35, full: 0.90 };
    var fmt = function (n) { return '$' + (Math.round(n / 10) * 10).toLocaleString('en-US'); };
    var run = function () {
      var sqft = parseFloat(calc.sqft.value) || 0;
      var r = rates[calc.grass.value];
      var p = prep[calc.prep.value];
      var out = document.getElementById('calc-out');
      if (sqft < 100) { out.innerHTML = '<b>Enter your lawn size</b><small>Tip: length × width of each area, in feet. Most Austin front yards are 1,500–3,000 sq ft.</small>'; return; }
      var lo = sqft * (r[0] + p), hi = sqft * (r[1] + p);
      var pallets = Math.ceil(sqft * 1.05 / 450);
      out.innerHTML = '<b>' + fmt(lo) + ' – ' + fmt(hi) + '</b>' +
        '<small>Estimated installed cost for ' + sqft.toLocaleString('en-US') + ' sq ft (about ' + pallets + ' pallet' + (pallets > 1 ? 's' : '') + '). ' +
        'This is a ballpark range, not a quote. Access, slope, removal of old turf, and delivery distance all affect price.</small>';
    };
    calc.addEventListener('input', run);
    calc.addEventListener('submit', function (e) { e.preventDefault(); run(); });
    run();
  }

  // Form status message after submit (contact.php redirects back with ?sent=1 or ?error=...)
  var status = document.getElementById('form-status');
  if (status) {
    var q = new URLSearchParams(location.search);
    if (q.get('sent') === '1') {
      status.className = 'alert alert-ok';
      status.textContent = 'Thanks! Your request was sent. We\'ll get back to you within one business day.';
      status.hidden = false;
    } else if (q.get('error')) {
      status.className = 'alert alert-err';
      status.textContent = q.get('error') === 'fields'
        ? 'Please fill in your name, phone or email, and a short message.'
        : 'Sorry, something went wrong sending your request. Please call us instead.';
      status.hidden = false;
    }
  }
})();
