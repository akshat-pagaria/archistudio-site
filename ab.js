// A/B tests, and how long people stay (owner, 26 Dec 2026: "some sort of mechanism of A/B testing ... constantly keep
// iterating the website as you learn more from the user data ... improve for trust, improve for the time spent on the
// website, improve for the joy, improve for practical things").
//
// How a test works here, in plain words:
//   - One change at a time, written in TESTS below with a start and an end date. Version A is the page as it is; B is the change.
//   - Which version a visit sees depends only on the clock: the day is cut into hours, and in every pair of hours one hour
//     shows A and the other shows B (which one comes first is shuffled per pair). So A and B get the same share of
//     mornings, nights and weekdays. Nothing is stored on the visitor's device: no cookie, no local storage, no ID.
//   - The version is set on <html> as a class (ab-<test>-A or ab-<test>-B) before the page paints, so nothing flickers.
//     CSS or a script reads that class to show the change.
//   - What visitors then do is counted as GoatCounter events, the same cookieless numbers the site already uses:
//       ab/<test>/<A|B>/seen       saw the page
//       ab/<test>/<A|B>/start      began (files chosen on the board page, or step 2 reached in a form tool)
//       ab/<test>/<A|B>/checkout   pressed Pay
//       ab/<test>/<A|B>/paid       paid
//       ab/<test>/<A|B>/stay30     kept the page in view for 30 seconds
//       ab/<test>/<A|B>/read50     scrolled half-way down
//     Numbers only. Never a file name, an answer, an e-mail or anything a visitor typed.
//   - tools/ab_report.py reads those numbers and says, in plain words, whether B is better, worse or not yet known.
//   - To look at a version yourself: add ?ab=<test>:B to the address (these looks are not counted).
//
// With or without a test running, every page also counts two things, so "time spent" can be followed over the months:
//   site/stay/<page>/<30s|2m>   kept the page in view that long        site/read/<page>/50   scrolled half-way down
//
// Loaded in <head> right after analytics.js (which defines fgaEvent). tools/site_nav.py writes the line into every page.
(function () {
  // id: short name, also the class on <html>. page: where it runs (board, portfolio, tools, pricing, guides).
  // start / end: UTC dates, first and last day counted. Outside those days everyone sees A and nothing is counted.
  var TESTS = [
    // Test 1. Board page, first screen. A: price, time and what you get on a ruled line under the upload box.
    // B: no line; the price sits in the small text inside the upload box, as it did before 26 Dec 2026.
    // Twelve weeks: the whole site had about 15 page visits a day in late Dec 2026, and the rule needs 300 visitors per version.
    { id: 'hero-facts', page: 'board', start: '2027-01-02', end: '2027-03-27' }
  ];

  var doc = document, root = doc.documentElement, q = location.search;
  var seg = location.pathname.replace(/^\/+|\/+$/g, '').replace(/\/index\.html$/, '').split('/');
  var page = !seg[0] || seg[0] === 'index.html' ? 'board' : seg[0] === 'portfolio-builder' ? 'portfolio' : /^[a-z0-9-]{1,24}$/.test(seg[0]) ? seg[0] : 'other';
  var quiet = /[?&](demo|view|embed)\b/.test(q) || navigator.webdriver;   // the demo, the owner's view and robots are not visitors

  function hash(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function byClock(id, ms) { var h = Math.floor(ms / 36e5); return (h % 2) === (hash(id + ':' + Math.floor(h / 2)) & 1) ? 'A' : 'B'; }
  function day(s) { return Date.parse(s + 'T00:00:00Z'); }

  var now = Date.now(), forced = {}, live = [];
  (/[?&]ab=([^&#]+)/.exec(q) || ['', ''])[1].split(',').forEach(function (p) { var m = /^([a-z0-9-]+):([AB])$/.exec(decodeURIComponent(p)); if (m) forced[m[1]] = m[2]; });
  var AB = window.AB = { page: page, tests: {} };
  TESTS.forEach(function (t) {
    if (t.page !== page) return;
    var running = now >= day(t.start) && now < day(t.end) + 864e5;
    var v = forced[t.id] || (running ? byClock(t.id, now) : 'A');
    AB.tests[t.id] = v;
    root.classList.add('ab-' + t.id + '-' + v);
    if (running && !forced[t.id] && !quiet) live.push('ab/' + t.id + '/' + v + '/');
  });
  AB.is = function (id, v) { return AB.tests[id] === v; };
  if (quiet || !window.fgaEvent) return;

  var send = window.fgaEvent, sent = {};
  function once(path, title) { if (sent[path]) return; sent[path] = 1; send(path, title); }
  function goal(name) { live.forEach(function (p) { once(p + name, 'Test · ' + p.slice(3) + name); }); }
  goal('seen');

  // The tools already say what happens (track.js, app.js); listen to the same words instead of counting twice.
  window.fgaEvent = function (path, title) {
    send(path, title);
    if (!live.length || typeof path !== 'string') return;
    if (path === 'studio/screen/upload' || path === 'studio/files/home') goal('start');
    else if (path === 'studio/checkout') goal('checkout');
    else if (path.indexOf('studio/paid/') === 0) goal('paid');
  };
  // A form tool (the portfolio page) says which step it is on: 2 = files, 3 = pay; "done" = paid and made.
  window.addEventListener('studio:step', function (e) { var n = +e.detail; if (n >= 2) goal('start'); if (n >= 3) goal('checkout'); });
  window.addEventListener('studio:done', function () { goal('paid'); });

  // Time in view and reading depth, for every page.
  var secs = 0, tick = setInterval(function () {
    if (doc.visibilityState !== 'visible') return;
    secs++;
    if (secs === 30) { once('site/stay/' + page + '/30s', 'Stayed 30 s · ' + page); goal('stay30'); }
    if (secs === 120) { once('site/stay/' + page + '/2m', 'Stayed 2 min · ' + page); clearInterval(tick); }
  }, 1000);
  addEventListener('scroll', function () {
    var h = root.scrollHeight - innerHeight;
    if (h > 200 && scrollY / h >= 0.5) { once('site/read/' + page + '/50', 'Read half · ' + page); goal('read50'); }
  }, { passive: true });
})();
