(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const fa = n => Number(n).toLocaleString('fa-IR');
  const gl = (() => { try { return !!document.createElement('canvas').getContext('webgl2'); } catch (e) { return false; } })();
  const size = w => w < 700 ? Math.max(19, w / 19) : Math.min(46, Math.max(28, w / 40));

  const burger = $('.burger'), menu = o => { root.classList.toggle('open', o); burger.setAttribute('aria-expanded', o); burger.textContent = o ? 'بستن' : 'فهرست'; };
  burger.addEventListener('click', () => menu(!root.classList.contains('open')));
  $$('#nav a').forEach(a => a.addEventListener('click', () => menu(false)));
  addEventListener('keydown', e => { if (e.key === 'Escape' && root.classList.contains('open')) { menu(false); burger.focus(); } });

  const touchWall = (wall, el) => {
    el.addEventListener('pointermove', e => wall.point(e.clientX, e.clientY));
    el.addEventListener('pointerdown', e => wall.point(e.clientX, e.clientY));
    ['pointerleave', 'pointerup', 'pointercancel'].forEach(t => el.addEventListener(t, e => { if (t === 'pointerleave' || e.pointerType !== 'mouse') wall.leave(); }));
  };

  // ---- the wall that opens on every project
  const works = $('.works');
  if (works && gl && !calm && window.RajWall) {
    root.classList.add('live');
    const stage = $('.stage'), projs = $$('.proj'), links = $$('.course a'), stops = $$('.stop'), hello = $('.hello');
    const box = document.createElement('div'); box.className = 'plates'; stage.append(box);
    const plates = projs.map(p => { const x = $('.plate', p); box.append(x); return x; }); box.append(hello);
    projs.forEach((p, i) => p.style.setProperty('--fx', ['44%', '40%', '50%', '62%', '50%'][i]));
    const wall = new RajWall.Wall($('.stage>.wall'), { brick: size, wordFill: innerWidth < 700 ? .86 : .56, wordY: innerWidth < 700 ? 4.5 : .9, wordLeft: innerWidth < 700 ? null : 2.5 });
    wall.intro = true;
    const pics = projs.map(p => p.dataset.pic), HOLD = .55, STEP = 1.5;      // screens of scroll: opening, then one step per project
    const total = () => HOLD + STEP * 5 + .35;
    let sh = 1;
    const place = () => { const H = works.offsetHeight - stage.offsetHeight; sh = H / total(); stops.forEach((s, i) => { s.style.top = (HOLD + STEP * i + STEP * .8) * sh + 'px'; }); };
    let begun = 0;
    const draw = () => {
      const y = clamp(-works.getBoundingClientRect().top + stage.offsetTop * 0, 0, 1e9) / sh, u = Math.max(0, y - HOLD) / STEP, k = Math.min(4, Math.floor(u)), f = clamp(u - k);
      // f: 0-.36 lay the next picture, .36-.46 rest, .46-.72 open on the building, then hold
      const lay = clamp(f / .36), open = clamp((f - .46) / .26), at = y < HOLD ? 0 : k;
      if (y <= HOLD) wall.show('plain', 0, 'word', 0, begun);
      else if (f < .41) wall.show(k ? pics[k - 1] : 'word', k ? 1 : 0, pics[k], 0, lay);
      else wall.show(pics[k], 0, pics[k], 1, open);
      const see = y <= HOLD ? -1 : f < .3 ? k - 1 : k;
      projs.forEach((p, i) => p.classList.toggle('on', i === see));
      if (see >= 0) projs[see].style.setProperty('--z', 1.1 - .1 * (see === k ? ss(0, 1, open) : 1 + .2 * lay));
      wall.sunAt = clamp(y / total());
      hello.style.setProperty('--r', 100 * (1 - ss(HOLD * .55, HOLD + .1, y)) + '%');
      hello.style.visibility = y > HOLD + .12 ? 'hidden' : 'visible';
      plates.forEach((p, i) => { const r = i === k && y > HOLD ? ss(.44, .62, f) : i === k - 1 && y > HOLD ? 1 - ss(0, .14, f) : 0; p.style.setProperty('--r', r * 100 + '%'); p.style.visibility = r > .005 ? 'visible' : 'hidden'; });
      const now = y < HOLD + STEP * .3 ? 0 : k + (f > .2 || !k ? 1 : 0);
      links.forEach((a, i) => { a.classList.toggle('now', i === now); a.style.setProperty('--f', i === now ? 1 : 0); if (i === now) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    };
    place(); let q = false; const ask = () => { if (!q) { q = true; requestAnimationFrame(() => { q = false; draw(); }); } };
    addEventListener('scroll', ask, { passive: true }); addEventListener('resize', () => { place(); ask(); });
    const t0 = performance.now(); (function start(n) { begun = clamp((n - t0 - 350) / 1500); draw(); if (begun < 1) requestAnimationFrame(start); })(t0);
    touchWall(wall, stage);
    if (location.hash.startsWith('#p-')) requestAnimationFrame(() => $(location.hash)?.scrollIntoView({ behavior: 'instant' }));
    window.rajWall = wall;
  }

  // ---- the mason's string can be plucked
  $$('.string').forEach(s => {
    const p = $('path', s); let a = 0, x = 500, v = 0, held = false, run = false, t = 0;
    const set = () => p.setAttribute('d', `M0 50Q${x.toFixed(0)} ${(50 + a * 2).toFixed(1)} 1000 50`);
    const spring = n => { if (held) { run = false; return; } const dt = t ? Math.min(.03, (n - t) / 1000) : .016; t = n; for (let i = 0; i < 4; i++) { v += (-a * 2600 - v * 5) * dt / 4; a += v * dt / 4; } set(); if (Math.abs(a) + Math.abs(v) * .02 > .15) requestAnimationFrame(spring); else { a = v = 0; set(); run = false; } };
    s.addEventListener('pointermove', e => { const r = s.getBoundingClientRect(), y = (e.clientY - r.top) / r.height * 100 - 50; if (!held && Math.abs(y - a) < 14) held = true; if (held) { a = clamp(y, -42, 42); x = clamp((e.clientX - r.left) / r.width * 1000, 60, 940); set(); if (Math.abs(y) > 40) let_go(); } });
    const let_go = () => { if (!held) return; held = false; if (calm) { a = 0; set(); return; } t = 0; v = 0; if (!run) { run = true; requestAnimationFrame(spring); } };
    s.addEventListener('pointerleave', let_go); s.addEventListener('pointerup', let_go);
  });

  // ---- pattern book: each tile is laid brick by brick when it comes into view, and again on touch
  const rnd = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s); };
  const LAY = {      // [x, y, w, h, turn, blue] in a 12 x 6 field, bottom left origin
    rasteh() { const o = []; for (let j = 0; j < 11; j++) for (let i = -1; i < 9; i++) o.push([i * 1.6 + (j % 2) * .8, j * .56, 1.54, .5]); return o; },
    kalleh() { const o = []; for (let j = 0; j < 11; j++) for (let i = -1; i < 7; i++) { const x = i * 2.4 + (j % 2) * 1.2; o.push([x, j * .56, 1.54, .5], [x + 1.6, j * .56, .74, .5]); } return o; },
    hasiri() { const o = []; for (let j = 0; j < 4; j++) for (let i = 0; i < 8; i++) { const x = i * 1.6 - .2, y = j * 1.6 - .1; if ((i + j) % 2) o.push([x, y, 1.54, .74], [x, y + .8, 1.54, .74]); else o.push([x, y, .74, 1.54], [x + .8, y, .74, 1.54]); } return o; },
    jenaghi() { const o = [], q = Math.SQRT1_2, L = 1.7, W = .85; for (let k = -9; k < 16; k++) for (let m = -9; m < 16; m++) { const a = k * W, b = m * L * 1; for (const t of [0, 1]) { const x = t ? a + W * 0 + (m * 2) * W : a + W + (m * 2) * W, y = t ? a - (m * 2) * W : a - (m * 2) * W; const cx = t ? x + W / 2 : x + L / 2, cy = t ? y + L / 2 : y + W / 2; const X = (cx - cy) * q + 6, Y = (cx + cy) * q - 1; if (X > -1.5 && X < 13.5 && Y > -1.5 && Y < 7.5) o.push([X - (L - .07) / 2, Y - (W - .07) / 2, L - .07, W - .07, t ? -Math.PI / 4 : Math.PI / 4]); } } return o.sort((a, b) => a[1] - b[1]); },
    fakhr() { const o = []; for (let j = 0; j < 11; j++) for (let i = -1; i < 7; i++) o.push([i * 2.4 + (j % 2) * 1.2, j * .56, 1.66, .5]); return o; },
    banna() { const o = [], P = ['11111000', '01000001', '01010001', '01000001', '01111011']; for (let j = 0; j < 22; j++) for (let i = -1; i < 17; i++) { const x = i * .78 + (j % 2) * .39, y = j * .28, c = Math.floor((x + .37 - 2.2) / .95), r = 4 - Math.floor((y + .12 - .56) / .98); o.push([x, y, .74, .24, 0, r >= 0 && r < 5 && c >= 0 && c < 8 && P[r][c] === '1']); } return o; }
  };
  const tiles = $$('canvas[data-bond]').map(c => {
    const items = LAY[c.dataset.bond](), open = c.dataset.bond === 'fakhr', g = c.getContext('2d'); let t = 0, run = false, last = 0;
    const paint = () => {
      const w = c.clientWidth, d = Math.min(devicePixelRatio, 2); if (!w) return; if (c.width !== Math.round(w * d)) { c.width = Math.round(w * d); c.height = c.width / 2; }
      const s = c.width / 12, H = c.height; g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = open ? '#23303a' : '#b9b3a6'; g.fillRect(0, 0, c.width, H);
      if (open) { const k = g.createLinearGradient(0, 0, c.width, H); k.addColorStop(0, '#ffd99a'); k.addColorStop(.55, '#7f94a6'); k.addColorStop(1, '#2b3a48'); g.fillStyle = k; g.fillRect(0, 0, c.width, H); }
      const n = items.length, head = t * (n + 26);
      for (let i = 0; i < n; i++) {
        const q = clamp((head - i) / 26); if (q <= 0) break; const e = 1 - (1 - q) ** 3, [x, y, bw, bh, a = 0, blue] = items[i], v = rnd(i, 3), u = rnd(i, 9);
        const X = (x + bw / 2) * s, Y = H - (y + bh / 2) * s - (1 - e) * s * 1.1; g.setTransform(Math.cos(a), Math.sin(a), -Math.sin(a), Math.cos(a), X, Y); g.globalAlpha = Math.min(1, q * 3);
        const L = blue ? 46 + v * 9 : (v < .06 ? 44 : 58 + v * 12); g.fillStyle = 'rgba(20,24,28,.28)'; g.fillRect(-bw * s / 2 + s * .05, -bh * s / 2 + s * .06, bw * s, bh * s);
        g.fillStyle = blue ? `hsl(${228 + u * 4} 92% ${L}%)` : `hsl(${33 + u * 5} ${40 + u * 10}% ${L}%)`; g.fillRect(-bw * s / 2, -bh * s / 2, bw * s, bh * s);
        g.fillStyle = 'rgba(255,255,255,.17)'; g.fillRect(-bw * s / 2, -bh * s / 2, bw * s, Math.max(1, s * .035));
      }
      g.globalAlpha = 1;
    };
    const go = n => { const dt = last ? Math.min(.04, (n - last) / 1000) : .016; last = n; t = Math.min(1, t + dt / 1.7); paint(); if (t < 1) requestAnimationFrame(go); else run = false; };
    const play = () => { if (calm) { t = 1; paint(); return; } if (run) return; run = true; t = 0; last = 0; requestAnimationFrame(go); };
    c.parentElement.addEventListener('pointerenter', () => { if (t >= 1) play(); });
    addEventListener('resize', paint); return { c, play };
  });
  const once = (els, fn, th = .35) => { const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { io.unobserve(e.target); fn(e.target); } }), { threshold: th }); els.forEach(e => io.observe(e)); };
  once(tiles.map(t => t.c), el => tiles.find(t => t.c === el).play());

  // ---- drawings draw themselves
  $$('.draw').forEach(d => $$('path', d).forEach((p, i) => p.style.setProperty('--i', i)));
  once($$('.draw'), d => d.classList.add('go'), .2);

  // ---- turning wall on the case page
  const deg = $('#deg');
  if (deg) {
    const wrap = $('.turn-wall'), cv = $('canvas', wrap);
    const almond = (x, y, HW, HH) => { const e = Math.max(...[[-.42, -.1, .36, .62], [.36, .12, .34, .66]].map(([a, b, w, h]) => { const dy = (y / HH - b) / h, dx = (x / HW - a + .12 * dy) / w; return 1 - Math.sqrt(dx * dx + dy * dy * (1 + .5 * Math.abs(dx))); })); return ss(-.38, .22, e); };
    let wall = null;
    const read = () => {
      const d = +deg.value; $('.deg').textContent = fa(d) + ' درجه'; deg.setAttribute('aria-valuetext', fa(d) + ' درجه');
      // share of a 22 cm bay left clear by a brick 22 long and 10.5 deep, seen straight on and from the lane below
      const r = d * Math.PI / 180, clear = Math.max(0, 1 - (.95 * Math.cos(r) + .45 * Math.sin(r))), light = Math.round(100 * Math.max(.0, clear) * 1.25), view = Math.round(100 * Math.max(0, clear - .34) * .55);
      $('.g-light').textContent = fa(light) + '٪'; $('.g-view').textContent = fa(view) + '٪';
      if (wall) { const k = d / 88; wall.mask((x, y) => 1 - ss(.22, .62, almond(x, y, wall.HW, wall.HH) * k)); wall.wake(); }
    };
    if (gl && window.RajWall) {
      wall = new RajWall.Wall(cv, { brick: w => w < 700 ? 24 : 34, edge: null, reach: 0, night: true, mortar: '#6f6a66' }); wall.calm = calm; wall.show('plain', 0, 'plain', 0, 0);
      wall.extra = (x, y) => { const o = almond(x, y, wall.HW, wall.HH); return [o * deg.value * Math.PI / 180 + (1 - o) * .22 * Math.sin(x * .7 + y * .5), 0]; };
      wall.onsize = read;
    }
    deg.addEventListener('input', read); read();
  }

  // ---- paint a wall, then send it
  const form = $('.start form');
  if (form) {
    const area = $('.paint'), note = $('.paint-n'); let wall = null, n = 0, on = null;
    const count = () => { note.textContent = n ? `${fa(n)} آجر برگردانده‌اید.` : 'روی دیوار بکشید تا آجرها برگردند.'; };
    if (gl && window.RajWall) {
      wall = new RajWall.Wall($('canvas', area), { brick: w => w < 700 ? 30 : 40, reach: 1.1, edge: .5 }); wall.calm = calm; wall.show('plain', 0, 'plain', 0, 0); wall.sunAt = .25;
      const at = e => { const q = wall.brickAt(e.clientX, e.clientY); if (q < 0) return; if (on === null) on = wall.paint[q] ? 0 : 1; if (wall.paint[q] !== on) { wall.paint[q] = on; n += on ? 1 : -1; count(); wall.wake(); } };
      let down = false; const cv = $('canvas', area);
      cv.addEventListener('pointerdown', e => { down = true; on = null; if (e.pointerType === 'mouse') cv.setPointerCapture(e.pointerId); at(e); });
      cv.addEventListener('pointermove', e => { if (down) (e.getCoalescedEvents?.() || [e]).forEach(at); });
      ['pointerup', 'pointercancel'].forEach(t => cv.addEventListener(t, () => { down = false; }));
      wall.onsize = () => { n = 0; count(); };
      $('.reset').addEventListener('click', () => { wall.paint.fill(0); n = 0; count(); wall.wake(); });
    } else area.hidden = true;
    const latin = s => s.replace(/[۰-۹]/g, c => '۰۱۲۳۴۵۶۷۸۹'.indexOf(c)).replace(/[٠-٩]/g, c => '٠١٢٣٤٥٦٧٨٩'.indexOf(c)).replace(/[\s-]/g, '');
    const check = { where: v => v.trim().length > 2 ? '' : 'شهر و محله را بنویسید تا بدانیم کجا باید بیاییم.', name: v => v.trim().length > 2 ? '' : 'نام خود را بنویسید.', phone: v => /^(\+98|0098|0)?9\d{9}$/.test(latin(v)) ? '' : 'شمارهٔ موبایل باید ۱۱ رقم باشد و با ۰۹ شروع شود.' };
    const mark = k => { const m = check[k](form.elements[k].value); $(`#${k}-e`).textContent = m; form.elements[k].setAttribute('aria-invalid', !!m); return !m; };
    Object.keys(check).forEach(k => form.elements[k].addEventListener('input', () => { if (form.elements[k].getAttribute('aria-invalid') === 'true') mark(k); }));
    const sent = $('.sent');
    form.addEventListener('submit', e => {
      e.preventDefault(); const bad = Object.keys(check).filter(k => !mark(k)); if (bad.length) { form.elements[bad[0]].focus(); return; }
      const im = $('img', sent); im.hidden = !(wall && n);
      if (wall && n) { wall.r.render(wall.s, wall.c); im.src = wall.canvas.toDataURL('image/webp', .86); }
      $('.sent-t').textContent = `${form.elements.name.value.trim()} عزیز، دربارهٔ ${form.kind.value === 'چیز دیگر' ? 'پروژه‌تان' : form.kind.value} در ${form.where.value.trim()} تا دو روز کاری با شما تماس می‌گیریم.`;
      form.hidden = true; sent.hidden = false; sent.focus();
    });
    $('.again').addEventListener('click', () => { sent.hidden = true; form.hidden = false; form.reset(); });
  }
})();
