/* Quiet mode for a tool's page (owner, 24 Dec 2026: "if they're using that, then that should be distraction free").
   Working (from Start until the files are ready): the tabs, the page's selling parts and the footer go; the logo, the
   form and one way out stay. Finished: the tabs come back, with the next useful tool under the files.
   A tool's script says where it is:  dispatchEvent(new CustomEvent('studio:step', {detail: 2}))  and  'studio:done'. */
(() => {
  const make = document.getElementById('make'), head = document.querySelector('.top.lnav'), body = document.body;
  if (!make || !head) return;
  const start = head.querySelector('[data-nav="start"]');
  const out = document.createElement('button');
  out.type = 'button'; out.className = 'btn small ghost nav-exit'; out.textContent = 'Close';
  out.setAttribute('aria-label', 'Close and go back to the page. Your order is saved.');
  head.appendChild(out);
  let step = 1, done = false, left = false;
  function set(on, jump) {
    if (body.classList.contains('at-work') === on) return;
    body.classList.toggle('at-work', on);
    if (jump) window.scrollTo(0, 0);
  }
  const asked = () => location.hash === '#make';
  function sync(jump) {
    set(!done && !left && (asked() || step > 1), jump);
    if (start) start.textContent = done ? 'Your files' : step > 1 ? 'Continue' : 'Start';
  }
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href="#make"]');
    if (!a) return;
    left = false;
    if (!done) { e.preventDefault(); if (!asked()) history.pushState(null, '', '#make'); sync(true); const f = make.querySelector('input:not([type=file]):not([hidden])'); if (f && f.offsetParent) f.focus({ preventScroll: true }); }
  });
  out.addEventListener('click', () => { left = true; history.pushState(null, '', location.pathname); sync(true); });
  window.addEventListener('popstate', () => { left = !asked(); sync(true); });
  window.addEventListener('studio:step', (e) => { step = +e.detail || 1; sync(false); });
  window.addEventListener('studio:done', () => { done = true; body.classList.add('finished'); sync(true); const n = document.querySelector('.nextup'); if (n) n.hidden = false; window.scrollTo(0, 0); });
  const n = document.querySelector('.nextup'); if (n) n.hidden = true;
  sync(false);
})();
