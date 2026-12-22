(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const fa = n => Number(n).toLocaleString('fa-IR');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const wide = matchMedia('(min-width: 861px)');
  const root = document.documentElement;

  // phone menu
  const burger = $('.burger');
  const menu = open => {
    root.classList.toggle('open', open);
    burger.setAttribute('aria-expanded', open);
    burger.firstElementChild.textContent = open ? 'بستن' : 'فهرست';
  };
  burger.addEventListener('click', () => menu(!root.classList.contains('open')));
  $$('#nav a').forEach(a => a.addEventListener('click', () => menu(false)));
  addEventListener('keydown', e => { if (e.key === 'Escape' && root.classList.contains('open')) { menu(false); burger.focus(); } });

  // the header takes the ink colour of whatever is beneath it
  const inks = [['.hero', '#8a0f2b'], ['.herb', '#f1efbf'], ['.sherbet', '#8a0f2b'], ['.ways > h2', '#8a0f2b'], ['.way.w-full', '#ffdf9a'], ['.visit', '#8a0f2b'],
    ['.menu-head', '#8a0f2b'], ['.drinks', '#ffdf9a'], ['.reserve', '#17452f'], ['.ticket', '#17452f'], ['.foot-in', '#f1efbf']];
  const zones = inks.flatMap(([s, c]) => $$(s).map(el => [el, c]));
  const top = $('.top');

  const journey = $('.journey'), track = $('.track'), stops = $$('.stop'), route = $('.route'), links = $$('.route a');
  const seas = $$('.sea'), tops = [$('.logo'), ...$$('#nav a'), $('.book')];
  const cloth = stops.map(s => { const c = getComputedStyle(s); return [c.backgroundColor, c.color]; });
  const herb = $('.herb'), spread = $$('.spread .plate img');
  let last = 0, span = 0, here = -1, vh = innerHeight, vw = innerWidth;

  const measure = () => {
    vh = innerHeight; vw = document.documentElement.clientWidth;
    if (!journey) return;
    if (wide.matches) {
      span = track.scrollWidth - vw;
      journey.style.height = span + vh + 'px';
    } else { span = 0; journey.style.height = ''; }
  };

  const frame = () => {
    const y = scrollY;
    let ink = null, bar = null, inside = false;
    for (const [el, c] of zones) { const r = el.getBoundingClientRect(); if (r.top <= 44 && r.bottom > 44 && r.width > 0) { ink = c; bar = el; } }

    if (!calm) spread.forEach((im, i) => im.style.setProperty('--r', (i % 2 ? 1 : -1) * y * .045 + 'deg'));

    if (journey) {
      const jr = journey.getBoundingClientRect();
      if (span) {
        const p = Math.min(1, Math.max(0, -jr.top / span));
        track.style.transform = `translate3d(${p * span}px,0,0)`;
        route.style.setProperty('--p', p);
        const mid = Math.min(stops.length - 1, Math.round(p * (stops.length - 1)));
        if (mid !== here) {
          here = mid;
          links.forEach((a, i) => i === mid ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
        }
        // several cloths can be on screen at once, so every label takes the ink of the cloth beneath it
        const edges = stops.map(s => s.getBoundingClientRect().left);
        const at = x => { const i = edges.findIndex(l => l <= x); return cloth[i < 0 ? stops.length - 1 : i]; };
        const under = at(vw / 2);
        route.style.color = under[1];
        [...links, ...seas].forEach(a => { const r = a.getBoundingClientRect(), c = at(r.left + r.width / 2); a.style.setProperty('--c', c[1]); a.style.setProperty('--dot', c[0]); });
        inside = jr.top <= 44 && jr.bottom > 44;
        if (inside) { ink = under[1]; tops.forEach(a => { const r = a.getBoundingClientRect(); a.style.color = at(r.left + r.width / 2)[1]; }); }
      } else if (jr.top <= 44 && jr.bottom > 44) {
        const s = stops.find(s => { const r = s.getBoundingClientRect(); return r.top <= 44 && r.bottom > 44; });
        if (s) ink = getComputedStyle(s).color;
      }
      if (!calm) stops.forEach(s => {
        const r = s.getBoundingClientRect();
        const off = span ? (r.left + r.width / 2 - vw / 2) / vw : (r.top + r.height / 2 - vh / 2) / vh;
        if (Math.abs(off) < 1.6) $('img', s).style.setProperty('--r', off * (span ? 62 : -34) + 'deg');
      });
    }
    if (herb) {
      const r = herb.getBoundingClientRect();
      herb.style.setProperty('--g', calm ? 1 : Math.min(1, Math.max(0, (vh * .85 - r.top) / (r.height * .78))));
    }
    if (window.golparMenu) ink = window.golparMenu() || ink;
    if (ink) top.style.setProperty('--ink', ink);
    if (!inside) tops.forEach(a => { a.style.color = ''; });

    // out of the way while reading, back as soon as you scroll up
    const down = y > last + 2, up = y < last - 2;
    if (inside || y < vh * .4) top.classList.remove('away', 'solid');
    else if (down) top.classList.add('away');
    else if (up) { top.classList.remove('away'); top.classList.add('solid'); }
    if (bar) top.style.setProperty('--bar', getComputedStyle(bar.closest('.foot') || bar).backgroundColor);
    last = y;
  };

  let queued = false;
  const ask = () => { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; frame(); }); } };
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', () => { measure(); ask(); });
  wide.addEventListener('change', () => { if (track) track.style.transform = ''; measure(); ask(); });
  addEventListener('load', () => { measure(); ask(); });

  // route stops scroll to their city, since the table moves sideways while the page scrolls down
  links.forEach(a => a.addEventListener('click', e => {
    if (!span) return;
    e.preventDefault();
    const s = stops[+a.dataset.stop];
    const at = Math.min(span, Math.max(0, stops.slice(0, +a.dataset.stop).reduce((n, x) => n + x.offsetWidth, 0) - (vw - s.offsetWidth) / 2));
    scrollTo({ top: journey.offsetTop + at, behavior: calm ? 'auto' : 'smooth' });
  }));

  // ---- menu page
  const courses = $$('.course');
  if (courses.length) {
    const tone = { 1: ['#dfe6a4', '#17452f'], 2: ['#f7bcae', '#5c0b22'], 3: ['#17452f', '#ffe7a6'], 4: ['#f2ae1c', '#7c0c26'], 5: ['#0e6470', '#fff0c4'], 6: ['#ffd6dc', '#86104a'], 7: ['#8a0f2b', '#ffe0b0'], 8: ['#f6a869', '#33101f'] };
    const box = $('.menu'), plates = $$('.menu-plate img');
    let cur = 0;
    window.golparMenu = () => {
      let best = courses[0], d = 1e9;
      courses.forEach(c => { const r = c.getBoundingClientRect(), m = Math.abs(r.top + r.height / 2 - vh * .5); if (m < d) { d = m; best = c; } });
      const i = +best.dataset.i;
      if (i !== cur) {
        cur = i;
        box.style.setProperty('--mb', tone[i][0]); box.style.setProperty('--mi', tone[i][1]);
        plates.forEach(p => p.classList.toggle('on', +p.dataset.p === i));
      }
      const r = box.getBoundingClientRect();
      if (r.top <= 44 && r.bottom > 44) { top.style.setProperty('--bar', tone[i][0]); return tone[i][1]; }
      return null;
    };
    const note = $('.chip-note'), chips = $$('.chips button');
    chips.forEach(b => b.addEventListener('click', () => {
      b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') !== 'true');
      const off = chips.filter(c => c.getAttribute('aria-pressed') === 'true').map(c => c.dataset.x);
      let n = 0;
      courses.forEach(c => {
        const sw = $('.swap', c), hit = c.dataset.has.split(' ').some(x => off.includes(x));
        if (sw) sw.hidden = !hit;
        if (hit) n++;
      });
      note.textContent = !off.length ? 'چیزی را انتخاب کنید تا جایگزین هر بشقاب را ببینید.' : n ? `برای ${fa(n)} بشقاب جایگزین داریم؛ زیر هر کدام نوشته‌ایم.` : 'هیچ بشقابی لازم نیست عوض شود.';
    }));
  }

  // ---- reservation
  const form = $('.reserve');
  if (form) {
    const PRICE = { full: 2850000, half: 1900000 }, MAX = 6;
    const want = new URLSearchParams(location.search).get('set');
    if (PRICE[want]) $(`input[name=set][value=${want}]`).checked = true;
    const f = o => new Intl.DateTimeFormat('fa-IR-u-ca-persian', o);
    const days = [], d = new Date(); d.setHours(12, 0, 0, 0);
    if (new Date().getHours() >= 18) d.setDate(d.getDate() + 1);
    while (days.length < 10) { if (d.getDay() !== 5) days.push(new Date(d)); d.setDate(d.getDate() + 1); }
    $('.days').innerHTML = days.map((x, i) => `<label><input type="radio" name="day" value="${i}"${i ? '' : ' checked'}><span>${f({ weekday: 'long' }).format(x)}<b>${f({ day: 'numeric' }).format(x)}</b>${f({ month: 'long' }).format(x)}</span></label>`).join('');

    const rows = [$('.top-row'), $('.bot-row')], set = $('.settings');
    let mine = [];
    const mk = i => `<button type="button" class="seat" data-n="${i}" aria-pressed="false">${fa(i)}</button>`;
    rows[0].innerHTML = Array.from({ length: 12 }, (_, i) => mk(i + 1)).join('');
    rows[1].innerHTML = Array.from({ length: 12 }, (_, i) => mk(i + 13)).join('');
    set.innerHTML = Array.from({ length: 24 }, () => '<i></i>').join('');
    const seats = $$('.seat'), places = $$('i', set);

    const night = () => {
      const day = days[+form.day.value];
      let s = day.getDate() * 73 + day.getMonth() * 311 + 7;
      const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
      mine = [];
      const busy = [4, 5].includes(day.getDay()) ? .68 : .4;
      for (let i = 0; i < 24;) { const g = 1 + Math.floor(rnd() * 3), t = rnd() < busy; for (let k = 0; k < g && i < 24; k++, i++) seats[i].disabled = t; }
      paint();
    };
    const chosen = () => form.set.value;
    const paint = () => {
      seats.forEach((b, i) => {
        const n = i + 1, m = mine.includes(n), side = i < 12 ? 'سمت کوچه' : 'سمت حیاط';
        b.setAttribute('aria-pressed', m);
        b.setAttribute('aria-label', `صندلی ${fa(n)}، ${side}${b.disabled ? '، پر' : ''}`);
        places[i].className = b.disabled ? 't' : m ? 'm' : '';
        places[i].style.backgroundImage = m ? `url(img/dish-${(mine.indexOf(n) * 3 + 3) % 8 + 1}.webp)` : '';
      });
      $('.sum-text').textContent = mine.length
        ? `${fa(mine.length)} نفر، ${f({ weekday: 'long', day: 'numeric', month: 'long' }).format(days[+form.day.value])}، ساعت ۱۹. جمع: ${fa(mine.length * PRICE[chosen()])} تومان`
        : 'هنوز صندلی انتخاب نکرده‌اید.';
    };
    const seatErr = $('.seat-err');
    form.addEventListener('click', e => {
      const b = e.target.closest('.seat'); if (!b) return;
      const n = +b.dataset.n; seatErr.textContent = '';
      if (mine.includes(n)) mine = mine.filter(x => x !== n);
      else if (mine.length >= MAX) { seatErr.textContent = 'برای بیشتر از شش نفر به ما ایمیل بزنید تا میز را هماهنگ کنیم.'; return; }
      else mine.push(n);
      paint();
    });
    form.addEventListener('change', e => { if (e.target.name === 'day') night(); if (e.target.name === 'set') paint(); });

    const latin = s => s.replace(/[۰-۹]/g, c => '۰۱۲۳۴۵۶۷۸۹'.indexOf(c)).replace(/[٠-٩]/g, c => '٠١٢٣٤٥٦٧٨٩'.indexOf(c)).replace(/[\s-]/g, '');
    const check = {
      name: v => v.trim().length > 2 ? '' : 'نام خود را بنویسید تا میز را به همان نام نگه داریم.',
      phone: v => /^(\+98|0098|0)?9\d{9}$/.test(latin(v)) ? '' : 'شمارهٔ موبایل باید ۱۱ رقم باشد و با ۰۹ شروع شود.'
    };
    const mark = k => { const m = check[k](form[k].value); $(`#${k}-e`).textContent = m; form[k].setAttribute('aria-invalid', !!m); return !m; };
    Object.keys(check).forEach(k => form[k].addEventListener('input', () => { if (form[k].getAttribute('aria-invalid') === 'true') mark(k); }));

    const ticket = $('.ticket');
    form.addEventListener('submit', e => {
      e.preventDefault();
      const ok = Object.keys(check).map(mark);
      if (!mine.length) { seatErr.textContent = 'اول یک صندلی خالی را از روی میز انتخاب کنید.'; $('.plan').scrollIntoView({ block: 'center' }); return; }
      if (ok.includes(false)) { form[Object.keys(check)[ok.indexOf(false)]].focus(); return; }
      const day = f({ weekday: 'long', day: 'numeric', month: 'long' }).format(days[+form.day.value]);
      $('.t-text').textContent = `${form.name.value.trim()} عزیز، ${day} ساعت ۱۹ منتظر شما هستیم.`;
      const rowsOut = [['صندلی', mine.sort((a, b) => a - b).map(fa).join('، ')], ['سفره', chosen() === 'full' ? 'تمام‌راه، هشت بشقاب' : 'نیم‌راه، پنج بشقاب'], ['جمع', fa(mine.length * PRICE[chosen()]) + ' تومان']];
      if (form.note.value.trim()) rowsOut.push(['نمی‌خورید', form.note.value.trim()]);
      const dl = $('.t-dl'); dl.replaceChildren();
      rowsOut.forEach(([a, b]) => { const dt = document.createElement('dt'), dd = document.createElement('dd'); dt.textContent = a; dd.textContent = b; dl.append(dt, dd); });
      form.hidden = true; ticket.hidden = false; scrollTo(0, 0); ticket.focus(); ask();
    });
    $('.t-again').addEventListener('click', () => { ticket.hidden = true; form.hidden = false; scrollTo(0, 0); ask(); });
    night();
  }

  measure(); frame();
})();
