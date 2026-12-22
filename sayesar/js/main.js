(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const fa = n => Number(n).toLocaleString('fa-IR');
  const faD = s => String(s).replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]);
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const root = document.documentElement, top = $('.top');

  const burger = $('.burger');
  const menu = o => { root.classList.toggle('open', o); burger.setAttribute('aria-expanded', o); burger.textContent = o ? 'بستن' : 'فهرست'; };
  burger.addEventListener('click', () => menu(!root.classList.contains('open')));
  $$('#nav a').forEach(a => a.addEventListener('click', () => menu(false)));
  addEventListener('keydown', e => { if (e.key === 'Escape' && root.classList.contains('open')) { menu(false); burger.focus(); } });

  // ---- moon: fraction of the synodic month, and a drawing of it
  const moonAt = d => { const x = ((d.getTime() - Date.UTC(2000, 0, 6, 18, 14)) / 864e5) / 29.530588853; return x - Math.floor(x); };
  const moonSvg = ph => {
    const k = Math.cos(2 * Math.PI * ph), rx = Math.abs(k) * 9, wax = ph < .5;
    const lit = `M10 1A9 9 0 0 ${wax ? 1 : 0} 10 19A${rx.toFixed(2)} 9 0 0 ${(k > 0) === wax ? 0 : 1} 10 1Z`;
    return `<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="9" fill="none" stroke="currentColor" stroke-width="1" opacity=".55"/><path d="${lit}" fill="currentColor"/></svg>`;
  };
  const moonName = ph => ph < .04 || ph > .96 ? 'بی‌ماه' : ph < .21 ? 'هلال نو' : ph < .29 ? 'نیمهٔ اول' : ph < .46 ? 'رو به کامل' : ph < .54 ? 'ماه کامل' : ph < .71 ? 'رو به کاهش' : ph < .79 ? 'نیمهٔ دوم' : 'هلال آخر';
  $$('.mk').forEach(m => { m.innerHTML = moonSvg(+m.dataset.ph); });

  // ---- one day in the courtyard
  const day = $('.day'), stage = $('.stage'), orb = $('.orb');
  const sky = $$('.sky img'), fg = $$('.fg img'), hours = $$('.hours li');
  // sun and moon: x%, y%, size, colour, glow, moon-ness
  const orbs = [[88, 30, 9, [255, 244, 220], .5, 0], [52, 7, 8, [255, 252, 240], .75, 0], [20, 20, 9, [255, 240, 205], .7, 0], [7, 40, 15, [255, 150, 110], .5, 0], [76, 17, 11, [240, 243, 255], .3, 1]];
  const inks = ['#16204f', '#16204f', '#16204f', '#ffeeda', '#e8ecff'];
  const panels = [[207, 224, 234], [246, 226, 190], [247, 199, 150], [92, 34, 58], [13, 20, 54]];
  const mix = (a, b, t) => a + (b - a) * t;
  const sm = t => t * t * (3 - 2 * t);
  const drawDay = vh => {
    const r = day.getBoundingClientRect();
    const p = clamp(-r.top / (r.height - vh));
    const x = p * 5 - .35, i = clamp(Math.floor(x), 0, 4), f = clamp((x - i - .42) / .58);
    const t = i >= 4 ? 4 : i + sm(x < 0 ? 0 : f), a = Math.min(4, Math.floor(t)), g = t - a;
    [sky, fg].forEach(set => set.forEach((im, k) => {
      const on = k === a || (k === a + 1 && g > .001);
      im.style.visibility = on ? 'visible' : 'hidden';
      im.style.opacity = k === a ? 1 : k === a + 1 ? g : 0;
    }));
    const A = orbs[a], B = orbs[Math.min(4, a + 1)], st = stage.style;
    // between dusk and night the sun has set and the moon rises: cross them out of sight
    const swap = a === 3 && g > 0, h = swap ? (g < .5 ? g * 2 : 2 - g * 2) : 0, S = swap ? (g < .5 ? A : B) : null;
    const v = k => S ? S[k] : mix(A[k], B[k], g);
    st.setProperty('--ox', v(0) + '%'); st.setProperty('--oy', v(1) + h * 46 + '%'); st.setProperty('--os', v(2) + 'vmin');
    const c = [0, 1, 2].map(k => Math.round(S ? S[3][k] : mix(A[3][k], B[3][k], g)));
    st.setProperty('--oc', `rgb(${c})`); st.setProperty('--og', `rgb(${c} / ${v(4)})`); orb.classList.toggle('moon', !!(S ? S[5] : a === 4));
    st.setProperty('--panel', `rgb(${[0, 1, 2].map(k => Math.round(mix(panels[a][k], panels[Math.min(4, a + 1)][k], g)))})`);
    st.setProperty('--sink', clamp(p * 5 / .95) ** 1.5 * 62);
    st.setProperty('--lead', clamp(1 - p * 16)); st.setProperty('--p', p);
    hours.forEach((li, k) => {
      const c0 = k + .56, d = Math.abs(p * 5 - c0);
      const o = (k === 4 && p * 5 > c0) || (k === 0 && p * 5 < c0) ? 1 : clamp(2.6 - d * 5.2);
      li.style.opacity = o; li.style.visibility = o > .01 ? 'visible' : 'hidden';
    });
    return r.top <= 44 && r.bottom > 44 ? inks[Math.round(t)] : null;
  };

  // ---- heading with a long shadow that swings with the sun
  const gift = $('.gift h2');
  let sunX = .7;
  const cast = () => {
    const n = 34, o = [], dx = (sunX - .5) * -3.4, s = innerWidth / 1440;
    for (let i = 1; i <= n; i++) {
      const k = i / n, c = [mix(142, 207, k), mix(178, 224, k), mix(199, 234, k)].map(Math.round);
      o.push(`${(dx * i * s * 1.35).toFixed(1)}px ${(i * 1.9 * s).toFixed(1)}px 0 rgb(${c})`);
    }
    gift.style.setProperty('--cast', o.join(','));
  };

  // ---- cutaway: where the courtyard shade falls at a given hour in July
  const hour = $('#hour');
  if (hour) {
    const sun = $('.cut .sun'), shade = $('.cut .shade'), T = k => $(`[data-t=${k}]`);
    const L = 700, Rr = 1080, top0 = 200, gr = 432, H = gr - top0, W = Rr - L;
    const draw = () => {
      const h = +hour.value, th = (h - 5.9) / (19.6 - 5.9) * Math.PI, c = Math.cos(th), s = Math.sin(th);
      sun.setAttribute('transform', `translate(${(630 + 500 * c).toFixed(1)} ${(430 - 372 * s).toFixed(1)})`);
      const len = H * Math.abs(c) / s, east = c > 0;
      const wall = east ? Rr : L, far = east ? L : Rr, dir = east ? -1 : 1;
      const pts = len <= W ? [[wall, top0], [wall, gr], [wall + dir * len, gr]] : [[wall, top0], [wall, gr], [far, gr], [far, top0 + W * s / Math.abs(c)]];
      shade.setAttribute('points', pts.map(p => p.map(v => v.toFixed(1)).join()).join(' '));
      const part = Math.min(1, len / W), roof = 33.4 + 8 * Math.cos((h - 15) / 12 * Math.PI);
      T('roof').textContent = fa(Math.round(roof)) + '°';
      T('yard').textContent = fa(Math.round(roof - 3 - 7 * part)) + '°';
      T('hoz').textContent = fa(Math.round(23.6 + (roof - 33) * .05)) + '°';
      const hh = Math.floor(h), mm = Math.floor(Math.round((h - hh) * 60) / 5) * 5;
      const label = `${fa(hh)}:${faD(String(mm).padStart(2, '0'))}`;
      $('.hh').textContent = label; hour.setAttribute('aria-valuetext', `ساعت ${label}`);
      $('.shade-note').textContent = part > .97 ? 'همهٔ حیاط در سایه است.' : part < .06 ? 'آفتاب درست بالای سر است؛ وقت حوض‌خانه.' : `${fa(Math.round(part * 100))}٪ کف حیاط در سایه است.`;
    };
    hour.addEventListener('input', draw); draw();
    // the sun can be dragged directly as well
    const cut = $('.cut');
    const pull = e => {
      const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(cut.getScreenCTM().inverse());
      const th = Math.atan2(Math.max(.01, 430 - p.y) / 372, (p.x - 630) / 500);
      hour.value = 5.9 + th / Math.PI * (19.6 - 5.9); draw();
    };
    sun.addEventListener('pointerdown', e => { e.preventDefault(); sun.setPointerCapture(e.pointerId); pull(e); });
    sun.addEventListener('pointermove', e => { if (sun.hasPointerCapture(e.pointerId)) pull(e); });
  }

  // stars over the footer
  const stars = $('.stars');
  if (stars) {
    let s = 9; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
    stars.style.boxShadow = Array.from({ length: 150 }, () => `${(-rnd() * 100).toFixed(1)}vw ${(rnd() ** 1.4 * 60).toFixed(1)}rem ${rnd() > .86 ? '1px' : '0'} rgb(223 229 255/${(.25 + rnd() * .75).toFixed(2)})`).join(',');
  }

  // ---- header colours and hiding
  const zones = [['.gift', '#16204f'], ['.doors', '#16204f'], ['.cool', '#eaf6f3'], ['.town', '#e8ecff'], ['.come', '#16204f'], ['.foot', '#dfe5ff'], ['.r-orsi', '#e6f5f2'], ['.r-hoz', '#ffe3c4'], ['.r-bam', '#e3e9ff'], ['.all', '#16204f'], ['.done', '#e8ecff'], ['.bk', '#e8ecff']]
    .flatMap(([q, c]) => $$(q).map(el => [el, c]));
  let last = 0;
  const frame = () => {
    const y = scrollY, vh = innerHeight; let ink = null, bar = null, inside = false;
    for (const [el, c] of zones) { const r = el.getBoundingClientRect(); if (r.height && r.top <= 44 && r.bottom > 44) { ink = c; bar = el; } }
    if (day) { const c = drawDay(vh); if (c) { ink = c; inside = true; } }
    if (gift && !calm) { const r = gift.getBoundingClientRect(); if (r.top < vh && r.bottom > -300) { sunX = .95 - clamp((vh - r.top) / (vh + r.height)) * .95; cast(); } }
    if (ink) top.style.setProperty('--ink', ink);
    if (inside || y < vh * .3) top.classList.remove('away', 'solid');
    else if (y > last + 2) top.classList.add('away');
    else if (y < last - 2) { top.classList.remove('away'); top.classList.add('solid'); }
    if (bar) { const c = getComputedStyle(bar).backgroundColor; top.style.setProperty('--bar', /, 0\)$/.test(c) ? getComputedStyle(document.body).backgroundColor : c); }
    last = y;
  };
  if (gift) cast();
  let q = false;
  const ask = () => { if (!q) { q = true; requestAnimationFrame(() => { q = false; frame(); }); } };
  addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); addEventListener('load', ask); frame();

  // ---- booking
  const form = $('.bk');
  if (!form) return;
  const ROOM = { orsi: ['ارسی', 6400000, 3, 'room-orsi'], hoz: ['حوض‌خانه', 9800000, 2, 'room-pool'], bam: ['بام', 7200000, 2, 'room-roof'] };
  const want = new URLSearchParams(location.search).get('room');
  if (ROOM[want]) $(`input[name=room][value=${want}]`).checked = true;
  const num = new Intl.DateTimeFormat('en-US-u-ca-persian', { year: 'numeric', month: 'numeric', day: 'numeric' });
  const j = d => { const o = {}; num.formatToParts(d).forEach(p => { if (p.type !== 'literal') o[p.type] = parseInt(p.value, 10); }); return o; };
  const f = o => new Intl.DateTimeFormat('fa-IR-u-ca-persian', o);
  const add = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
  const key = d => Math.round(d.getTime() / 864e5);
  const today = new Date(); today.setHours(12, 0, 0, 0);
  const firstOf = d => add(d, 1 - j(d).day);
  const base = firstOf(today);
  let from = null, to = null, shown = base, guests = 2;
  const room = () => form.room.value;
  const roofShut = d => { const m = j(d).month; return m > 7; };
  const busy = d => { if (key(d) < key(today)) return true; if (room() === 'bam' && roofShut(d)) return true; const n = key(d) * 2654435761 % 4294967296 / 4294967296, g = { orsi: .1, hoz: .34, bam: .2 }[room()]; return (n * ({ orsi: 7, hoz: 13, bam: 29 })[room()]) % 1 < g; };
  const nextMonth = m => firstOf(add(m, 32));
  const prevMonth = m => firstOf(add(m, -2));
  const weekend = d => d.getDay() === 4 || d.getDay() === 5;
  const hint = $('.bk-hint'), rErr = $('.room-err');
  const month = m => {
    const M = j(m).month, cells = [];
    for (let i = 0; i < (m.getDay() + 1) % 7; i++) cells.push('<span></span>');
    for (let d = m; j(d).month === M; d = add(d, 1)) {
      const k = key(d), ph = moonAt(new Date(d.getTime() + 288e5)), b = busy(d);
      // a full night may still be chosen as the morning of departure
      const out = from && !to && k > key(from) && nights(from, d).every(x => !busy(x));
      const cls = from && k === key(from) ? 'edge from' : to && k === key(to) ? 'edge to' : from && to && k > key(from) && k < key(to) ? 'in' : '';
      cells.push(`<button type="button" class="day-b ${cls}" data-t="${d.getTime()}"${b && !out ? ' disabled' : ''} aria-pressed="${!!cls}" aria-label="${f({ weekday: 'long', day: 'numeric', month: 'long' }).format(d)}، ${moonName(ph)}${b && !out ? '، پر' : ''}">${fa(j(d).day)}${moonSvg(ph)}</button>`);
    }
    return `<section class="month"><h3>${f({ month: 'long' }).format(m)} ${faD(j(m).year)}</h3><div class="grid">${['ش', 'ی', 'د', 'س', 'چ', 'پ', 'ج'].map(x => `<span aria-hidden="true">${x}</span>`).join('')}${cells.join('')}</div></section>`;
  };
  function nights(a, b) { const o = []; for (let d = a; key(d) < key(b); d = add(d, 1)) o.push(d); return o; }
  const total = () => nights(from, to).reduce((s, d) => s + ROOM[room()][1] * (weekend(d) ? 1.15 : 1), 0);
  const D = d => f({ weekday: 'long', day: 'numeric', month: 'long' }).format(d);
  const paint = () => {
    $('.months').innerHTML = month(shown) + month(nextMonth(shown));
    $('.prev').disabled = key(shown) <= key(base);
    $('.next').disabled = key(shown) > key(add(base, 300));
    hint.textContent = !from ? 'روز ورود را انتخاب کنید.' : !to ? `ورود ${D(from)}. حالا روز خروج را انتخاب کنید.` : `${D(from)} تا ${D(to)}، ${fa(nights(from, to).length)} شب.`;
    const bill = $('.bill'); bill.innerHTML = '';
    if (from && to) {
      const n = nights(from, to), w = n.filter(weekend).length;
      const rows = [[`${ROOM[room()][0]}، ${fa(n.length)} شب`, fa(n.length * ROOM[room()][1])]];
      if (w) rows.push([`آخر هفته، ${fa(w)} شب`, fa(w * ROOM[room()][1] * .15)]);
      rows.push(['جمع به تومان', fa(total()), 'sum']);
      bill.innerHTML = rows.map(([a, b, c]) => `<dt class="${c || ''}">${a}</dt><dd class="${c || ''}">${b}</dd>`).join('');
    }
    $('.gn').textContent = fa(guests);
    $('.less').disabled = guests <= 1; $('.more').disabled = guests >= ROOM[room()][2];
  };
  const openMonth = () => {
    if (room() === 'bam' && roofShut(shown)) { while (roofShut(shown)) shown = nextMonth(shown); return true; }
    return false;
  };
  const roomChanged = () => {
    from = to = null; guests = Math.min(guests, ROOM[room()][2]);
    rErr.textContent = openMonth() ? 'بام از آبان تا اسفند بسته است. تقویم را به فروردین بردیم.' : '';
    paint();
  };
  $('.months').addEventListener('click', e => {
    const b = e.target.closest('.day-b'); if (!b) return;
    const d = new Date(+b.dataset.t);
    if (from && !to && key(d) > key(from) && nights(from, d).every(x => !busy(x))) to = d;
    else if (busy(d)) return;
    else { from = d; to = null; }
    rErr.textContent = ''; paint();
    $(`.day-b[data-t="${d.getTime()}"]`)?.focus({ preventScroll: true });
  });
  $('.prev').addEventListener('click', () => { shown = prevMonth(shown); paint(); });
  $('.next').addEventListener('click', () => { shown = nextMonth(shown); paint(); });
  form.addEventListener('change', e => { if (e.target.name === 'room') roomChanged(); });
  $('.less').addEventListener('click', () => { guests--; paint(); });
  $('.more').addEventListener('click', () => { guests++; paint(); });

  const latin = s => s.replace(/[۰-۹]/g, c => '۰۱۲۳۴۵۶۷۸۹'.indexOf(c)).replace(/[٠-٩]/g, c => '٠١٢٣٤٥٦٧٨٩'.indexOf(c)).replace(/[\s-]/g, '');
  const check = {
    name: v => v.trim().length > 2 ? '' : 'نام خود را بنویسید تا اتاق را به همان نام نگه داریم.',
    phone: v => /^(\+98|0098|0)?9\d{9}$/.test(latin(v)) ? '' : 'شمارهٔ موبایل باید ۱۱ رقم باشد و با ۰۹ شروع شود.'
  };
  const mark = k => { const m = check[k](form[k].value); $(`#${k}-e`).textContent = m; form[k].setAttribute('aria-invalid', !!m); return !m; };
  Object.keys(check).forEach(k => form[k].addEventListener('input', () => { if (form[k].getAttribute('aria-invalid') === 'true') mark(k); }));
  const done = $('.done');
  form.addEventListener('submit', e => {
    e.preventDefault();
    const ok = Object.keys(check).map(mark);
    if (!from || !to) { rErr.textContent = 'اول روز ورود و خروج را از تقویم انتخاب کنید.'; $('.bk-cal').scrollIntoView({ block: 'start' }); return; }
    if (ok.includes(false)) { form[Object.keys(check)[ok.indexOf(false)]].focus(); return; }
    const R = ROOM[room()], ph = moonAt(new Date(from.getTime() + 288e5));
    $('img', done).src = `img/${R[3]}.webp`;
    $('.done-t').textContent = `${form.name.value.trim()} عزیز، ${R[0]} از ${D(from)} تا ${D(to)} برای ${fa(guests)} نفر رزرو شد. جمع: ${fa(total())} تومان، موقع ورود می‌پردازید.`;
    $('.done-moon').textContent = `شب اول: ${moonName(ph)}.`;
    form.hidden = true; done.hidden = false; scrollTo(0, 0); done.focus();
  });
  $('.again').addEventListener('click', () => { done.hidden = true; form.hidden = false; scrollTo(0, 0); });
  openMonth() && (rErr.textContent = 'بام از آبان تا اسفند بسته است. تقویم را به فروردین بردیم.');
  paint();
})();
