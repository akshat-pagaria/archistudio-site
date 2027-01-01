/* "Will it fit?" on the scales guide: real size + sheet -> the largest common scale that fits, drawn to proportion.
   Metric scales are the ISO 5455 list; US scales are the architect's and engineer's rulers. All maths in mm. */
(function () {
  var box = document.getElementById('fit');
  if (!box) return;
  var $ = function (n) { return box.querySelector('[data-f="' + n + '"]'); };
  var SHEETS = { a0: ['A0', 841, 1189], a1: ['A1', 594, 841], a2: ['A2', 420, 594], a3: ['A3', 297, 420],
    e: ['36 × 48 in', 914.4, 1219.2], e1: ['30 × 42 in', 762, 1066.8], d: ['24 × 36 in', 609.6, 914.4], c: ['18 × 24 in', 457.2, 609.6] };
  var METRIC = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000].map(function (n) { return [n, '1:' + n]; });
  var US = [[4, '3" = 1\'-0"'], [8, '1 1/2" = 1\'-0"'], [12, '1" = 1\'-0"'], [16, '3/4" = 1\'-0"'], [24, '1/2" = 1\'-0"'], [32, '3/8" = 1\'-0"'],
    [48, '1/4" = 1\'-0"'], [64, '3/16" = 1\'-0"'], [96, '1/8" = 1\'-0"'], [128, '3/32" = 1\'-0"'], [192, '1/16" = 1\'-0"'],
    [240, '1" = 20\''], [360, '1" = 30\''], [480, '1" = 40\''], [600, '1" = 50\''], [720, '1" = 60\''], [1200, '1" = 100\''], [2400, '1" = 200\'']];
  var MARGIN = 20, GAP = 10, picked = null, counted = false;

  // The spaces a drawing may take: the sheet either way up, less the margin, whole or shared.
  function spaces(s, way, part) {
    var out = [];
    [['portrait', s[1], s[2]], ['landscape', s[2], s[1]]].forEach(function (o) {
      if (way !== 'any' && way !== o[0]) return;
      var w = o[1] - 2 * MARGIN, h = o[2] - 2 * MARGIN;
      var cuts = part === '1' ? [[1, 1]] : part === '2' ? [[1, 2], [2, 1]] : [[2, 2], [1, 4], [4, 1]];
      cuts.forEach(function (c) { out.push({ way: o[0], W: o[1], H: o[2], w: (w - GAP * (c[0] - 1)) / c[0], h: (h - GAP * (c[1] - 1)) / c[1] }); });
    });
    return out;
  }
  // Of the spaces, the one this drawing fills least awkwardly (needs the least shrinking).
  function best(list, w, h) {
    return list.reduce(function (a, b) { return Math.max(w / b.w, h / b.h) < Math.max(w / a.w, h / a.h) - 1e-9 ? b : a; });
  }
  function size(w, h, us) {
    var f = us ? function (v) { return String(Math.round(v / 25.4 * 10) / 10); } : function (v) { return String(v < 10 ? Math.round(v * 10) / 10 : Math.round(v)); };
    return f(w) + ' × ' + f(h) + (us ? ' in' : ' mm');
  }
  function draw(sp, w, h, realW, unit, fits) {
    // Show the sheet and the whole drawing; a drawing far too big runs off the picture so the sheet stays readable.
    var eW = Math.min(Math.max(sp.W, MARGIN + w), 3 * sp.W), eH = Math.min(Math.max(sp.H, MARGIN + h), 3 * sp.H), k = Math.min(420 / eW, 300 / eH);
    var W = sp.W * k, H = sp.H * k, X = (448 - eW * k) / 2, Y = (328 - eH * k) / 2, m = MARGIN * k;
    var dw = w * k, dh = h * k, x = X + m, y = Y + m;
    var step = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 5000].filter(function (s) { return Math.max(realW, realW * h / w) / s <= 12; })[0] || 10000;
    var sq = step / realW * dw, lines = '', i;
    for (i = 1; i * sq < dw - .5; i++) lines += 'M' + (x + i * sq).toFixed(1) + ' ' + y.toFixed(1) + 'v' + dh.toFixed(1);
    for (i = 1; i * sq < dh - .5; i++) lines += 'M' + x.toFixed(1) + ' ' + (y + i * sq).toFixed(1) + 'h' + dw.toFixed(1);
    var r = function (c, a, b, p, q) { return '<rect class="' + c + '" x="' + a.toFixed(1) + '" y="' + b.toFixed(1) + '" width="' + p.toFixed(1) + '" height="' + q.toFixed(1) + '"/>'; };
    $('pic').innerHTML = r('f-sheet', X, Y, W, H) + r('f-space', x, y, sp.w * k, sp.h * k) + r(fits ? 'f-draw' : 'f-draw f-no', x, y, dw, dh) + (sq > 3 ? '<path class="f-grid" d="' + lines + '"/>' : '');
    return step + ' ' + unit;
  }
  function run() {
    var us = $('unit').value === 'ft', mm = us ? 304.8 : 1000, u = us ? 'ft' : 'm';
    var rw = parseFloat($('w').value), rh = parseFloat($('h').value), s = SHEETS[$('sheet').value], part = $('part').value;
    var ok = rw > 0 && rh > 0 && rw < 1e5 && rh < 1e5;
    box.classList.toggle('f-empty', !ok);
    if (!ok) { $('say').textContent = 'Type both sizes'; $('more').textContent = 'Use the real size of the drawing, in ' + (us ? 'feet' : 'metres') + '.'; $('chips').innerHTML = ''; $('pic').innerHTML = ''; $('cap').textContent = ''; return; }
    var list = spaces(s, $('way').value, part), scales = us ? US : METRIC;
    var rows = scales.map(function (c) {
      var w = rw * mm / c[0], h = rh * mm / c[0], sp = best(list, w, h);
      return { n: c[0], t: c[1], w: w, h: h, sp: sp, fits: w <= sp.w + .01 && h <= sp.h + .01 };
    });
    var bi = rows.findIndex(function (r) { return r.fits; }), none = bi < 0;
    if (none) bi = rows.length - 1;
    var si = rows.findIndex(function (r) { return r.n === picked; });
    if (si < 0 || si < bi - 1 || si > bi + 2) { si = bi; picked = null; }
    var r = rows[si], where = { 1: '', 2: 'half of ', 4: 'a quarter of ' }[part] + s[0];
    $('say').textContent = r.fits ? r.t + ' fits' : r.t + ' is too big';
    $('more').textContent = 'On paper the drawing is ' + size(r.w, r.h, us) + '. ' + (r.fits
      ? (si === bi ? 'That is the largest common scale for ' + where + ', ' + r.sp.way + '.' : 'It leaves more room, but ' + rows[bi].t + ' also fits ' + where + '.')
      : 'The space on ' + where + ', ' + r.sp.way + ', is ' + size(r.sp.w, r.sp.h, us) + '.' + (none ? '' : ' Use ' + rows[bi].t + '.'));
    $('chips').innerHTML = rows.slice(Math.max(0, Math.min(bi - 1, rows.length - 4)), Math.max(4, bi + 3)).map(function (c) {
      return '<button type="button" data-n="' + c.n + '" aria-pressed="' + (c === r) + '"><b>' + c.t.replace(/"/g, '&quot;') + '</b><span>' + (c.fits ? 'fits' : 'too big') + '</span></button>';
    }).join('');
    var step = draw(r.sp, r.w, r.h, rw, u, r.fits);
    $('cap').textContent = s[0] + ', ' + r.sp.way + '. Each square is ' + step + '.';
  }
  function count() { if (!counted && window.fgaEvent) { counted = true; window.fgaEvent('studio/guides/fit-used', 'Studio · guides · will it fit used'); } }
  box.addEventListener('input', function (e) {
    if (e.target.dataset.f === 'unit') {   // keep the same building when the unit changes, and offer that country's sheet
      var ft = e.target.value === 'ft', k = ft ? 1 / .3048 : .3048;
      ['w', 'h'].forEach(function (n) { var v = parseFloat($(n).value); if (v > 0) $(n).value = Math.round(v * k * 10) / 10; });
      $('sheet').value = ft ? 'd' : 'a1';
    }
    picked = null; run(); count();
  });
  box.addEventListener('click', function (e) {
    var b = e.target.closest('[data-n]'); if (!b) return;
    picked = +b.dataset.n; run(); count();
    var again = box.querySelector('[data-n="' + b.dataset.n + '"]'); if (again) again.focus();
  });
  run();
})();
