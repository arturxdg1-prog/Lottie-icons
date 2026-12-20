(() => {
const Q = new URLSearchParams(location.search);
const LANG = Q.get('lang') || 'en', VW = +(Q.get('w') || 1920), VH = +(Q.get('h') || 1080);
document.documentElement.style.setProperty('--vw', VW + 'px'); document.documentElement.style.setProperty('--vh', VH + 'px');
const TX = {
  en: { title: 'Animated 2.5D icons', subtitle: 'Lottie \u00b7 50 icons \u00b7 60 fps \u00b7 1.2 s play', buttons: 'Buttons', download: 'Download', share: 'Share', edit: 'Edit', delete: 'Delete',
    pay: 'Confirm payment', signin: 'Sign in with phone number', settings: 'Settings', ver: 'Verification', ver2: 'Profile verified', notif: 'Notifications', notif2: 'Push and SMS for every payment',
    lang: 'Language', lang2: 'English', sup: 'Support', sup2: 'Chat reply within 5 minutes', nav: 'Search and navigation', t1: 'Home', t2: 'Analytics', t3: 'Favorites', t4: 'Saved', t5: 'Settings',
    toasts: 'Notifications', o1: 'File saved', o12: 'December statement, 2.4 MB', o2: 'Uploading', o22: 'About 12 seconds left', o3: 'Payment not sent', o32: 'Check your connection and try again',
    o4: 'Limit updated', o42: 'The new limit applies from tomorrow', ph: 'Search payments', typed: 'Coffee' },
  ru: { title: '\u0410\u043d\u0438\u043c\u0438\u0440\u043e\u0432\u0430\u043d\u043d\u044b\u0435 2.5D-\u0438\u043a\u043e\u043d\u043a\u0438', subtitle: 'Lottie \u00b7 50 \u0438\u043a\u043e\u043d\u043e\u043a \u00b7 60 fps \u00b7 1,2 \u0441', buttons: '\u041a\u043d\u043e\u043f\u043a\u0438', download: '\u0421\u043a\u0430\u0447\u0430\u0442\u044c', share: '\u041f\u043e\u0434\u0435\u043b\u0438\u0442\u044c\u0441\u044f', edit: '\u0418\u0437\u043c\u0435\u043d\u0438\u0442\u044c', delete: '\u0423\u0434\u0430\u043b\u0438\u0442\u044c',
    pay: '\u041f\u043e\u0434\u0442\u0432\u0435\u0440\u0434\u0438\u0442\u044c \u043e\u043f\u043b\u0430\u0442\u0443', signin: '\u0412\u043e\u0439\u0442\u0438 \u043f\u043e \u043d\u043e\u043c\u0435\u0440\u0443 \u0442\u0435\u043b\u0435\u0444\u043e\u043d\u0430', settings: '\u041d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0438', ver: '\u0412\u0435\u0440\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u044f', ver2: '\u041f\u0440\u043e\u0444\u0438\u043b\u044c \u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0451\u043d', notif: '\u0423\u0432\u0435\u0434\u043e\u043c\u043b\u0435\u043d\u0438\u044f', notif2: 'Push \u0438 SMS \u043e \u043a\u0430\u0436\u0434\u043e\u0439 \u043e\u043f\u0435\u0440\u0430\u0446\u0438\u0438',
    lang: '\u042f\u0437\u044b\u043a', lang2: '\u0420\u0443\u0441\u0441\u043a\u0438\u0439', sup: '\u041f\u043e\u0434\u0434\u0435\u0440\u0436\u043a\u0430', sup2: '\u041e\u0442\u0432\u0435\u0442 \u0432 \u0447\u0430\u0442\u0435 \u0437\u0430 5 \u043c\u0438\u043d\u0443\u0442', nav: '\u041f\u043e\u0438\u0441\u043a \u0438 \u043d\u0430\u0432\u0438\u0433\u0430\u0446\u0438\u044f', t1: '\u0413\u043b\u0430\u0432\u043d\u0430\u044f', t2: '\u0410\u043d\u0430\u043b\u0438\u0442\u0438\u043a\u0430', t3: '\u0418\u0437\u0431\u0440\u0430\u043d\u043d\u043e\u0435', t4: '\u0421\u043e\u0445\u0440\u0430\u043d\u0451\u043d\u043d\u043e\u0435', t5: '\u041d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0438',
    toasts: '\u0423\u0432\u0435\u0434\u043e\u043c\u043b\u0435\u043d\u0438\u044f', o1: '\u0424\u0430\u0439\u043b \u0441\u043e\u0445\u0440\u0430\u043d\u0451\u043d', o12: '\u0412\u044b\u043f\u0438\u0441\u043a\u0430 \u0437\u0430 \u0434\u0435\u043a\u0430\u0431\u0440\u044c, 2,4 \u041c\u0411', o2: '\u0417\u0430\u0433\u0440\u0443\u0437\u043a\u0430', o22: '\u041e\u0441\u0442\u0430\u043b\u043e\u0441\u044c \u043e\u043a\u043e\u043b\u043e 12 \u0441\u0435\u043a\u0443\u043d\u0434', o3: '\u041f\u043b\u0430\u0442\u0451\u0436 \u043d\u0435 \u043e\u0442\u043f\u0440\u0430\u0432\u043b\u0435\u043d', o32: '\u041f\u0440\u043e\u0432\u0435\u0440\u044c\u0442\u0435 \u043f\u043e\u0434\u043a\u043b\u044e\u0447\u0435\u043d\u0438\u0435 \u0438 \u043f\u043e\u0432\u0442\u043e\u0440\u0438\u0442\u0435',
    o4: '\u041b\u0438\u043c\u0438\u0442 \u043e\u0431\u043d\u043e\u0432\u043b\u0451\u043d', o42: '\u041d\u043e\u0432\u044b\u0439 \u043b\u0438\u043c\u0438\u0442 \u0434\u0435\u0439\u0441\u0442\u0432\u0443\u0435\u0442 \u0441 \u0437\u0430\u0432\u0442\u0440\u0430\u0448\u043d\u0435\u0433\u043e \u0434\u043d\u044f', ph: '\u041f\u043e\u0438\u0441\u043a \u043f\u043e \u043e\u043f\u0435\u0440\u0430\u0446\u0438\u044f\u043c', typed: '\u041a\u043e\u0444\u0435' }
}[LANG];
for (const el of document.querySelectorAll('[data-t]')) el.textContent = TX[el.dataset.t];

// ---------- easing ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ioQuint = x => x < .5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2;
const ioSine = x => -(Math.cos(Math.PI * x) - 1) / 2;
const oQuint = x => 1 - (1 - x) ** 5;
const oBack = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2; };
const oQuad = x => 1 - (1 - x) ** 2;

// ---------- schedule ----------
const world = document.getElementById('world');
const $ = s => document.querySelector(s);
const plays = new Map();            // element -> [t0, ...] icon plays
const presses = new Map();          // element -> [t0, ...]
const play = (el, t) => { if (!plays.has(el)) plays.set(el, []); plays.get(el).push(t); };
const press = (el, t) => { if (!presses.has(el)) presses.set(el, []); presses.get(el).push(t); play(el, t + 0.02); };
press($('#b-dl'), 0.35);
['#i1', '#i2', '#i3', '#i4', '#i5'].forEach((s, k) => press($(s), 2.85 + 0.13 * k));
const search = $('#search'); play(search, 5.05);
const tabs = [...document.querySelectorAll('.tab')];
const TABS = [[0, 0], [5.95, 1], [6.45, 2], [6.95, 3], [7.45, 4], [7.95, 0]];
TABS.slice(1).forEach(([t, i]) => play(tabs[i], t));
const toasts = [...document.querySelectorAll('.toast')];
const TOAST_T = [9.15, 9.4, 9.65, 9.9];
toasts.forEach((el, k) => play(el, TOAST_T[k] + 0.08));
const rows = ['#r1', '#r2', '#r3', '#r4'].map($);
const ROW_T = [11.95, 12.25, 12.55, 12.85];
rows.forEach((el, k) => play(el, ROW_T[k]));
const all = [...document.querySelectorAll('[data-icon]')];
all.forEach((el, k) => play(el, 14.25 + 0.045 * k));
press($('#b-pay'), 14.75); press($('#b-dl'), 14.3);
const END = 17.2;

// ---------- lottie ----------
const anims = new Map();
let pending = 0;
for (const el of all) {
  pending++;
  fetch('../page50/icons/' + el.dataset.icon + '.json').then(r => r.json()).then(d => {
    const a = lottie.loadAnimation({ container: el.querySelector('.ic'), renderer: 'svg', loop: false, autoplay: false, animationData: d });
    a.addEventListener('DOMLoaded', () => { if (--pending === 0) { measure(); window.ready = true; } });
    anims.set(el, a);
  });
}

// ---------- camera ----------
let R = {};
function measure() {
  world.style.transform = 'none';
  const w0 = world.getBoundingClientRect();
  const r = el => { const b = el.getBoundingClientRect(); return { x: b.left - w0.left, y: b.top - w0.top, w: b.width, h: b.height }; };
  const i1 = r($('#i1')), i5 = r($('#i5'));
  const bd = r($('#b-dl')), be = r($('#b-edit'));
  R = { '#row1': { x: bd.x, y: bd.y, w: be.x + be.w - bd.x, h: bd.h }, '#b-dl': bd, '#row2': r($('#row2')), '#icons': { x: i1.x, y: i1.y, w: i5.x + i5.w - i1.x, h: i1.h }, '#c-nav': r($('#c-nav')), '#c-btn': r($('#c-btn')), '#c-toast': r($('#c-toast')), '#c-list': r($('#c-list')), col1: (() => { const a = r($('#c-btn')), c = r($('#c-list')); return { x: a.x, y: a.y, w: a.w, h: c.y + c.h - a.y }; })(), world: { x: 0, y: 0, w: w0.width, h: w0.height } };
  R.tabX = tabs.map(t => ({ x: t.offsetLeft, w: t.offsetWidth }));
}
const P = VW < VH;   // portrait: frames are width-limited, so pads are tighter
const ALL = ['c-btn', 'c-list', 'c-nav', 'c-toast'];
// [time, target, pad, zoom multiplier, easing to the next key, cards in focus]
const KF = [
  [0.0, P ? 'col1' : '#c-btn', P ? 0.02 : 0.06, 1.0, 'drift', P ? ['c-btn', 'c-list'] : ['c-btn']],
  [2.0, P ? 'col1' : '#c-btn', P ? 0.02 : 0.06, 1.06, 'move', P ? ['c-btn', 'c-list'] : ['c-btn']],
  [2.7, P ? '#row2' : '#icons', P ? 0.05 : 0.22, 1.0, 'drift', ['c-btn']], [4.25, P ? '#row2' : '#icons', P ? 0.05 : 0.22, P ? 1.04 : 0.94, 'move', ['c-btn']],
  [4.95, '#c-nav', P ? 0.03 : 0.09, 1.0, 'drift', ['c-nav']], [8.45, '#c-nav', P ? 0.03 : 0.09, 1.05, 'move', ['c-nav']],
  [9.1, '#c-toast', P ? 0.03 : 0.09, 1.0, 'drift', ['c-toast']], [11.15, '#c-toast', P ? 0.03 : 0.09, 1.05, 'move', ['c-toast']],
  [11.85, '#c-list', P ? 0.03 : 0.09, 1.0, 'drift', ['c-list']], [13.4, '#c-list', P ? 0.03 : 0.09, 1.04, 'move', ['c-list']],
  [14.25, 'world', P ? 0.03 : 0.05, 1.0, 'drift', ALL], [END, 'world', P ? 0.03 : 0.05, 1.03, null, ALL]];
const DIM = 0.16;
function cam(k) {
  const [, sel, pad, mul] = KF[k], r = R[sel];
  const z = Math.min(VW / (r.w * (1 + 2 * pad)), VH / (r.h * (1 + 2 * pad))) * mul;
  return { cx: r.x + r.w / 2, cy: r.y + r.h / 2, z };
}
function camera(t) {
  let k = 0; while (k < KF.length - 2 && t >= KF[k + 1][0]) k++;
  const a = cam(k), b = cam(k + 1);
  const x = clamp((t - KF[k][0]) / (KF[k + 1][0] - KF[k][0]));
  const e = KF[k][4] === 'move' ? ioQuint(x) : ioSine(x);
  const z = Math.exp(Math.log(a.z) + (Math.log(b.z) - Math.log(a.z)) * e);
  // keep the zoom path and the pan path consistent: pan in screen space
  const cx = a.cx + (b.cx - a.cx) * e, cy = a.cy + (b.cy - a.cy) * e;
  world.style.transform = `translate(${VW / 2 - cx * z}px, ${VH / 2 - cy * z}px) scale(${z})`;
  // cards outside the shot step back, so slices at the frame edges don't compete
  for (const id of ALL) {
    const fa = KF[k][5].includes(id) ? 1 : DIM, fb = KF[k + 1][5].includes(id) ? 1 : DIM;
    document.getElementById(id).style.opacity = fa + (fb - fa) * e;
  }
}

// ---------- render ----------
const last = (arr, t) => { let p = null; for (const v of arr || []) if (v <= t) p = v; return p; };
window.render = (t) => {
  camera(t);
  const hx = oQuint(clamp((t - 14.45) / 0.7));
  const head = document.getElementById('head'); head.style.opacity = hx; head.style.transform = `translateY(${(1 - hx) * 14}px)`;
  for (const [el, arr] of presses) {
    const p = last(arr, t); let s = 1;
    if (p !== null) { const d = t - p; if (d < 0.09) s = 1 - 0.06 * oQuad(d / 0.09); else if (d < 0.55) s = 0.94 + 0.06 * oBack((d - 0.09) / 0.46); }
    el.style.transform = `scale(${s})`;
  }
  // search: focus, typing, caret
  const focused = t >= 5.0 && t < 8.7;
  search.classList.toggle('focus', focused);
  const n = clamp(Math.floor((t - 5.3) / 0.085), 0, TX.typed.length);
  const caret = focused && (Math.floor((t - 5.0) / 0.5) % 2 === 0 || (t > 5.3 && n < TX.typed.length));
  $('#stxt').innerHTML = (n ? TX.typed.slice(0, n) : (focused ? '' : `<span class="ph">${TX.ph}</span>`)) + (caret ? '<span class="caret"></span>' : '') + (n === 0 && focused ? `<span class="ph">${TX.ph}</span>` : '');
  // tabs
  let cur = 0, prev = 0, tc = -1;
  for (const [tt, i] of TABS) if (tt <= t) { prev = cur; cur = i; tc = tt; }
  const m = tc < 0 ? 1 : oQuint(clamp((t - tc) / 0.38));
  const A = R.tabX[prev], B = R.tabX[cur];
  const hl = $('#hl'); hl.style.left = (A.x + (B.x - A.x) * m) + 'px'; hl.style.width = (A.w + (B.w - A.w) * m) + 'px';
  tabs.forEach((el, i) => el.classList.toggle('on', i === cur));
  // toasts
  toasts.forEach((el, k) => {
    // each toast is always there; at its moment it bumps forward and its edge lights up
    const d = t - TOAST_T[k];
    let s = 1, g = 0;
    if (d >= 0 && d < 0.7) { s = d < 0.12 ? 1 + 0.035 * oQuad(d / 0.12) : 1.035 - 0.035 * oBack((d - 0.12) / 0.58); g = 1 - ioSine(clamp(d / 0.7)); }
    el.style.transform = `scale(${s})`;
    el.style.borderColor = `rgba(255,90,10,${0.9 * g})`;
    el.style.boxShadow = g > 0 ? `0 0 0 1px rgba(255,90,10,${0.35 * g}), 0 10px 30px rgba(255,90,10,${0.12 * g})` : 'none';
  });
  // list rows
  rows.forEach((el, k) => {
    const d = t - ROW_T[k];
    const a = d < 0 ? 0 : d < 0.15 ? d / 0.15 : d < 0.55 ? 1 : d < 0.85 ? 1 - (d - 0.55) / 0.3 : 0;
    el.style.background = `rgba(255,255,255,${0.045 * ioSine(clamp(a))})`;
  });
  // icons
  for (const [el, a] of anims) {
    const p = last(plays.get(el), t);
    a.goToAndStop(p === null ? 0 : clamp((t - p) * 60, 0, 72), true);
  }
};
window.END = END;
})();
