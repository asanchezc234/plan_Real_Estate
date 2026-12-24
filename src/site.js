const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
const T = {
  en: {
    name: 'Enter your name.', phone: 'Enter a phone number with at least 10 digits.', need: 'Tell us what you need.',
    subject: 'Renovation request from ', sent: 'Your email app should open with the message ready. Press send there. If nothing opened, copy the message and write to iq.home.r@gmail.com.',
    copied: 'Message copied. Paste it in an email to iq.home.r@gmail.com.', noCopy: 'Copying did not work here. Select the text above to copy it.',
    add: 'Add it to my message', added: 'In your message',
    prop: ['a house', 'a townhouse', 'a condo', 'a property'], plan: ['sell it', 'host guests in it', 'rent it by the room', 'live in it'],
    work: ['the kitchen', 'the bathrooms', 'the floors', 'the paint', 'the carpentry', 'the layout'], and: ' and ',
    link: 'Link copied. Paste it wherever you like.', noLink: 'Copying did not work here. Copy the address from the top of the browser.',
    have: 'I have ', want: ' and I want to ', look: ' Please look at ', like: ' I like the ', list: 'the ',
  },
  es: {
    name: 'Escribe tu nombre.', phone: 'Escribe un teléfono de al menos 10 dígitos.', need: 'Cuéntanos qué necesitas.',
    subject: 'Solicitud de renovación de ', sent: 'Tu correo debería abrirse con el mensaje listo. Pulsa enviar allí. Si no se abrió, copia el mensaje y escribe a iq.home.r@gmail.com.',
    copied: 'Mensaje copiado. Pégalo en un correo a iq.home.r@gmail.com.', noCopy: 'Aquí no se pudo copiar. Selecciona el texto de arriba para copiarlo.',
    add: 'Agregar a mi mensaje', added: 'Ya está en tu mensaje',
    prop: ['una casa', 'un townhouse', 'un apartamento', 'una propiedad'], plan: ['venderla', 'recibir huéspedes', 'rentarla por cuarto', 'vivir en ella'],
    work: ['la cocina', 'los baños', 'los pisos', 'la pintura', 'la carpintería', 'la distribución'], and: ' y ',
    link: 'Enlace copiado. Pégalo donde quieras.', noLink: 'Aquí no se pudo copiar. Copia la dirección que aparece arriba en el navegador.',
    have: 'Tengo ', want: ' y quiero ', look: ' Revisen ', like: ' Me gusta: ', list: '',
  },
}[document.documentElement.lang];

// Phone menu: closes after a choice, on Escape and on a tap outside
const menu = $('.menu');
menu.addEventListener('click', e => { if (e.target.closest('a')) menu.open = false; });
addEventListener('keydown', e => { if (e.key === 'Escape' && menu.open) { menu.open = false; $('summary', menu).focus(); } });
addEventListener('pointerdown', e => { if (!menu.contains(e.target)) menu.open = false; });

document.documentElement.classList.add('js');
const stage = $('#stage'), cut = $('#cut');
if (stage) {
  const setCut = () => stage.style.setProperty('--p', cut.value + '%');
  cut.addEventListener('input', setCut); setCut();
}
if ($('#story')) project();
if ($('#form')) home();

function project() {
  const slides = $('.slides'), ticks = $$('#story .ticks i'), turn = $$('.turn button');
  let at = 0;
  const mark = () => {
    at = Math.round(slides.scrollLeft / slides.clientWidth);
    ticks.forEach((t, i) => t.classList.toggle('on', i <= at));
    turn[0].disabled = at === 0; turn[1].disabled = at === ticks.length - 1;
  };
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  turn.forEach(b => b.addEventListener('click', () => slides.scrollTo({ left: (at + +b.dataset.go) * slides.clientWidth, behavior: calm ? 'auto' : 'smooth' })));
  slides.addEventListener('scroll', mark, { passive: true }); addEventListener('resize', mark); mark();

  const share = $('#share'), status = $('.status');
  share.addEventListener('click', async () => {
    if (navigator.share) { try { await navigator.share({ title: share.dataset.title, url: location.href }); } catch { /* closed without sharing */ } return; }
    try { await navigator.clipboard.writeText(location.href); status.textContent = T.link; } catch { status.textContent = T.noLink; }
  });
}

function home() {
  // House: open a room
  const rooms = $$('.rm');
  const pick = r => {
    rooms.forEach(x => x.setAttribute('aria-pressed', String(x === r)));
    $$('.cap').forEach(c => { c.hidden = c.dataset.for !== r.dataset.rm; });
  };
  rooms.forEach(r => {
    r.addEventListener('pointerenter', e => e.pointerType === 'mouse' && pick(r));
    r.addEventListener('click', () => pick(r));
    r.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(r); } });
  });

  // Plans: the photo opens from the pointer; on touch screens, when the panel is in the middle of the screen
  const panels = $$('.panel');
  panels.forEach(p => {
    const at = (e, on) => {
      if (e.pointerType !== 'mouse') return;
      const r = p.getBoundingClientRect();
      p.style.setProperty('--x', e.clientX - r.left + 'px'); p.style.setProperty('--y', e.clientY - r.top + 'px');
      p.classList.toggle('on', on);
    };
    p.addEventListener('pointerenter', e => at(e, true));
    p.addEventListener('pointerleave', e => at(e, false));
  });
  if (matchMedia('(hover:none)').matches) {
    const io = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle('on', e.isIntersecting)), { rootMargin: '-42% 0px -42% 0px' });
    panels.forEach(p => io.observe(p));
  }

  // Job-site strip and its tape measure
  const film = $('#film'), tape = $('#tape'), shots = $$('figure', film);
  const reach = () => film.scrollWidth - film.clientWidth;
  const say = () => {
    const mid = film.scrollLeft + film.clientWidth / 2;
    const now = shots.find(s => s.offsetLeft - film.offsetLeft + s.offsetWidth >= mid) || shots.at(-1);
    tape.setAttribute('aria-valuetext', $('figcaption', now).textContent);
  };
  let sliding = false, drag = null;
  tape.addEventListener('input', () => { sliding = true; film.scrollLeft = tape.value / 1000 * reach(); });
  film.addEventListener('scroll', () => { if (!sliding) tape.value = film.scrollLeft / reach() * 1000; sliding = false; say(); }, { passive: true });
  film.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse') drag = [e.clientX, film.scrollLeft]; });
  addEventListener('pointermove', e => { if (drag) film.scrollLeft = drag[1] + drag[0] - e.clientX; });
  ['pointerup', 'pointercancel'].forEach(t => addEventListener(t, () => { drag = null; }));
  say();

  // Finishes: show where a sample sits in the house, and keep it for the message
  const room = $('#room'), dot = $('.dot'), lead = $('.lead'), keep = $('#keep'), samples = $$('.sw button'), liked = new Set();
  const current = () => samples.find(b => b.getAttribute('aria-pressed') === 'true');
  function show(b) {
    samples.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    $$('img', room).forEach(i => i.classList.toggle('on', i.dataset.k === b.dataset.r));
    const im = $('img.on', room), R = room.getBoundingClientRect(), L = lead.getBoundingClientRect(), s = $('img', b).getBoundingClientRect();
    const w = +im.getAttribute('width'), h = +im.getAttribute('height'), k = Math.max(R.width / w, R.height / h);
    const x = (b.dataset.x / 100 - .5) * w * k + R.width / 2, y = Math.max(24, Math.min(R.height - 24, (b.dataset.y / 100 - .5) * h * k + R.height / 2));
    dot.style.left = x + 'px'; dot.style.top = y + 'px';
    const d = `M${s.left - L.left + s.width / 2} ${s.top - L.top - 3}v-8H${R.left - L.left - 48}V${R.top - L.top + y}H${R.left - L.left + x - 12}`;
    $$('path', lead).forEach(p => p.setAttribute('d', d));
    const on = liked.has(b);
    keep.setAttribute('aria-pressed', String(on)); keep.textContent = on ? T.added : T.add;
  }
  samples.forEach(b => b.addEventListener('click', () => show(b)));
  keep.addEventListener('click', () => { const b = current(); if (!liked.delete(b)) liked.add(b); show(b); touched(); });
  const redraw = () => show(current());
  addEventListener('resize', redraw); addEventListener('load', redraw); redraw();

  // Message: written from everything the visitor picked on the way down
  const form = $('#form'), fields = $$('input,textarea', form), status = $('.status', form), need = form.elements.need, redo = $('#redo'), mine = $('#mine'), note = $('#note');
  const join = a => a.length > 1 ? a.slice(0, -1).join(', ') + T.and + a.at(-1) : a[0];
  const chosen = n => $$(`#pickers [name=${n}]:checked`).map(i => T[n][i.value]);
  let auto = '';
  function write() {
    const [prop] = chosen('prop'), [plan] = chosen('plan'), work = chosen('work'), like = [...liked].map(b => b.dataset.name);
    // [text, was it picked by the visitor?]
    const parts = [[T.have], [prop, 1]];
    if (plan) parts.push([T.want], [plan, 1]);
    parts.push(['.']);
    if (work.length) parts.push([T.look], [join(work), 1], ['.']);
    if (like.length) parts.push([T.like], [join(like), 1], ['.']);
    const text = parts.map(p => p[0]).join('');
    if (!plan) parts.splice(2, 0, [T.want], [null]);
    note.replaceChildren(...parts.map(([t, picked]) => {
      if (t && !picked) return t;
      const b = document.createElement(t ? 'b' : 'span');
      if (t) b.textContent = t; else b.className = 'gap';
      return b;
    }));
    if (!need.value || need.value === auto) need.value = text;
    auto = text;
    redo.hidden = need.value === auto;
  }
  const touched = () => { write(); mine.hidden = false; };
  $$('#pickers input').forEach(i => i.addEventListener('change', () => { if (i.name === 'plan') mark(+i.value); touched(); }));
  const mark = n => panels.forEach((p, i) => p.classList.toggle('picked', i === n));
  panels.forEach((p, i) => p.addEventListener('click', () => { $(`#pickers [name=plan][value="${i}"]`).checked = true; mark(i); touched(); }));
  redo.addEventListener('click', () => { need.value = auto; redo.hidden = true; need.focus(); });

  const good = f => f.name === 'phone' ? f.value.replace(/\D/g, '').length >= 10 : f.value.trim() !== '';
  const check = f => {
    const ok = good(f);
    f.setAttribute('aria-invalid', String(!ok));
    $('#' + f.getAttribute('aria-describedby')).textContent = ok ? '' : T[f.name];
    return ok;
  };
  fields.forEach(f => f.addEventListener('input', () => { if (f.getAttribute('aria-invalid') === 'true') check(f); if (f === need) redo.hidden = need.value === auto; }));
  const body = () => [need.value.trim(), '', form.elements.name.value.trim(), form.elements.phone.value.trim()].join('\n').trim();
  form.addEventListener('submit', e => {
    e.preventDefault();
    const bad = fields.filter(f => !check(f));
    if (bad.length) { status.textContent = ''; bad[0].focus(); return; }
    status.textContent = T.sent;
    location.href = 'mailto:iq.home.r@gmail.com?subject=' + encodeURIComponent(T.subject + form.elements.name.value.trim()) + '&body=' + encodeURIComponent(body());
  });
  $('#copy').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(body()); status.textContent = T.copied; } catch { status.textContent = T.noCopy; need.select(); }
  });
  // A project page can send the visitor here with something already picked, as in ?work=0
  for (const [name, value] of new URLSearchParams(location.search)) {
    const input = $$('#pickers input').find(i => i.name === name && i.value === value);
    if (!input) continue;
    input.checked = true; mine.hidden = false;
    if (name === 'plan') mark(+value);
  }
  write();
}
