// Site Analysis page: address -> plot -> questions -> review and pay -> progress and download.
// Talks to the Site Analysis API (meta sitepack-api; empty = this address). Answers stay in localStorage until paid.
{
  const API = (document.querySelector('meta[name="sitepack-api"]').content || '').replace(/\/$/, '');
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const KEY = 'sitepack-draft-v1';
  const draft = Object.assign({ q: '', place: '', lat: null, lon: null, corners: [], use: '', title: '', email: '' },
    JSON.parse(localStorage.getItem(KEY) || '{}'));
  const save = () => localStorage.setItem(KEY, JSON.stringify(draft));
  let cfg = { price_usd: '7.99', payments: 'off', uses: [] };

  // Real headlines and design moves from the two sample packs (written by Claude from the measurements).
  // Each finding is quoted from the sample packs. "Design move" lines are the sheet's own "what it means for the
  // design" text; "On the sheet" lines describe what the sheet shows.
  const SAMPLES = [
    ['london-opportunities', 'Opportunities and constraints', 'South Bank, London',
      'A flat, open 0.37 ha brownfield plot 39 m from the National Theatre, with 24 bus stops and 5 metro stations within a 10-minute walk.',
      'On the sheet', 'Ten numbered moves pinned to the plot, each explained in a line: the theatre frontage, the shaded south-west end, the loud Cornwall Road edge.'],
    ['london-culture', 'Landmarks and social life', 'South Bank, London',
      'National Theatre is 40 m away. A busy cultural quarter, full of places to eat and meet.',
      'On the sheet', 'Within five minutes\u2019 walk: 11 landmarks, 33 places to eat, 21 cafés, pubs and bars, and 12 named open spaces, all on the map.'],
    ['london-shadows', 'Shadow studies', 'South Bank, London',
      'On the winter day 93–100% of the plot is in building shade at 9, 12 and 15h; in summer 1–10% (trees not counted).',
      'Design move', 'Plan ground-level outdoor space for spring to autumn use. Put outdoor space for winter use high up, on roofs or upper terraces.'],
    ['london-walking', 'Walking catchment', 'South Bank, London',
      'Pedshed ratio is 0.47, but water covers about 28% of the area; on land alone the ratio is about 0.65.',
      'Design move', 'The local street network walks well. Keep the plot open to walking routes towards Waterloo and the water to the north.'],
    ['marken-culture', 'Landmarks and social life', 'Marken, Netherlands',
      'Klompenmakerij Marken is 50 m away. A quiet setting, with few places to eat or meet close by.',
      'On the sheet', 'Ten landmarks numbered by distance, from the clog workshop 50 m away to the sports park, and every mapped place to eat in the village.'],
    ['marken-climate', 'Climate and wind', 'Marken, Netherlands',
      'Cool climate: Schiphol records (28 km away) show wind mostly from SSW, strongest from SW, and an August mean daily maximum of 22.9 C.',
      'Design move', 'Place low buildings along the south-west and south-east edges to shelter the courts while they still get sun; check the wind on site.'],
    ['london-swot', 'SWOT and design principles', 'South Bank, London',
      'Strengths, weaknesses, opportunities and threats, each citing the measurement behind it.',
      'On the sheet', 'Five design principles and a site-visit checklist sit beside the four boxes.'],
  ];
  const caps = Object.fromEntries(SAMPLES.map(([f, t, w]) => [f, t + ' · ' + w]));
  function pickSheet(i) {
    const [f, t, where, find, mlab, move] = SAMPLES[i];
    $('rail').querySelectorAll('button').forEach((b, k) => b.setAttribute('aria-selected', String(k === i)));
    $('big-img').src = `samples/${f}.webp`; $('big-img').alt = `Sample sheet: ${t}, ${where}`;
    $('big').dataset.open = f;
    $('big-k').textContent = `${t} · ${where}`;
    $('big-find').textContent = find;
    $('big-move').textContent = move;
    $('big-mlab').textContent = mlab;
  }
  $('rail').innerHTML = SAMPLES.map(([f, t, where], i) =>
    `<button type="button" role="tab" aria-selected="false" data-sheet="${i}" data-act="sheet"><b>${esc(t)}</b><small>${esc(where)}</small></button>`).join('');
  $('rail').querySelectorAll('[data-sheet]').forEach((b) => b.addEventListener('click', () => pickSheet(+b.dataset.sheet)));
  pickSheet(0);
  SAMPLES.forEach(([f]) => { const im = new Image(); im.src = `samples/${f}.webp`; });   // the rail switches without a wait
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-open]');
    if (!b || !b.dataset.open) return;
    const f = b.dataset.open;
    $('zoom-img').src = `samples/${f}.webp`;
    $('zoom-img').alt = 'Sample sheet: ' + (caps[f] || '');
    $('zoom-cap').textContent = caps[f] || 'Sample sheet';
    $('zoom').showModal();
  });
  $('zoom').addEventListener('click', (e) => { if (e.target === $('zoom')) $('zoom').close(); });

  // ---------- steps
  const STEPS = ['Address', 'Plot', 'Questions', 'Review and pay', 'Your pack'];
  const SCREENS = ['', 'site-address', 'site-plot', 'site-q', 'site-pay', 'site-making'];
  let step = 1;
  function show(n, scroll) {
    step = n;
    document.querySelectorAll('.sa-step').forEach((el) => { el.hidden = +el.dataset.step !== n; });
    $('steps').innerHTML = STEPS.map((s, i) => `<span class="${i + 1 < n ? 'done' : i + 1 === n ? 'now' : ''}">${i + 1} · ${s}</span>`).join('');
    document.body.dataset.screen = SCREENS[n];
    if (n === 2) initMap();
    if (n === 4) fillSummary();
    if (scroll) $('make').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  document.querySelectorAll('[data-back]').forEach((b) => b.addEventListener('click', () => show(+b.dataset.back)));
  const setPrice = () => document.querySelectorAll('[data-price]').forEach((el) => { el.textContent = cfg.price_usd; });

  // ---------- 1: address (suggestions from Photon as you type; Nominatim on a Find press, never per keystroke)
  $('q').value = draft.q;
  async function geocode(text) {
    const url = 'https://nominatim.openstreetmap.org/search?format=jsonv2&limit=5&addressdetails=0&q=' + encodeURIComponent(text);
    const r = await fetch(url, { headers: { 'Accept-Language': 'en' } });
    if (!r.ok) throw new Error('search');
    return r.json();
  }
  function coordsFrom(t) {
    const ok = (a, b) => Math.abs(a) <= 90 && Math.abs(b) <= 180 ? [a, b] : null;
    let m = t.match(/!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)/) || t.match(/@(-?\d+\.\d+),(-?\d+\.\d+)/)
      || t.match(/[?&](?:q|ll|query|center)=(-?\d+\.\d+)(?:,|%2C)\s*(-?\d+\.\d+)/i)
      || t.match(/^\s*(-?\d{1,2}\.\d{3,})\s*,\s*(-?\d{1,3}\.\d{3,})\s*$/);
    return m ? ok(+m[1], +m[2]) : null;
  }
  async function find() {
    const text = $('q').value.trim();
    $('e-address').textContent = '';
    if (text.length < 3) { $('e-address').textContent = 'Type an address or a place name.'; return; }
    // A pasted map link or "lat, lon" goes straight to the map. Short share links (maps.app.goo.gl) can't be
    // opened from the browser, so those get a plain hint.
    const ll = coordsFrom(text);
    if (ll) { const d = 0.002; pickPlace({ label: ll[0].toFixed(5) + ', ' + ll[1].toFixed(5), lat: ll[0], lon: ll[1], bbox: [ll[0] - d, ll[0] + d, ll[1] - d, ll[1] + d] }); return; }
    if (/goo\.gl\/|maps\.app\./i.test(text)) { $('e-address').textContent = 'Short map links can\u2019t be opened here. Open the link, copy the full address from the browser bar, or type the address.'; return; }
    $('find').disabled = true; $('find').textContent = 'Finding…';
    try {
      let res = await geocode(text);
      if (!res.length && text.includes(',')) res = await geocode(text.split(',').slice(0, -1).join(','));
      if (!res.length) { $('results').innerHTML = ''; $('e-address').textContent = 'Nothing found. Try a street and a town, or a nearby landmark.'; return; }
      draft.q = text; save();
      $('results').innerHTML = res.map((p, i) => {
        const parts = p.display_name.split(', ');
        return `<li><button type="button" data-pick="${i}" data-act="pick"><b>${esc(parts.slice(0, 2).join(', '))}</b><small>${esc(parts.slice(2).join(', '))}</small></button></li>`;
      }).join('');
      $('results').querySelectorAll('[data-pick]').forEach((b) => b.addEventListener('click', () => {
        const p = res[+b.dataset.pick];
        pickPlace({ label: p.display_name, lat: +p.lat, lon: +p.lon, bbox: p.boundingbox.map(Number) });
      }));
      if (res.length === 1) $('results').querySelector('button').focus();
    } catch (err) {
      $('e-address').textContent = 'The address search is busy. Wait a moment and press Find again.';
    } finally { $('find').disabled = false; $('find').textContent = 'Find'; }
  }
  // Suggestions as you type, like a maps app. Photon (komoot) is an OpenStreetMap search made for this; Nominatim's
  // policy forbids it, so Nominatim stays behind the Find button only. Nothing about the user is sent but the text.
  function pickPlace(p) {
    const moved = draft.lat !== p.lat || draft.lon !== p.lon;
    Object.assign(draft, { place: p.label, lat: p.lat, lon: p.lon, bbox: p.bbox });
    if (moved) draft.corners = [];
    save(); show(2, true);
  }
  const KIND = { house: 'Address', street: 'Street', city: 'City', town: 'Town', village: 'Village', district: 'Area', locality: 'Area', county: 'Region', state: 'Region', country: 'Country' };
  function photonRow(f) {
    const q = f.properties, [lon, lat] = f.geometry.coordinates;
    const line1 = q.name || [q.street, q.housenumber].filter(Boolean).join(' ') || q.city || q.country;
    const street = q.name && q.street ? [q.street, q.housenumber].filter(Boolean).join(' ') : '';
    const line2 = [street, q.district, q.city !== line1 ? q.city : '', q.state, q.country].filter((x, i, a) => x && a.indexOf(x) === i).join(', ');
    const kind = q.osm_key === 'place' || q.osm_key === 'highway' || q.osm_key === 'building' && !q.name ? (KIND[q.type] || 'Place') : (q.osm_value || 'place').replace(/_/g, ' ');
    const e = q.extent; // [minlon, maxlat, maxlon, minlat]
    const d = 0.002;
    const bbox = e ? [e[3], e[1], e[0], e[2]] : [lat - d, lat + d, lon - d, lon + d];
    return { line1, line2, kind, lat, lon, bbox, label: [line1, line2].filter(Boolean).join(', ') };
  }
  function suggest(input) {
    const box = document.createElement('ul');
    box.className = 'sa-suggest'; box.id = input.id + '-list'; box.setAttribute('role', 'listbox'); box.hidden = true;
    input.parentNode.appendChild(box);
    input.setAttribute('role', 'combobox'); input.setAttribute('aria-autocomplete', 'list');
    input.setAttribute('aria-controls', box.id); input.setAttribute('aria-expanded', 'false');
    let rows = [], at = -1, timer, ctl;
    const close = () => { box.hidden = true; at = -1; input.setAttribute('aria-expanded', 'false'); };
    const mark = () => box.querySelectorAll('li').forEach((li, i) => li.classList.toggle('on', i === at));
    async function run(text) {
      if (ctl) ctl.abort();
      ctl = new AbortController();
      try {
        const r = await fetch('https://photon.komoot.io/api/?limit=5&lang=en&q=' + encodeURIComponent(text), { signal: ctl.signal });
        if (!r.ok) return close();
        const j = await r.json();
        rows = (j.features || []).map(photonRow);
        if (input.value.trim() !== text) return;
        if (!rows.length) { box.innerHTML = '<li class="none">No match yet. Keep typing, or press Enter to search.</li>'; box.hidden = false; return; }
        box.innerHTML = rows.map((p, i) => `<li role="option" id="${box.id}-${i}" data-i="${i}"><i aria-hidden="true"></i><span><b>${esc(p.line1)}</b><small>${esc(p.line2)}</small></span><em>${esc(p.kind)}</em></li>`).join('');
        box.hidden = false; at = -1; input.setAttribute('aria-expanded', 'true');
        box.querySelectorAll('li[data-i]').forEach((li) => li.addEventListener('mousedown', (e) => { e.preventDefault(); choose(+li.dataset.i); }));
      } catch (err) { if (err.name !== 'AbortError') close(); }
    }
    function choose(i) {
      const p = rows[i]; if (!p) return;
      input.value = p.label; $('q').value = p.label; draft.q = p.label; close();
      if (window.track) try { track('site_suggest_pick'); } catch (_) {}
      pickPlace(p);
    }
    input.addEventListener('input', () => {
      clearTimeout(timer);
      const t = input.value.trim();
      if (t.length < 3 || /^https?:|goo\.gl/i.test(t) || coordsFrom(t)) return close();
      timer = setTimeout(() => run(t), 250);
    });
    input.addEventListener('keydown', (e) => {
      if (box.hidden || !rows.length) return;
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault(); at = (at + (e.key === 'ArrowDown' ? 1 : -1) + rows.length) % rows.length; mark();
        input.setAttribute('aria-activedescendant', box.id + '-' + at);
      } else if (e.key === 'Enter' && at >= 0) { e.preventDefault(); e.stopImmediatePropagation(); choose(at); }
      else if (e.key === 'Escape') close();
    });
    input.addEventListener('blur', () => setTimeout(close, 120));
  }
  suggest($('hq'));
  suggest($('q'));
  $('find').addEventListener('click', find);
  $('heroq').addEventListener('submit', (e) => {
    e.preventDefault();
    const v = $('hq').value.trim();
    show(1, true);
    if (v) { $('q').value = v; find(); } else $('q').focus();
  });
  $('q').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); find(); } });

  // ---------- 2: plot
  let map, poly, dots;
  function areaHa(ring) {
    if (ring.length < 3) return 0;
    const lat0 = ring.reduce((s, p) => s + p[0], 0) / ring.length;
    const kx = 111320 * Math.cos(lat0 * Math.PI / 180), ky = 110540;
    let a = 0;
    ring.forEach((p, i) => { const q = ring[(i + 1) % ring.length]; a += p[1] * kx * q[0] * ky - q[1] * kx * p[0] * ky; });
    return Math.abs(a) / 2 / 1e4;
  }
  function drawPlot() {
    const c = draft.corners;
    poly.setLatLngs(c); dots.clearLayers();
    c.forEach((p, i) => L.circleMarker(p, { radius: 6, color: '#1B1A17', weight: 2, fillColor: i ? '#CFF25A' : '#FF5A36', fillOpacity: 1 }).addTo(dots));
    const ha = areaHa(c);
    let msg = c.length ? `${c.length} corner${c.length > 1 ? 's' : ''}` : 'No corners yet. Tap the first corner of the plot.';
    let ok = c.length >= 3;
    if (ok) {
      msg += ` · ${ha < 1 ? Math.round(ha * 1e4).toLocaleString('en') + ' m²' : ha.toFixed(2) + ' ha'}`;
      if (ha < 0.005) { ok = false; msg += ' · too small: outline the whole plot'; }
      if (ha > 25) { ok = false; msg += ' · over the 25 ha limit: outline one plot'; }
    } else if (c.length) msg += ' · at least 3 needed';
    $('area').textContent = msg;
    $('plot-next').disabled = !ok;
  }
  function initMap() {
    if (!window.L) { $('e-plot').textContent = 'The map could not load. Check your connection and reload the page.'; return; }
    if (!map) {
      map = L.map('map', { scrollWheelZoom: false, tap: true });
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' }).addTo(map);
      poly = L.polygon([], { color: '#FF5A36', weight: 3, dashArray: '6 5', fillColor: '#FF5A36', fillOpacity: 0.15 }).addTo(map);
      dots = L.layerGroup().addTo(map);
      map.on('click', (e) => { draft.corners.push([+e.latlng.lat.toFixed(6), +e.latlng.lng.toFixed(6)]); save(); drawPlot(); });
    }
    setTimeout(() => {
      map.invalidateSize();
      if (draft.corners.length) map.fitBounds(L.latLngBounds(draft.corners).pad(0.6));
      else if (draft.lat != null) map.setView([draft.lat, draft.lon], 18);
      drawPlot();
    }, 30);
  }
  $('undo').addEventListener('click', () => { draft.corners.pop(); save(); drawPlot(); });
  $('clear').addEventListener('click', () => { draft.corners = []; save(); drawPlot(); });
  $('plot-next').addEventListener('click', () => show(3, true));

  // ---------- 3: questions
  function renderUses() {
    $('uses').innerHTML = cfg.uses.map((u, i) => `<button type="button" role="radio" class="opt${draft.use === u ? ' sel' : ''}" aria-checked="${draft.use === u}" data-use="${esc(u)}" data-act="use"><b>${String.fromCharCode(65 + i)}</b>${esc(u)}</button>`).join('');
    $('uses').querySelectorAll('[data-use]').forEach((b) => b.addEventListener('click', () => { draft.use = b.dataset.use; save(); renderUses(); }));
  }
  $('title').value = draft.title; $('email').value = draft.email;
  ['title', 'email'].forEach((id) => $(id).addEventListener('input', () => { draft[id] = $(id).value; save(); }));
  $('q-next').addEventListener('click', () => {
    $('e-q').textContent = '';
    if (!draft.use) { $('e-q').textContent = 'Pick what you will design (or “Not decided yet”).'; return; }
    if (!/^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$/.test($('email').value.trim())) { $('e-q').textContent = 'Enter the e-mail address for your receipt.'; $('email').focus(); return; }
    show(4, true);
  });

  // ---------- 4: review and pay
  function fillSummary() {
    const parts = (draft.place || draft.q).split(', ');
    $('sum-place').textContent = parts.slice(0, 2).join(', ');
    const ha = areaHa(draft.corners);
    const rows = [['Place', parts.slice(2, 5).join(', ') || draft.q], ['Plot', `${draft.corners.length} corners, ${ha < 1 ? Math.round(ha * 1e4).toLocaleString('en') + ' m²' : ha.toFixed(2) + ' ha'}`],
      ['Designing', draft.use], ['Title', draft.title || '(none)'], ['Receipt to', draft.email]];
    $('sum').innerHTML = rows.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('');
  }
  async function post(path, body) {
    const r = await fetch(API + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.error || 'The server did not answer. Try again in a minute.');
    return j;
  }
  async function checkout(id, t) {
    const c = await post(`/orders/${id}/checkout`, { t });
    location.href = c.checkout_url;
  }
  $('pay').addEventListener('click', async () => {
    $('e-pay').textContent = ''; $('pay').disabled = true;
    try {
      const ring = draft.corners.map((p) => [p[1], p[0]]);
      const o = await post('/orders', { query: draft.q || draft.place, boundary: { type: 'Polygon', coordinates: [ring.concat([ring[0]])] },
        use: draft.use, title: $('title').value.trim(), email: $('email').value.trim() });
      localStorage.setItem('sitepack-last-order', JSON.stringify({ id: o.id, t: o.token }));
      await checkout(o.id, o.token);
    } catch (err) { $('e-pay').textContent = err.message; $('pay').disabled = false; }
  });

  // ---------- 5: progress and download (also where the payment page returns to: ?order=<id>&t=<token>)
  const STAGES = [['paid', 'Payment received'], ['finding', 'Finding the site'], ['measuring', 'Measuring map data, terrain, sun and climate'],
    ['writing', 'Writing the analysis'], ['drawing', 'Drawing the sheets'], ['finished', 'Ready to download']];
  function stageIndex(j) {
    if (j.status === 'done') return 6;
    const s = (j.stage || '').toLowerCase();
    let k = 0;
    STAGES.forEach(([key], i) => { if (s.includes(key)) k = i; });
    if (s.includes('busy')) k = 2;
    return j.status === 'queued' ? 1 : Math.max(k, 1);
  }
  const FILES = [['crit.pdf', 'Crit pack', '9 sheets, A3 PDF'], ['pack.pdf', 'Full pack', '16 sheets, A3 PDF'],
    ['layers.zip', 'Drawing layers', 'SVG and DXF, plus the data'], ['analysis.md', 'The text', 'Markdown, to paste into your report']];
  function renderRun(j, id, t) {
    const k = stageIndex(j);
    $('stages').innerHTML = STAGES.map(([, label], i) => `<li class="${i < k ? 'done' : i === k ? 'now' : ''}"><i></i>${esc(label)}</li>`).join('');
    const link = `${location.origin}${location.pathname}?order=${encodeURIComponent(id)}&t=${encodeURIComponent(t)}`;
    $('resume').innerHTML = `Your link (keep it, it works for 14 days): <a class="link" href="${esc(link)}">${esc(link)}</a>`;
    if (j.status === 'done') {
      $('run-h').textContent = 'Your pack is ready';
      $('run-sub').textContent = j.query ? 'Site: ' + j.query : '';
      $('shuf').hidden = true;
      $('files').hidden = false;
      $('files').innerHTML = FILES.filter(([f]) => (j.files || []).includes(f)).map(([f, a, b], i) =>
        `<a class="btn ${i ? '' : 'dlall'}" href="${API}/jobs/${id}/${f}?t=${encodeURIComponent(t)}" data-act="dl-${f.split('.')[0]}"><span>${esc(a)}</span><small>${esc(b)}</small></a>`).join('');
      document.body.dataset.screen = 'site-done';
    } else if (j.status === 'failed') {
      $('run-h').textContent = 'We could not make this pack';
      $('run-sub').textContent = '';
      $('shuf').hidden = true;
      $('e-run').textContent = (j.error || 'Something went wrong on our side.') + (j.refund ? ' Your payment is flagged for a full refund: you need do nothing. Questions: hello@findgreatarchitecture.com' : '');
      document.body.dataset.screen = 'site-failed';
    }
  }
  async function poll(id, t) {
    show(5);
    let gone = 0;
    for (;;) {
      try {
        const r = await fetch(`${API}/jobs/${id}?t=${encodeURIComponent(t)}`);
        if (r.status === 404) { $('e-run').textContent = 'This order link is not valid or has expired.'; return; }
        const j = await r.json();
        if (j.status === 'awaiting_payment') {
          show(4);
          $('e-pay').textContent = 'The payment was not finished. You can pay now; nothing was charged.';
          $('pay').onclick = null;
          $('pay').addEventListener('click', (e) => { e.stopImmediatePropagation(); checkout(id, t).catch((err) => { $('e-pay').textContent = err.message; }); }, { capture: true, once: true });
          return;
        }
        renderRun(j, id, t);
        if (j.status === 'done' || j.status === 'failed') return;
        gone = 0;
      } catch (err) { if (++gone > 5) $('e-run').textContent = 'Lost touch with the server. This page keeps trying; your link still works.'; }
      await new Promise((ok) => setTimeout(ok, 4000));
    }
  }

  // ---------- start
  fetch(API + '/config').then((r) => r.json()).then((c) => { cfg = c; setPrice(); renderUses(); $('testnote').hidden = c.payments !== 'mock'; })
    .catch(() => { $('e-pay').textContent = 'Checkout is not open at the moment.'; });
  const qs = new URLSearchParams(location.search);
  if (qs.get('order') && qs.get('t')) { poll(qs.get('order'), qs.get('t')); $('make').scrollIntoView(); }
  else show(draft.corners.length >= 3 && draft.lat != null ? 2 : 1);
}
