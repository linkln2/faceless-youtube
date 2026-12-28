/* Cruise-map overrides for TripTrail (Fangyuan025/triptrail, MIT).
   Loaded AFTER the unmodified triptrail/app.js; replaces/wraps a few of its globals:
     seaRoute      -> curated per-leg "via" waypoints, centripetal Catmull-Rom (matches tools/route_check.py)
     decimate      -> keeps the full route geometry (no corner cutting in narrow straits)
     buildTimeline -> intro, port holds, gentler arrivals, final overview
     paintFrame    -> ship always visible, smooth heading between legs, Gaussian-smoothed camera
     drawScene     -> larger top-down ship, light port labels with flags, ship name + km counter, flag rail
     mapFrameSettled -> waits for every tile (counts timeouts for QC)
   Automation: poc.html?it=<itinerary>[&stops=0-2][&out=name] renders and POSTs the MP4 to serve.py. */
'use strict';

const qs = new URLSearchParams(location.search);
const POC = { it: null, legVia: [], labelT: {}, cumKm: [], tileTimeouts: 0, frames: 0, camSigmaMs: 260 };
const FONT = '-apple-system, "SF Pro Display", "Helvetica Neue", system-ui, sans-serif';

/* ---------------- ship artwork (original vector, bow = north) ---------------- */
const HULL = 'M12 0.6 C14.9 3.4 15.7 6.6 15.7 9.2 L15.7 21.6 C15.7 22.7 14.8 23.4 13.7 23.4 L10.3 23.4 C9.2 23.4 8.3 22.7 8.3 21.6 L8.3 9.2 C8.3 6.6 9.1 3.4 12 0.6 Z';
function shipSVG(px) {
  const boats = [], decks = [];
  for (let y = 8.2; y < 20; y += 1.6) boats.push(`<rect x="8.05" y="${y}" width="0.75" height="1.15" rx="0.3" fill="#f08a1c"/><rect x="15.2" y="${y}" width="0.75" height="1.15" rx="0.3" fill="#f08a1c"/>`);
  for (let y = 9.4; y < 20.5; y += 1.25) decks.push(`<path d="M9.7 ${y} H14.3" stroke="#c3ccd6" stroke-width="0.18"/>`);
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="${px}" height="${px}">
    <path d="${HULL}" fill="#f7f9fb" stroke="#9aa7b4" stroke-width="0.35"/>
    <path d="M12 2.2 C13.6 4 14.2 5.6 14.3 6.9 L9.7 6.9 C9.8 5.6 10.4 4 12 2.2 Z" fill="#dfe5eb"/>
    <rect x="9.4" y="6.6" width="5.2" height="15.2" rx="1.3" fill="#ffffff" stroke="#b4bfcb" stroke-width="0.25"/>
    ${decks.join('')}
    <rect x="9.1" y="6.3" width="5.8" height="1.25" rx="0.4" fill="#253444"/>
    <rect x="10.75" y="11.2" width="2.5" height="2.9" rx="0.6" fill="#3fb9ea"/>
    <rect x="10.9" y="15.4" width="2.2" height="1.6" rx="0.5" fill="#3fb9ea"/>
    <rect x="11.0" y="18.0" width="2.0" height="2.6" rx="0.9" fill="#1c2631"/>
    <rect x="11.3" y="18.4" width="1.4" height="0.6" rx="0.3" fill="#c8202a"/>
    ${boats.join('')}
  </svg>`;
}
function svgImg(svg) { const i = new Image(); i.src = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(svg))); return i; }
const silhouette = (color) => svgImg(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="256" height="256"><path d="${HULL}" fill="${color}"/></svg>`);
function maskImage(img, color) {
  const c = document.createElement('canvas'); c.width = img.naturalWidth; c.height = img.naturalHeight;
  const x = c.getContext('2d'); x.drawImage(img, 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = color; x.fillRect(0, 0, c.width, c.height);
  return c;
}
const SHIP = { img: svgImg(shipSVG(256)), shade: silhouette('#000000'), rim: silhouette('#1d2a38') };
async function loadCustomShip(url) {
  const img = new Image();
  await new Promise((res, rej) => { img.onload = res; img.onerror = rej; img.src = url; });
  const side = Math.max(img.naturalWidth, img.naturalHeight);
  const c = document.createElement('canvas'); c.width = c.height = side;
  c.getContext('2d').drawImage(img, (side - img.naturalWidth) / 2, (side - img.naturalHeight) / 2);
  SHIP.img = c; SHIP.shade = maskImage(c, '#000000'); SHIP.rim = maskImage(c, '#1d2a38');
}
ICONS.ship = `<path d="${HULL}" fill="currentColor"/>`;
MODES.ship = { label: 'Cruise ship', dashed: false, route: 'sea', bend: 0.1, directional: true };

/* ---------------- flags (drawn from official proportions; no external artwork) ---------------- */
function flagCanvas(code, w) {
  const h = Math.round(w * 2 / 3), c = document.createElement('canvas'); c.width = w; c.height = h;
  const x = c.getContext('2d'); x.fillStyle = '#ffffff'; x.fillRect(0, 0, w, h);
  if (code === 'JP') {
    x.fillStyle = '#bc002d'; x.beginPath(); x.arc(w / 2, h / 2, h * 0.3, 0, Math.PI * 2); x.fill();
  } else if (code === 'KR') {
    const R = h / 4, ang = Math.atan2(h, w);
    x.save(); x.translate(w / 2, h / 2); x.rotate(ang);
    x.fillStyle = '#003478'; x.beginPath(); x.arc(0, 0, R, 0, Math.PI * 2); x.fill();
    x.fillStyle = '#c60c30'; x.beginPath(); x.arc(0, 0, R, Math.PI, Math.PI * 2); x.fill();
    x.beginPath(); x.arc(-R / 2, 0, R / 2, 0, Math.PI * 2); x.fill();
    x.fillStyle = '#003478'; x.beginPath(); x.arc(R / 2, 0, R / 2, 0, Math.PI * 2); x.fill();
    x.restore();
    // trigrams: bar length R, thickness R/6, gap R/12, centre 1.833R from the middle
    const L = R, b = R / 6, g = R / 12, d = 1.5 * R + (3 * b + 2 * g) / 2;
    const tri = [[-w, -h, [1, 1, 1]], [w, h, [0, 0, 0]], [w, -h, [0, 1, 0]], [-w, h, [1, 0, 1]]]; // geon, gon, gam, ri
    x.fillStyle = '#000000';
    for (const [dx, dy, bars] of tri) {
      const a = Math.atan2(dy, dx);
      x.save(); x.translate(w / 2 + Math.cos(a) * d, h / 2 + Math.sin(a) * d); x.rotate(a + Math.PI / 2);
      bars.forEach((solid, k) => {
        const yy = (k - 1) * (b + g) - b / 2;
        if (solid) x.fillRect(-L / 2, yy, L, b);
        else { x.fillRect(-L / 2, yy, (L - g) / 2, b); x.fillRect(g / 2, yy, (L - g) / 2, b); }
      });
      x.restore();
    }
  }
  return c;
}
const FLAGS = {};
const flag = (code, w) => FLAGS[code + w] || (FLAGS[code + w] = flagCanvas(code, w));

/* ---------------- curated sea routing ---------------- */
// Centripetal Catmull-Rom (alpha 0.5). Must match catmull() in tools/route_check.py.
function catmullRom(pts, per = 2.5) {
  if (pts.length < 3) return pts;
  const n = pts.length;
  const P = [[2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1]], ...pts, [2 * pts[n - 1][0] - pts[n - 2][0], 2 * pts[n - 1][1] - pts[n - 2][1]]];
  const knot = (a, b) => { const k = Math.cos((a[1] + b[1]) / 2 * Math.PI / 180); return Math.max(Math.pow(Math.hypot((b[0] - a[0]) * k, b[1] - a[1]), 0.5), 1e-6); };
  const lerp = (a, b, ta, tb, t) => { const f = (t - ta) / (tb - ta); return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; };
  const out = [];
  for (let i = 1; i < P.length - 2; i++) {
    const [p0, p1, p2, p3] = [P[i - 1], P[i], P[i + 1], P[i + 2]];
    const t0 = 0, t1 = t0 + knot(p0, p1), t2 = t1 + knot(p1, p2), t3 = t2 + knot(p2, p3);
    const m = Math.max(2, Math.ceil(haversine(p1, p2) / per));
    for (let k = 0; k < m; k++) {
      const t = t1 + (t2 - t1) * k / m;
      const A1 = lerp(p0, p1, t0, t1, t), A2 = lerp(p1, p2, t1, t2, t), A3 = lerp(p2, p3, t2, t3, t);
      out.push(lerp(lerp(A1, A2, t0, t2, t), lerp(A2, A3, t1, t3, t), t1, t2, t));
    }
  }
  out.push(pts[n - 1]);
  return out;
}
const _seaRoute = seaRoute;
seaRoute = async function (A, B) {
  const near = (p, q) => Math.abs(p[0] - q[0]) < 1e-4 && Math.abs(p[1] - q[1]) < 1e-4;
  const hit = POC.legVia.find(l => near(l.a, A) && near(l.b, B));
  if (hit && hit.via && hit.via.length) return catmullRom([A, ...hit.via, B]);
  report('warn: no curated via for a leg, using SeaRoute network (may cross land)');
  return _seaRoute(A, B);
};
const _decimate = decimate;
decimate = (coords, max) => (POC.it && coords.length <= 20000 ? coords : _decimate(coords, max));

/* ---------------- timeline ---------------- */
const shortest = (a, b) => ((b - a + 540) % 360) - 180;
function legBearing(frac0, frac1) { return bearingDeg(trailPointAt(frac0), trailPointAt(frac1)); }
// route tangent at a trail fraction, measured over +-4 km of the current leg
function headingAt(i, frac) {
  const l = anim.legs[i], d = (l.pf1 - l.pf0) / Math.max(l.dist, 1e-6) * 4;
  const a = clamp(frac - d, l.pf0, l.pf1), b = clamp(frac + d, l.pf0, l.pf1);
  return b - a < 1e-9 ? 0 : bearingDeg(trailPointAt(a), trailPointAt(b));
}

buildTimeline = function () {
  const p = settings.pace, ov = overviewCam(), legs = anim.legs;
  const segs = []; let t = 0;
  const add = (type, dur, data) => { segs.push({ type, start: t, end: t + dur, ...data }); t += dur; };
  // per-leg geometry for headings and the km counter
  POC.cumKm = []; let acc = 0;
  legs.forEach((leg, i) => {
    POC.cumKm.push(acc); acc += leg.dist;
    const span = leg.pf1 - leg.pf0, e = Math.max(span * 0.02, 1e-4);
    leg.h0 = legBearing(leg.pf0, Math.min(leg.pf0 + e, 1));
    leg.h1 = legBearing(Math.max(leg.pf1 - e, 0), leg.pf1);
  });
  POC.totalKm = acc;
  POC.labelT = {};                                     // stop index -> time its label pops
  const firstCam = { center: [stops[0].lng, stops[0].lat], zoom: legs[0].zoom + 0.9, pitch: 0 };
  add('intro', 1300 / p, { cam: ov, reached: 1, nextLeg: 0 });
  POC.labelT[0] = t;
  add('approach', 1500 / p, { a: ov, b: firstCam, caption: '', reached: 1, nextLeg: 0, hFrom: legs[0].h0, hTo: legs[0].h0 });
  add('hold', 700 / p, { cam: firstCam, stopIdx: 0, reached: 1, nextLeg: 0 });
  let prev = firstCam;
  legs.forEach((leg, i) => {
    const startCam = { center: trailPointAt(leg.pf0), zoom: leg.zoom, pitch: 0 };
    const endCam = { center: trailPointAt(leg.pf1), zoom: leg.zoom, pitch: 0 };
    const stopCam = { center: endCam.center, zoom: leg.zoom + 0.9, pitch: 0 };
    const hFrom = i ? legs[i - 1].h1 : leg.h0;
    const zMove = Math.abs(prev.zoom - startCam.zoom);
    add('approach', Math.max(800, zMove / 1.8 * 1000) / p, { a: prev, b: startCam, caption: '', reached: i + 1, nextLeg: i, hFrom, hTo: leg.h0 });
    add('travel', clamp(2000 + leg.dist * 1.2, 2200, 4000) / p, { leg: i, caption: '', pitchCruise: 0, pitchMax: 0, reached: i + 1 });
    POC.labelT[i + 1] = t + 250 / p;
    add('arrival', 950 / p, { a: endCam, b: stopCam, leg: i, caption: '', reached: i + 2 });
    const holdS = POC.it.stops[i + 1] && POC.it.stops[i + 1].holdS;   // optional real-time pause at a port (seconds)
    add('hold', holdS ? holdS * 1000 : 850 / p, { cam: stopCam, leg: i, stopIdx: i + 1, reached: i + 2 });
    prev = stopCam;
  });
  add('pullback', 2300 / p, { a: prev, b: ov, reached: stops.length, final: true });
  const fin = (POC.it.settings || {}).finalHoldS;
  add('hold', fin ? fin * 1000 : 1700 / p, { cam: ov, final: true, reached: stops.length });
  return { total: t, segs };
};

/* ---------------- per-frame state + camera ---------------- */
const _paintFrame = paintFrame;
function segAt(tl, t) { for (const s of tl.segs) if (t < s.end) return s; return tl.segs[tl.segs.length - 1]; }

function paintCore(tl, tMs) {
  const t = clamp(tMs, 0, tl.total - 0.001), seg = segAt(tl, t);
  const lt = clamp((t - seg.start) / Math.max(1, seg.end - seg.start), 0, 1);
  const legs = anim.legs;
  let cam = null;
  const jt = map.jumpTo;
  map.jumpTo = (c) => { cam = c; return map; };
  try {
    if (seg.type === 'hold') {
      anim._seg = 'hold:' + seg.start; anim.phase = 'pause'; anim.reached = seg.reached;
      anim.pulse = null; anim.photo = null; anim.titleAlpha = 0; anim.noteStop = null; anim.noteAlpha = 0;
      const frac = seg.final ? 1 : seg.leg != null ? legs[seg.leg].pf1 : 0;
      setTrailReveal(frac);
      anim.marker = trailPointAt(frac); anim.markerMode = 'ship';
      cam = { center: seg.cam.center, zoom: seg.cam.zoom + (seg.final ? 0.05 : 0.12) * easeInOut(lt), pitch: 0 };
    } else {
      _paintFrame(tl, t);
    }
  } finally { delete map.jumpTo; if (map.jumpTo !== jt) map.jumpTo = jt; }

  // ship: always on screen; heading follows the route tangent (+-4 km), eased and rate-limited
  anim.caption = ''; anim.alt = 0; anim.markerMode = 'ship'; anim.titleAlpha = 0;
  let target = null;
  if (seg.type === 'intro' || (seg.type === 'hold' && seg.leg == null && !seg.final)) { anim.marker = trailPointAt(0); target = headingAt(0, 0); }
  else if (seg.type === 'approach') { anim.marker = trailPointAt(legs[seg.nextLeg].pf0); target = headingAt(seg.nextLeg, legs[seg.nextLeg].pf0); }
  else if (seg.type === 'travel') { const l = legs[seg.leg]; target = headingAt(seg.leg, l.pf0 + (l.pf1 - l.pf0) * easeInOut(lt)); }
  else if (seg.type === 'arrival' || (seg.type === 'hold' && seg.leg != null)) target = headingAt(seg.leg, legs[seg.leg].pf1);
  if (seg.final) anim.marker = trailPointAt(1);
  const dt = POC.lastT == null ? 0 : t - POC.lastT; POC.lastT = t;
  if (POC.heading == null || dt <= 0 || dt > 100) POC.heading = target ?? 0;
  else if (target != null) {
    const maxStep = 220 * dt / 1000, d = shortest(POC.heading, target);
    POC.heading += clamp(d * 0.3, -maxStep, maxStep);
  }
  anim.heading = POC.heading;

  // km travelled along the drawn route
  let km = 0;
  if (seg.type === 'travel') km = POC.cumKm[seg.leg] + legs[seg.leg].dist * easeInOut(lt);
  else if (seg.type === 'arrival' || (seg.type === 'hold' && seg.leg != null)) km = POC.cumKm[seg.leg] + legs[seg.leg].dist;
  else if (seg.type === 'approach' && seg.nextLeg != null) km = POC.cumKm[seg.nextLeg];
  if (seg.final) km = POC.totalKm;
  POC.km = km; POC.t = t; POC.seg = seg;
  return cam;
}

function buildSmoothCam(tl) {
  const step = 1000 / 120, n = Math.ceil(tl.total / step) + 1;
  const X = [], Y = [], Z = [];
  for (let i = 0; i < n; i++) {
    const c = paintCore(tl, i * step);
    const m = maplibregl.MercatorCoordinate.fromLngLat(c.center);
    X.push(m.x); Y.push(m.y); Z.push(c.zoom);
  }
  const sig = POC.camSigmaMs / step, R = Math.ceil(sig * 3), w = [];
  for (let k = -R; k <= R; k++) w.push(Math.exp(-(k * k) / (2 * sig * sig)));
  const ws = w.reduce((a, b) => a + b, 0);
  const sm = A => A.map((_, i) => { let s = 0; for (let k = -R; k <= R; k++) s += A[clamp(i + k, 0, n - 1)] * w[k + R]; return s / ws; });
  POC.cam = { X: sm(X), Y: sm(Y), Z: sm(Z), step, n, tl };
  anim._seg = null; anim.heading = null; POC.heading = null; POC.lastT = null;
}
function smoothCamAt(t) {
  const c = POC.cam, f = clamp(t / c.step, 0, c.n - 1), i = Math.floor(f), j = Math.min(i + 1, c.n - 1), u = f - i;
  const L = (A) => A[i] + (A[j] - A[i]) * u;
  return { center: new maplibregl.MercatorCoordinate(L(c.X), L(c.Y)).toLngLat(), zoom: L(c.Z) };
}
paintFrame = function (tl, tMs) {
  if (!POC.cam || POC.cam.tl !== tl) buildSmoothCam(tl);
  paintCore(tl, tMs);
  const c = smoothCamAt(tMs);
  map.jumpTo({ center: c.center, zoom: c.zoom, pitch: 0, bearing: 0 });
  if (anim.recording) (POC.telemetry ||= []).push([+tMs.toFixed(2), +c.center.lng.toFixed(5), +c.center.lat.toFixed(5), +c.zoom.toFixed(4),
    anim.marker ? +anim.marker[0].toFixed(5) : null, anim.marker ? +anim.marker[1].toFixed(5) : null, +(anim.heading || 0).toFixed(2), +(POC.km || 0).toFixed(2), POC.seg.type]);
};

/* ---------------- overlays ---------------- */
function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
const easeOutBack = (a) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(a - 1, 3) + c1 * Math.pow(a - 1, 2); };

function drawPortLabel(ctx, W, H, k, x, y, a, size) {
  const st = stops[k], fs = 40 * size, padX = 20 * size, gap = 12 * size, fw = 48 * size, fh = fw * 2 / 3;
  ctx.font = `700 ${fs}px ${FONT}`;
  const tw = ctx.measureText(st.name).width, bw = padX * 2 + fw + gap + tw, bh = fs * 1.5;
  let bx = x - bw / 2, by = y - bh - 30 * size;
  const LS = W > H;                                   // landscape: no Shorts UI to dodge
  const rightLimit = LS ? W - 60 : (by > H * 0.42 ? W - 150 : W - 40);
  bx = clamp(bx, LS ? 60 : 40, rightLimit - bw);
  if (by < (LS ? 70 : 150)) by = y + 30 * size;
  by = Math.min(by, LS ? H - 150 - bh : H - 380 - bh);
  const sc = 0.82 + 0.18 * easeOutBack(clamp(a, 0, 1));
  ctx.save();
  ctx.globalAlpha = clamp(a, 0, 1);
  ctx.translate(bx + bw / 2, by + bh / 2); ctx.scale(sc, sc); ctx.translate(-(bx + bw / 2), -(by + bh / 2));
  ctx.shadowColor = 'rgba(0,0,0,.35)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 5;
  rr(ctx, bx, by, bw, bh, bh / 2); ctx.fillStyle = 'rgba(255,255,255,0.95)'; ctx.fill();
  ctx.shadowColor = 'transparent';
  const fx = bx + padX, fy = by + (bh - fh) / 2;
  ctx.save(); rr(ctx, fx, fy, fw, fh, 5 * size); ctx.clip(); ctx.drawImage(flag(st.country || 'JP', 96), fx, fy, fw, fh); ctx.restore();
  rr(ctx, fx, fy, fw, fh, 5 * size); ctx.strokeStyle = 'rgba(0,0,0,.18)'; ctx.lineWidth = 1.5; ctx.stroke();
  ctx.fillStyle = '#132230'; ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  ctx.fillText(st.name, fx + fw + gap, by + bh / 2 + 1);
  ctx.restore();
}

function drawOverlays(ctx, W, H) {
  const t = POC.t ?? 0, seg = POC.seg;
  // --- port labels: newest on top; a return to an earlier port re-pops its label ---
  const order = [];
  const seen = new Map();
  stops.forEach((st, k) => {
    if (k >= anim.reached || POC.labelT[k] == null) return;
    const key = st.lng.toFixed(4) + ',' + st.lat.toFixed(4);
    if (seen.has(key)) order.splice(order.indexOf(seen.get(key)), 1);
    seen.set(key, k); order.push(k);
  });
  const newest = order[order.length - 1];
  order.forEach((k) => {
    const [x, y] = project(stops[k].lng, stops[k].lat, 2);
    if (x < -200 || x > W + 200 || y < -200 || y > H + 200) return;
    const a = (t - POC.labelT[k]) / 420;
    const isNew = k === newest || (seg && seg.final);
    drawPortLabel(ctx, W, H, k, x, y, isNew ? a : 0.9, isNew ? 1 : 0.78);
  });

  // --- ship ---
  if (anim.marker) {
    const [x, y] = project(anim.marker[0], anim.marker[1], 2);
    const side = 34 * 2 * 1.25, rot = (anim.heading || 0) * Math.PI / 180;
    ctx.save(); ctx.translate(x + 4, y + 7); ctx.rotate(rot); ctx.globalAlpha = 0.38; ctx.filter = 'blur(4px)';
    ctx.drawImage(SHIP.shade, -side / 2, -side / 2, side, side); ctx.restore();
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.globalAlpha = 0.85;
    for (const [dx, dy] of [[-1.6, 0], [1.6, 0], [0, -1.6], [0, 1.6]]) ctx.drawImage(SHIP.rim, -side / 2 + dx, -side / 2 + dy, side, side);
    ctx.globalAlpha = 1; ctx.drawImage(SHIP.img, -side / 2, -side / 2, side, side); ctx.restore();

    // --- km counter + ship name, kept horizontal under the ship ---
    const kmTxt = `${Math.round(POC.km || 0).toLocaleString('en-US')} km`;
    ctx.save();
    ctx.font = `800 32px ${FONT}`;
    const pw = ctx.measureText(kmTxt).width + 34, ph = 48;
    let px = clamp(x - pw / 2, 40, W - 40 - pw), py = y + side * 0.55 + 8;
    if (py > (W > H ? H - 160 : H - 470)) py = y - side * 0.55 - ph - 64;   // stay above the Shorts UI / landscape lower third
    ctx.shadowColor = 'rgba(0,0,0,.35)'; ctx.shadowBlur = 12; ctx.shadowOffsetY = 3;
    rr(ctx, px, py, pw, ph, 12); ctx.fillStyle = '#e10600'; ctx.fill();
    ctx.shadowColor = 'transparent';
    ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(kmTxt, px + pw / 2, py + ph / 2 + 1);
    ctx.font = `700 34px ${FONT}`;
    ctx.lineWidth = 7; ctx.strokeStyle = 'rgba(0,0,0,.55)'; ctx.lineJoin = 'round';
    const name = POC.it.vesselLabel ?? POC.it.vessel ?? '';
    const nx = clamp(x, 40 + ctx.measureText(name).width / 2, W - 40 - ctx.measureText(name).width / 2);
    ctx.strokeText(name, nx, py + ph + 30); ctx.fillText(name, nx, py + ph + 30);
    ctx.restore();
  }

  // --- flag rail (countries visited so far) ---
  const visited = [];
  stops.forEach((st, k) => { if (k < anim.reached && st.country && !visited.some(v => v.c === st.country)) visited.push({ c: st.country, k }); });
  visited.forEach((v, i) => {
    const a = clamp((t - (POC.labelT[v.k] ?? 0)) / 420, 0, 1), fw = 84, fh = 56, fx = W > H ? 60 : 44, fy = (W > H ? 60 : 150) + i * 72;
    ctx.save(); ctx.globalAlpha = a;
    ctx.shadowColor = 'rgba(0,0,0,.45)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 4;
    rr(ctx, fx, fy, fw, fh, 8); ctx.fillStyle = '#fff'; ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.save(); rr(ctx, fx, fy, fw, fh, 8); ctx.clip(); ctx.drawImage(flag(v.c, 168), fx, fy, fw, fh); ctx.restore();
    rr(ctx, fx, fy, fw, fh, 8); ctx.strokeStyle = 'rgba(0,0,0,.2)'; ctx.lineWidth = 2; ctx.stroke();
    ctx.restore();
  });

  // --- imagery credit (small, bottom-right) ---
  const credit = (POC.it.settings || {}).credit;
  if (credit) {
    ctx.save(); ctx.font = `500 20px ${FONT}`; ctx.textAlign = 'right'; ctx.textBaseline = 'bottom';
    ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(0,0,0,.55)'; ctx.lineJoin = 'round'; ctx.fillStyle = 'rgba(255,255,255,.85)';
    ctx.strokeText(credit, W - 28, H - 22); ctx.fillText(credit, W - 28, H - 22); ctx.restore();
  }
}

const _drawScene = drawScene;
drawScene = function (ctx, W, H, dpr) {
  if (!POC.it) return _drawScene(ctx, W, H, dpr);
  const m = anim.marker; anim.marker = null;              // TripTrail's own marker off; ours is larger
  _drawScene(ctx, W, H, dpr);
  anim.marker = m;
  drawOverlays(ctx, W, H);
  POC.frames++;
};

/* ---------------- tiles, stage, trail ---------------- */
mapFrameSettled = function (maxWaitMs = 20000) {
  return new Promise(resolve => {
    const t0 = performance.now();
    const attempt = () => map.once('render', () => {
      if (map.areTilesLoaded()) return resolve();
      if (performance.now() - t0 > maxWaitMs) { POC.tileTimeouts++; return resolve(); }
      attempt();
    });
    attempt(); map.triggerRepaint();
  });
};
const _layoutStage = layoutStage;
layoutStage = function () {
  if (!POC.it) return _layoutStage();
  const ls = (POC.it.settings || {}).aspect === '16:9';
  const box = $('#mapbox'); box.style.width = ls ? '960px' : '540px'; box.style.height = ls ? '540px' : '960px';
  if (map) map.resize();
};
function styleTrail() {
  const set = (id, k, v) => { try { if (map.getLayer(id)) map.setPaintProperty(id, k, v); } catch (e) {} };
  set('trail-core', 'line-width', 5); set('trail-casing', 'line-width', 9); set('trail-casing', 'line-opacity', 0.55);
  set('trail-glow', 'line-width', 18); set('trail-glow', 'line-opacity', 0.32);
}

/* ---------------- automation ---------------- */
function report(msg) { console.log('[poc]', msg); fetch('/log', { method: 'POST', body: String(msg) }).catch(() => {}); }
publishVideo = function (blob, ext) {
  report(`video ready ${ext} ${(blob.size / 1048576).toFixed(1)} MB, canvas ${$('#output').width}x${$('#output').height}, frames drawn ${POC.frames}, tile waits timed out ${POC.tileTimeouts}`);
  const base = qs.get('out') || 'cruise-map';
  const tl = POC.cam && POC.cam.tl;
  const meta = {
    fps: settings.quality > 1 ? 60 : 30, totalMs: tl ? tl.total : null, totalKm: POC.totalKm, tileTimeouts: POC.tileTimeouts,
    legs: anim.legs.map((l, i) => ({ from: l.from.name, to: l.to.name, km: +l.dist.toFixed(1), points: l.path.coords.length })),
    stops: stops.map((s, k) => ({ name: s.name, country: s.country, labelT: POC.labelT[k] ?? null })),
    segs: tl ? tl.segs.map(s => ({ type: s.type, start: +s.start.toFixed(1), end: +s.end.toFixed(1), leg: s.leg ?? null })) : [],
    columns: ['tMs', 'camLng', 'camLat', 'zoom', 'shipLng', 'shipLat', 'heading', 'km', 'seg'], telemetry: POC.telemetry || [],
  };
  fetch(`/upload?name=${encodeURIComponent(base + '.telemetry.json')}`, { method: 'POST', body: JSON.stringify(meta) })
    .then(() => fetch(`/upload?name=${encodeURIComponent(base + '.' + ext)}`, { method: 'POST', body: blob }))
    .then(() => report('DONE')).catch(e => report('upload failed ' + e));
};
window.addEventListener('error', e => report('error ' + e.message));
const _warn = console.warn;
console.warn = (...a) => { _warn(...a); report('warn ' + a.map(String).join(' ')); };

async function autorun() {
  report('autorun: start');
  let it = await fetch(`../itineraries/${qs.get('it')}.json`).then(r => r.json());
  if (qs.get('stops')) { const [a, b] = qs.get('stops').split('-').map(Number); it = { ...it, stops: it.stops.slice(a, b + 1) }; }
  POC.it = it;
  const S = { ...(it.settings || {}), ...(qs.get('pace') ? { pace: +qs.get('pace') } : {}) };
  if (S.shipImage) await loadCustomShip(S.shipImage);
  POC.legVia = it.stops.slice(1).map((s, i) => ({ a: [it.stops[i].lng, it.stops[i].lat], b: [s.lng, s.lat], via: s.via }));

  // imagery: 'nasa' (local composite, NASA/USGS public data) or 'esri' (TripTrail default; not cleared for monetised use)
  const src = SATELLITE_STYLE.sources.satellite;
  if ((S.imagery || 'nasa') === 'nasa') {
    src.tiles = [location.origin + '/tiles/nasa/{z}/{x}/{y}.jpg'];
    src.attribution = 'NASA Blue Marble, NASA/METI ASTER GDEM relief, OpenStreetMap land mask, via NASA GIBS';
    SATELLITE_STYLE.layers[0].paint['background-color'] = '#0a2547';
  }
  src.tileSize = 128;          // 2x canvas: fetch one zoom level deeper so imagery is never upscaled
  src.maxzoom = 14;

  loadStops(it.stops.map(s => ({ name: s.name, lng: s.lng, lat: s.lat, mode: s.mode || 'ship' })), null);
  stops.forEach((s, k) => { s.country = it.stops[k].country; });
  applySettings({
    style: 'satellite', aspect: S.aspect || '9:16', accent: S.accent || '#ff1a1a', globe: false, pitch: false,
    labels: false, roads: true, glow: true, pace: S.pace || 1, title: '', subtitle: '',
    watermark: '', format: 'mp4', quality: (S.fps || 60) >= 60 ? 2 : 1,
  });
  layoutStage();
  report('autorun: settings applied');
  const waitEv = (ev, ms) => Promise.race([new Promise(r => map.once(ev, r)), sleep(ms)]);
  if (!map.isStyleLoaded()) await waitEv('load', 5000);
  map.setStyle(styleSpec('satellite'), { diff: false });
  await waitEv('style.load', 15000);
  await waitEv('idle', 30000);
  report('autorun: imagery style ready');
  styleTrail(); map.on('style.load', () => setTimeout(styleTrail, 0));
  await sleep(500);
  report(`rendering ${it.name}: ${it.stops.length} stops, imagery ${S.imagery || 'nasa'}`);
  play(qs.get('preview') !== '1');
}
if (qs.get('it')) window.addEventListener('load', () => autorun().catch(e => report('autorun failed ' + e)));
