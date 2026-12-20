(() => {
const Q = new URLSearchParams(location.search);
const LANG = Q.get('lang') || 'en', VW = +(Q.get('w') || 1920), VH = +(Q.get('h') || 1080);
const P = VW < VH, COLS = P ? 6 : 10, DIM = 0.1;
document.documentElement.style.setProperty('--vw', VW + 'px'); document.documentElement.style.setProperty('--vh', VH + 'px');
const NAMES = ["activity","activity-heart","anchor","archive","at-sign","bookmark-add","bookmark-check","check","check-circle","check-verified-01","cloud-blank-01","copy-01","dots-horizontal","download-01","download-cloud-02","edit-01","edit-05","eye","filter-funnel-01","heart","heart-circle","hearts","help-circle","home-01","home-smile","info-circle","life-buoy-01","link-01","link-broken-01","loading-02","log-in-01","log-out-01","menu-01","minus-circle","pin-01","plus-circle","save-01","search-lg","settings-01","share-01","share-07","speedometer-03","target-05","tool-01","translate-01","trash-01","upload-cloud-01","x-circle","zap","zap-circle"];
document.getElementById('h1').textContent = LANG === 'ru' ? '50 \u0430\u043d\u0438\u043c\u0438\u0440\u043e\u0432\u0430\u043d\u043d\u044b\u0445 2.5D-\u0438\u043a\u043e\u043d\u043e\u043a' : '50 animated 2.5D icons';
document.getElementById('h2').textContent = LANG === 'ru' ? 'Lottie \u00b7 60 fps \u00b7 1,2 \u0441' : 'Lottie \u00b7 60 fps \u00b7 1.2 s play';
const grid = document.getElementById('grid');
grid.style.width = (COLS * 152 + (COLS - 1) * 12) + 'px';
const tiles = NAMES.map((n, k) => {
  const t = document.createElement('div'); t.className = 'tile';
  const ic = document.createElement('div'); ic.className = 'ic';
  const lab = document.createElement('span'); lab.textContent = n;
  t.append(ic, lab); grid.append(t);
  return { n, el: t, ic, r: Math.floor(k / COLS), plays: [] };
});
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ioQuint = x => x < .5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2;
const ioSine = x => -(Math.cos(Math.PI * x) - 1) / 2;
const oQuint = x => 1 - (1 - x) ** 5;
const world = document.getElementById('world'), vigl = document.getElementById('vigl');
let SEG = [];
function measure() {
  world.style.transform = 'none';
  const w0 = world.getBoundingClientRect();
  for (const t of tiles) { const b = t.el.getBoundingClientRect(); t.x = b.left - w0.left + b.width / 2; t.y = b.top - w0.top + b.height / 2; }
  const sx_ = tiles[1].x - tiles[0].x, sy_ = tiles[COLS].y - tiles[0].y, step = sx_;
  const at = (c, r, z) => ({ cx: tiles[0].x + c * sx_, cy: tiles[0].y + r * sy_, z });
  // wide shot framed on what is drawn: the title's top and the tiles' outer edges
  const rs = tiles.map(t => t.el.getBoundingClientRect()), hb = document.getElementById('head').getBoundingClientRect();
  const bx0 = Math.min(...rs.map(b => b.left)) - w0.left, bx1 = Math.max(...rs.map(b => b.right)) - w0.left;
  const by0 = hb.top - w0.top, by1 = Math.max(...rs.map(b => b.bottom)) - w0.top;
  const zW = Math.min(VW / ((bx1 - bx0) * 1.12), VH / ((by1 - by0) * 1.17));
  const wide = { cx: (bx0 + bx1) / 2, cy: (by0 + by1) / 2, z: zW };
  const S = (a, b, from, to, kind, focus) => ({ a, b, from, to, kind, focus });
  const L = [];
  const pan = (d, from, to, focus) => { const a = L.length ? L[L.length - 1].b : 0; L.push(S(a, a + d, from, to, 'pan', focus)); };
  const go = (d, to, kind, focus) => { const p = L[L.length - 1]; L.push(S(p.b, p.b + d, p.to, to, kind, focus)); };
  if (!P) { // 10 x 5: snake across the rows, the middle row alone and closer
    const zc = VW / (4.6 * step), zm = zc * 1.25, hc = 2.3, hm = 2.3 / 1.25, e = 0.46;
    pan(4.0, at(hc - e, 0.5, zc), at(9 + e - hc, 0.5, zc * 1.02), [0, 1]);
    go(1.1, at(9 + e - hm, 2, zm), 'move', [2]);
    pan(4.2, at(9 + e - hm, 2, zm), at(hm - e, 2, zm * 1.02), [2]);
    go(1.1, at(hc - e, 3.5, zc), 'move', [3, 4]);
    pan(4.0, at(hc - e, 3.5, zc), at(9 + e - hc, 3.5, zc * 1.02), [3, 4]);
  } else { // 6 x 9: three bands of three rows
    const zc = VW / (3.1 * step), h = 1.55, e = 0.46, last = COLS - 1;
    pan(3.2, at(h - e, 1, zc), at(last + e - h, 1, zc * 1.02), [0, 1, 2]);
    go(1.1, at(last + e - h, 4, zc), 'move', [3, 4, 5]);
    pan(3.2, at(last + e - h, 4, zc), at(h - e, 4, zc * 1.02), [3, 4, 5]);
    go(1.1, at(h - e, 7, zc), 'move', [6, 7, 8]);
    pan(3.2, at(h - e, 7, zc), at(last + e - h, 7, zc * 1.02), [6, 7, 8]);
  }
  go(1.1, wide, 'pull', null);
  go(3.8, { ...wide, z: wide.z * 1.03 }, 'hold', null);
  SEG = L;
  window.END = SEG[SEG.length - 1].b;
  // each icon plays once while its band is in focus, as it comes into the middle of the frame
  const events = [];
  for (const s of SEG) {
    if (!s.focus) continue;
    const dir = Math.sign(s.to.cx - s.from.cx) || 1;
    for (let t = s.a; t <= s.b; t += 1 / 60) {
      const cam = camAt(t), fresh = [];
      for (const ti of tiles) {
        if (ti.played || !s.focus.includes(ti.r)) continue;
        const sx = (ti.x - cam.cx) * cam.z + VW / 2, sy = (ti.y - cam.cy) * cam.z + VH / 2;
        if (sx > 0.06 * VW && sx < 0.94 * VW && sy > 0.06 * VH && sy < 0.94 * VH) fresh.push([ti, sx]);
      }
      fresh.sort((p, q) => p[0].r - q[0].r || (p[1] - q[1]) * dir).forEach(([ti], k) => { ti.played = true; const t0 = t + 0.1 + 0.1 * k; ti.plays.push(t0); events.push(t0); });
    }
  }
  const hold = SEG[SEG.length - 1];
  const waveT = hold.a + 0.15;
  const x0 = Math.min(...tiles.map(t => t.x));
  for (const ti of tiles) ti.plays.push(waveT + 0.045 * (Math.round((ti.x - x0) / sx_) + ti.r));
  window.EVENTS = events.sort((p, q) => p - q); window.WAVE = waveT;
  window.MISSED = tiles.filter(t => !t.played).map(t => t.n);
}
function segAt(t) { const i = SEG.findIndex(s => t >= s.a && t < s.b); return i < 0 ? SEG.length - 1 : i; }
function prog(s, t) {
  const x = clamp((t - s.a) / (s.b - s.a));
  return s.kind === 'pull' ? ioQuint(x) : ioSine(x);
}
function camAt(t) {
  const s = SEG[segAt(t)], e = prog(s, t);
  let lz = Math.log(s.from.z) + (Math.log(s.to.z) - Math.log(s.from.z)) * e;
  if (s.kind === 'move') lz -= 0.14 * Math.sin(Math.PI * e); // breathe out between bands
  return { cx: s.from.cx + (s.to.cx - s.from.cx) * e, cy: s.from.cy + (s.to.cy - s.from.cy) * e, z: Math.exp(lz) };
}
const lit = (focus, r) => !focus || focus.includes(r) ? 1 : DIM;
// leaving tiles fade in the first 40% of a move, arriving ones in the last half, so nothing sits half-lit
const fadeW = (from, to, e) => to < from ? clamp(e / 0.45) : clamp((e - 0.45) / 0.55);
const anims = new Map();
let pending = tiles.length;
for (const ti of tiles) fetch('../page50/icons/' + ti.n + '.json').then(r => r.json()).then(d => {
  const a = lottie.loadAnimation({ container: ti.ic, renderer: 'svg', loop: false, autoplay: false, animationData: d });
  a.addEventListener('DOMLoaded', () => { if (--pending === 0) document.fonts.ready.then(() => { measure(); window.ready = true; }); });
  anims.set(ti, a);
});
const head = document.getElementById('head');
window.render = (t) => {
  const c = camAt(t), i = segAt(t), s = SEG[i], prev = SEG[Math.max(0, i - 1)], e = prog(s, t);
  world.style.transform = `translate(${VW / 2 - c.cx * c.z}px, ${VH / 2 - c.cy * c.z}px) scale(${c.z})`;
  const blend = s.kind === 'move' || s.kind === 'pull';
  for (const ti of tiles) {
    const o0 = lit(prev.focus, ti.r), o1 = lit(s.focus, ti.r);
    const o = blend ? o0 + (o1 - o0) * fadeW(o0, o1, e) : o1;
    ti.el.style.opacity = o.toFixed(3);
    const sat = 0.12 + 0.88 * ((o - DIM) / (1 - DIM)) ** 2; // dimmed orange turns grey, not brown
    ti.el.style.filter = sat < 0.995 ? `saturate(${sat.toFixed(3)})` : '';
  }
  const hold = SEG[SEG.length - 1], pull = SEG[SEG.length - 2];
  vigl.style.opacity = (1 - 0.65 * ioSine(clamp((t - pull.a) / (pull.b - pull.a)))).toFixed(3);
  const hx = oQuint(clamp((t - (hold.a - 0.35)) / 0.7));
  head.style.opacity = hx; head.style.transform = `translateY(${(1 - hx) * 14}px)`;
  for (const [ti, a] of anims) {
    let p = null; for (const v of ti.plays) if (v <= t) p = v;
    a.goToAndStop(p === null ? 0 : clamp((t - p) * 60, 0, 72), true);
  }
};
})();
