/* Portfolio Builder page: order -> files -> pay -> progress and downloads. Talks to online/core.py's API. */
(() => {
  const API = (document.querySelector('meta[name="pb-api"]')?.content || "").replace(/\/$/, "");
  const $ = (id) => document.getElementById(id);
  const KEY = "pb-order";
  let order = null;          // {id, token}
  let job = null;            // the last status from the API
  let cfg = {max_files: 150, max_file_mb: 100, max_total_mb: 1024, min_pictures: 3};
  const PICS = /\.(jpe?g|png|tiff?|webp|heic|bmp|pdf)$/i;
  const OK = /\.(jpe?g|png|tiff?|webp|heic|bmp|pdf|docx|txt|md)$/i;

  const mb = (b) => b < 1048576 ? Math.max(1, Math.round(b / 1024)) + " KB" : (b / 1048576).toFixed(b < 10485760 ? 1 : 0) + " MB";
  const err = (id, msg) => { $(id).textContent = msg || ""; };

  async function call(method, path, body, raw) {
    const opt = {method, headers: {}};
    if (raw !== undefined) opt.body = raw;
    else if (body !== undefined) { opt.body = JSON.stringify(body); opt.headers["Content-Type"] = "application/json"; }
    const r = await fetch(API + path, opt).catch(() => {
      throw Object.assign(new Error("We can't reach the AI Portfolio Generator right now. Check your connection, or try again in a few minutes."), {offline: true});
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(d.error || "Something went wrong (" + r.status + "). Try again.");
    return d;
  }

  function show(n) {
    window.dispatchEvent(new CustomEvent("studio:step", {detail: n}));      // nav.js: the page goes quiet while someone works
    document.querySelectorAll(".pb-step").forEach((s) => { s.hidden = +s.dataset.step !== n; });
    document.querySelectorAll("#steps span").forEach((s) => {
      if (+s.dataset.s === n) s.setAttribute("aria-current", "step"); else s.removeAttribute("aria-current");
    });
  }

  function save() {
    if (order) localStorage.setItem(KEY, JSON.stringify(order)); else localStorage.removeItem(KEY);
    if (order) history.replaceState(null, "", "?order=" + order.id + "&t=" + encodeURIComponent(order.token) + "#make");
  }

  async function refresh() {
    job = await call("GET", "/jobs/" + order.id + "?t=" + encodeURIComponent(order.token));
    return job;
  }

  /* ---------- step 1: you ---------- */
  $("s-you").addEventListener("submit", async (e) => {
    e.preventDefault();
    err("e-you");
    const body = {name: $("name").value, email: $("email").value, contact: $("contact").value, show_email: $("show-email").checked};
    $("you-next").disabled = true;
    try {
      if (order && job && !job.paid) {          // an order already open: change its details, keep its files
        await call("POST", "/orders/" + order.id + "?t=" + encodeURIComponent(order.token), body);
      } else {
        const d = await call("POST", "/orders", body);
        order = {id: d.id, token: d.token};
        save();
      }
      await refresh();
      drawFiles();
      show(2);
    } catch (ex) { err("e-you", ex.message); }
    $("you-next").disabled = false;
  });

  /* ---------- step 2: files ---------- */
  const queue = [];
  let busy = false;
  const local = [];          // rows for files still going up or refused here

  function drawFiles() {
    const list = $("list");
    list.textContent = "";
    for (const u of (job?.uploads || [])) {
      const li = document.createElement("li");
      li.innerHTML = '<span class="n"></span><span class="s"></span><button type="button" aria-label="Remove">×</button>';
      li.querySelector(".n").textContent = u.name;
      li.querySelector(".s").textContent = mb(u.bytes);
      li.querySelector("button").onclick = () => remove(u.name);
      list.appendChild(li);
    }
    for (const r of local) {
      const li = document.createElement("li");
      li.className = r.bad ? "bad" : "";
      li.innerHTML = '<span class="n"></span><span class="s"></span>';
      li.querySelector(".n").textContent = r.name;
      li.querySelector(".s").textContent = r.note;
      list.appendChild(li);
    }
    const n = job?.uploads?.length || 0, pics = job?.pictures || 0;
    $("count").textContent = n ? n + " file" + (n > 1 ? "s" : "") + " · " + mb(job.bytes) + " · " + pics + " picture" + (pics === 1 ? "" : "s") + (busy ? " · uploading…" : "") : (busy ? "Uploading…" : "No files yet.");
    $("files-next").disabled = busy || pics < cfg.min_pictures;
    if (!busy && n && pics < cfg.min_pictures) err("e-files", "Add at least " + cfg.min_pictures + " pictures or drawings.");
  }

  function add(files) {
    err("e-files");
    for (const f of files) {
      if (!OK.test(f.name)) { local.push({name: f.name, note: "not a type we read", bad: true}); continue; }
      if (f.size > cfg.max_file_mb * 1048576) { local.push({name: f.name, note: "over 100 MB", bad: true}); continue; }
      const row = {name: f.name, note: "waiting"};
      local.push(row);
      queue.push([f, row]);
    }
    drawFiles();
    pump();
  }

  async function pump() {
    if (busy) return;
    busy = true;
    while (queue.length) {
      const [f, row] = queue.shift();
      row.note = "uploading";
      drawFiles();
      try {
        await call("PUT", "/orders/" + order.id + "/files?t=" + encodeURIComponent(order.token) + "&name=" + encodeURIComponent(f.webkitRelativePath || f.name), undefined, f);
        local.splice(local.indexOf(row), 1);
        await refresh();
      } catch (ex) { row.note = ex.message.length > 40 ? "refused" : ex.message; row.bad = true; err("e-files", ex.message); }
    }
    busy = false;
    drawFiles();
  }

  async function remove(name) {
    try {
      await call("DELETE", "/orders/" + order.id + "/files/" + encodeURIComponent(name) + "?t=" + encodeURIComponent(order.token));
      await refresh();
      drawFiles();
    } catch (ex) { err("e-files", ex.message); }
  }

  $("pick").addEventListener("change", (e) => { add([...e.target.files]); e.target.value = ""; });
  const drop = $("drop");
  ["dragenter", "dragover"].forEach((t) => drop.addEventListener(t, (e) => { e.preventDefault(); drop.classList.add("over"); }));
  ["dragleave", "drop"].forEach((t) => drop.addEventListener(t, (e) => { e.preventDefault(); drop.classList.remove("over"); }));
  drop.addEventListener("drop", (e) => add([...e.dataTransfer.files]));

  $("files-next").addEventListener("click", () => {
    $("sum-name").textContent = job.name;
    $("sum-files").textContent = job.uploads.length + " files, " + job.pictures + " pictures and drawings";
    show(3);
  });
  document.querySelectorAll("[data-back]").forEach((b) => b.addEventListener("click", () => show(+b.dataset.back)));

  /* ---------- step 3: pay ---------- */
  $("pay").addEventListener("click", async () => {
    err("e-pay");
    $("pay").disabled = true;
    try {
      const d = await call("POST", "/orders/" + order.id + "/checkout", {t: order.token});
      location.href = d.checkout_url;
    } catch (ex) { err("e-pay", ex.message); $("pay").disabled = false; }
  });
  // Back from Dodo without paying: the browser shows this page as it was left, with the button still off
  addEventListener("pageshow", (e) => { if (e.persisted) $("pay").disabled = false; });

  /* ---------- step 4: progress and downloads ---------- */
  const NAMES = {"portfolio.pdf": ["Portfolio", "screen PDF, for e-mail"], "portfolio-print.pdf": ["Print PDF", "with bleed, for a print shop"],
                 "sample.pdf": ["Work sample", "5 pages, for applications"]};

  async function watch() {
    show(4);
    $("resume").textContent = "";
    for (;;) {
      try { await refresh(); err("e-run"); } catch (ex) {
        err("e-run", ex.message);
        if (!ex.offline) return;
        await new Promise((r) => setTimeout(r, 6000));      // a dropped connection: the work goes on without us, so keep asking
        continue;
      }
      if (!job.paid) { $("stage").textContent = "Waiting for the payment to come through…"; }
      else $("stage").textContent = job.stage ? job.stage[0].toUpperCase() + job.stage.slice(1) : "";
      if (job.status === "done") {
        $("run-h").textContent = "Your portfolio is ready";
        $("run-sub").textContent = "Read it once before you send it, the way a firm would. Your link works for 30 days.";
        $("stage").textContent = "Finished";
        $("stage").classList.add("done");
        const box = $("files");
        box.textContent = "";
        for (const f of job.files) {
          const a = document.createElement("a");
          a.href = API + "/jobs/" + order.id + "/" + f + "?t=" + encodeURIComponent(order.token);
          a.innerHTML = "<b></b><span></span>";
          a.querySelector("b").textContent = NAMES[f][0];
          a.querySelector("span").textContent = NAMES[f][1];
          box.appendChild(a);
        }
        box.hidden = false;
        $("again").hidden = false;
        window.dispatchEvent(new CustomEvent("studio:done"));
        return;
      }
      if (job.status === "failed") {
        $("run-h").textContent = "We couldn't make your portfolio";
        $("run-sub").textContent = (job.error || "") + " Your payment will be refunded in full; you don't need to do anything.";
        $("stage").textContent = "";
        $("again").hidden = false;
        return;
      }
      await new Promise((r) => setTimeout(r, 4000));
    }
  }

  $("again").addEventListener("click", () => {          // the finished order stays reachable from its e-mail link
    order = null;
    save();
    location.href = location.pathname + "#make";
  });

  /* ---------- the demo book ---------- */
  (() => {
    const box = $("demo"), n = +box.dataset.pages, strip = $("demo-strip"), big = $("demo-big");
    const f = (i) => "samples/" + String(i).padStart(2, "0");
    let at = 1;
    function go(i, scroll) {
      at = Math.min(n, Math.max(1, i));
      big.src = f(at) + ".webp";
      big.alt = "Demo portfolio, page " + at;
      $("demo-no").textContent = "Page " + at + " of " + n;
      $("demo-prev").disabled = at === 1;
      $("demo-next").disabled = at === n;
      [...strip.children].forEach((b, k) => { if (k + 1 === at) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
      const b = strip.children[at - 1];
      if (scroll) strip.scrollLeft = b.offsetLeft - strip.offsetLeft - (strip.clientWidth - b.clientWidth) / 2;
      if (at < n) new Image().src = f(at + 1) + ".webp";
    }
    for (let i = 1; i <= n; i++) {
      const b = document.createElement("button");
      b.type = "button";
      b.setAttribute("aria-label", "Page " + i);
      b.innerHTML = '<img src="' + f(i) + '-sm.webp" width="360" height="255" alt="" loading="lazy">';
      b.onclick = () => go(i, true);
      strip.appendChild(b);
    }
    $("demo-prev").onclick = () => go(at - 1, true);
    $("demo-next").onclick = () => go(at + 1, true);
    box.addEventListener("keydown", (e) => { if (e.key === "ArrowRight") go(at + 1, true); if (e.key === "ArrowLeft") go(at - 1, true); });
    go(1, false);
  })();

  /* ---------- start ---------- */
  (async () => {
    try {
      cfg = Object.assign(cfg, await call("GET", "/config"));
      document.querySelectorAll("[data-price]").forEach((s) => { s.textContent = cfg.price_usd; });
      document.querySelectorAll("[data-max-files]").forEach((s) => { s.textContent = cfg.max_files; });
      $("testnote").hidden = cfg.payments !== "mock";
    } catch (ex) { /* the page still shows; the first call will say what's wrong */ }
    const q = new URLSearchParams(location.search);
    const saved = q.get("order") ? {id: q.get("order"), token: q.get("t")} : JSON.parse(localStorage.getItem(KEY) || "null");
    if (!saved) return show(1);
    order = saved;
    try { await refresh(); } catch (ex) {
      order = null;
      if (ex.offline) err("e-you", ex.message + " Your order is safe: reload this page to get back to it.");      // stays saved
      else save();
      return show(1);
    }
    save();
    $("name").value = job.name; $("email").value = job.email; $("contact").value = job.contact || "";
    if (job.paid) return watch();
    if (q.get("order")) {                       // back from the checkout: the webhook may be a moment behind
      for (let i = 0; i < 5 && !job.paid; i++) { await new Promise((r) => setTimeout(r, 1500)); await refresh(); }
      if (job.paid) return watch();
    }
    drawFiles();
    show(job.uploads.length ? 2 : 1);
  })();
})();
