// Paper to house. The bar belongs to the visitor. It opens on the drawing, the picture where the site table ends. Nothing here follows the scroll.
export function mount(section, {base}) {
  const cv = section.querySelector('.pc-cv'), cx = cv.getContext('2d', {alpha: false}), bar = section.querySelector('.pc-bar');
  const btns = [...section.querySelectorAll('.pc-btns button')], says = [...section.querySelectorAll('.pc-steps p')], calm = matchMedia('(prefers-reduced-motion:reduce)');
  const small = matchMedia('(max-width:760px)');
  let info, set_, N = 0, t = 0, raf = 0, W = 0, H = 0, fit = {s: 1, x: 0, y: 0}, near = false;
  const load = async () => {
    if (near) return; near = true;
    info = await (await fetch(base + 'cuadros.json')).json();
    pick(); small.addEventListener('change', pick);
  };
  const cache = {};
  function pick() {
    const k = small.matches && info.m ? 'm' : 'd';
    set_ = cache[k] ||= {...info[k], house: [], paper: [], started: false};
    N = set_.n; size();
    if (!set_.started) { set_.started = true; fetchAll(set_); }
  }
  // The frame under the bar first, then ever finer steps, so the bar works almost at once.
  async function fetchAll(q) {
    const mid = Math.round(t * (q.n - 1)), seen = new Set(), order = [];
    const add = i => { if (i >= 0 && i < q.n && !seen.has(i)) { seen.add(i); order.push(i); } };
    add(mid); add(0); add(q.n - 1);
    for (const s of [12, 6, 3, 1]) for (let i = 0; i < q.n; i += s) add(i);
    const jobs = order.flatMap(i => [['house', i], ['paper', i]]);
    const work = async () => {
      for (let j; (j = jobs.shift());) {
        const im = new Image(); im.decoding = 'async';
        im.src = `${base}${q.dir}/${j[0] === 'house' ? 'casa' : 'papel'}/${String(j[1] + 1).padStart(4, '0')}.webp`;
        try { await im.decode(); q[j[0]][j[1]] = im; if (q === set_) ask(); } catch { /* a neighbour frame stands in */ }
      }
    };
    await Promise.all(Array.from({length: 6}, work));
  }
  // Each half is only stored on its own side of the bar, so stand-ins are taken from the side that covers it.
  const from = (a, i, d) => { for (let k = i; k >= 0 && k < N; k += d) if (a[k]) return a[k]; };
  function draw() {
    raf = 0; if (!set_ || !W) return;
    const f = t * (N - 1), bx = fit.x + t * set_.w * fit.s, h = from(set_.house, Math.ceil(f), 1), p = from(set_.paper, Math.floor(f), -1);
    const w = set_.w * fit.s, hh = set_.h * fit.s;
    if (p) cx.drawImage(p, fit.x, fit.y, w, hh);
    if (h && bx > 0) { cx.save(); cx.beginPath(); cx.rect(0, 0, bx, H); cx.clip(); cx.drawImage(h, fit.x, fit.y, w, hh); cx.restore(); }
  }
  const ask = () => { raf ||= requestAnimationFrame(draw); };
  function size() {
    const r = cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2); if (!r.width) return;
    W = cv.width = Math.round(r.width * d); H = cv.height = Math.round(r.height * d);
    if (set_) { const s = Math.max(W / set_.w, H / set_.h); fit = {s, x: (W - set_.w * s) / 2, y: (H - set_.h * s) * .5}; }
    place(); ask();
  }
  // Where the picture is cropped at the sides, the last stretch by each edge still reaches the full drawing and the full house.
  const lo = () => set_ ? -fit.x / (set_.w * fit.s) : 0, EDGE = .06;
  const toT = u => { if (u < .012) return 0; if (u > .988) return 1; const a = lo(), v = 1 - 2 * a, x = a + u * v; return u < EDGE ? x * u / EDGE : u > 1 - EDGE ? 1 - (1 - x) * (1 - u) / EDGE : x; };
  const toU = q => { let a = 0, b = 1; for (let i = 0; i < 22; i++) { const m = (a + b) / 2; toT(m) < q ? a = m : b = m; } return (a + b) / 2; };
  const words = () => document.documentElement.lang.startsWith('es') ? ['Dibujo', 'Casa terminada'] : ['Drawing', 'Finished house'];
  function place() {
    const u = toU(t), px = (set_ ? Math.min(1, Math.max(0, (fit.x + t * set_.w * fit.s) / W)) : u) * cv.clientWidth, v = Math.round(t * 100), w = words();
    bar.style.setProperty('--pc-px', Math.min(cv.clientWidth - 1, Math.max(1, px)) + 'px');
    bar.style.setProperty('--pc-in', Math.max(0, 48 - px) - Math.max(0, px - cv.clientWidth + 48) + 'px'); // the grip never leaves the screen
    bar.setAttribute('aria-valuenow', v); bar.setAttribute('aria-valuetext', v < 3 ? w[0] : v > 97 ? w[1] : `${v}% ${w[1].toLowerCase()}`);
    const k = step();
    btns.forEach((b, i) => b.setAttribute('aria-pressed', i === k)); says.forEach((e, i) => { if (e.hidden !== (i !== k)) e.hidden = i !== k; });
  }
  // The step is the last one the bar has reached.
  const step = () => btns.reduce((k, b, i) => t >= +b.dataset.to - .02 ? i : k, 0);
  let go = 0;
  const put = v => { t = Math.min(1, Math.max(0, v)); place(); ask(); };
  const stop = () => { cancelAnimationFrame(go); go = 0; };
  function glide(to) {
    stop(); if (calm.matches) return put(to);
    const a = t, t0 = performance.now(), ms = 700 + 2600 * Math.abs(to - a);
    const tick = n => { const k = Math.min(1, (n - t0) / ms); put(a + (to - a) * (k * k * k * (k * (6 * k - 15) + 10))); go = k < 1 ? requestAnimationFrame(tick) : 0; };
    go = requestAnimationFrame(tick);
  }
  let held = null;
  const move = e => { const r = cv.getBoundingClientRect(); put(toT(Math.min(1, Math.max(0, (e.clientX - r.left - held) / r.width)))); };
  const down = e => {
    if (e.button) return; stop(); load();
    const g = bar.firstElementChild.getBoundingClientRect(); held = e.currentTarget === bar ? e.clientX - g.left - g.width / 2 : 0;
    e.currentTarget.setPointerCapture(e.pointerId); bar.classList.add('on');
    if (e.currentTarget === bar) { bar.focus({preventScroll: true}); e.preventDefault(); } else if (e.pointerType === 'mouse') move(e);
  };
  const up = () => { held = null; bar.classList.remove('on'); };
  for (const el of [bar, cv]) {
    el.addEventListener('pointerdown', down); el.addEventListener('pointermove', e => { if (held !== null) move(e); });
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('lostpointercapture', up);
  }
  bar.addEventListener('keydown', e => {
    const d = {ArrowLeft: -.02, ArrowDown: -.02, ArrowRight: .02, ArrowUp: .02, PageDown: -.1, PageUp: .1}[e.key];
    if (d) { stop(); put(t + d); } else if (e.key === 'Home') glide(0); else if (e.key === 'End') glide(1); else return;
    e.preventDefault();
  });
  btns.forEach(b => b.addEventListener('click', () => { load(); glide(+b.dataset.to); }));
  new ResizeObserver(size).observe(cv);
  new MutationObserver(place).observe(document.documentElement, {attributes: true, attributeFilter: ['lang']});
  new IntersectionObserver((e, o) => { if (e.some(x => x.isIntersecting)) { o.disconnect(); load(); } }, {rootMargin: '150% 0px'}).observe(section);
  size();
  return {set(p) { stop(); put(p); }};
}
