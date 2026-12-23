/* Wind now: raw readings of the exposed stations (data/wind_stations.json), used by live.html */
(() => {
  const $ = (id) => document.getElementById(id), COL = { g: "#2f9e58", y: "#e0a100", r: "#d6402f", n: "#98a2b3" };
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  /* 0 light, 1 getting strong, 2 too windy: by the steady wind or the gusts, whichever is worse */
  const lev = (o, k) => { const l = CFG.launches[k] || { lim: [9, 12], gust: [18, 25] }, n = (v, [a, b]) => (v == null ? 0 : (v = Math.round(v)) >= b ? 2 : v >= a ? 1 : 0); return "gyr"[Math.max(n(o.mph, l.lim), n(o.gust, l.gust))]; };
  /* one continuous colour for the strength alone, the same for every station: the steady wind, or the gusts when they are out of proportion */
  const RAMP = [[0, 150, 205, 165], [5, 58, 163, 92], [8.5, 160, 178, 44], [11, 229, 170, 12], [14, 230, 122, 30], [17.5, 214, 64, 47], [23, 163, 25, 91], [32, 88, 28, 135]];
  const shade = (o) => { const e = Math.max(o.mph, (o.gust || 0) / 1.8); let i = RAMP.findIndex((q) => q[0] > e); if (i < 0) return RAMP[RAMP.length - 1].slice(1); i = Math.max(1, i); const a = RAMP[i - 1], b = RAMP[i], w = (e - a[0]) / (b[0] - a[0]); return [1, 2, 3].map((k) => Math.round(a[k] + (b[k] - a[k]) * w)); };
  const say = (o) => `${Math.round(o.mph)}${o.gust && Math.round(o.gust) > Math.round(o.mph) ? `g${Math.round(o.gust)}` : ""}`;
  const home = (id) => Object.keys(CFG.launches).find((k) => CFG.launches[k].ref.includes(id));
  const CMP = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"], comp = (d) => CMP[Math.round(d / 22.5) % 16];
  const mock = new URLSearchParams(location.search).has("mock"), STALE = 150;
  let CFG, OBS = {}, sel = null;
  const fromVec = (L) => { let u = 0, v = 0; L.forEach(([s, d]) => { u += s * Math.sin(d * Math.PI / 180); v += s * Math.cos(d * Math.PI / 180); }); return u || v ? (Math.atan2(u, v) * 180 / Math.PI + 360) % 360 : null; };
  async function one(id) {
    if (mock) { const h = [...id].reduce((a, c) => a * 31 + c.charCodeAt(0) >>> 0, 7); return { mph: 3 + h % 13, dir: 235 + h % 70, gust: 8 + h % 17, age: 40 + h % 40 }; }
    const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 15000);
    try {
      const r = await fetch(`https://api.weather.gov/stations/${id}/observations?limit=24`, { signal: ctl.signal, headers: { Accept: "application/geo+json" } });
      const P = (await r.json()).features.map((f) => f.properties).filter((p) => p.windSpeed && p.windSpeed.value != null);
      if (!P.length) return null;
      const t0 = Date.parse(P[0].timestamp), L = P.filter((p) => t0 - Date.parse(p.timestamp) < 29 * 6e4), k = 0.621371;
      /* the feed withholds or later deletes most gusts, about one an hour survives: then the last ones measured (up to 2 h back) stand in */
      const G = P.filter((p) => p.windGust && p.windGust.value != null && t0 - Date.parse(p.timestamp) < 120 * 6e4), now = G.filter((p) => t0 - Date.parse(p.timestamp) < 29 * 6e4);
      const g = now.length ? now : G.filter((p) => Date.parse(G[0].timestamp) - Date.parse(p.timestamp) < 29 * 6e4);
      return { mph: L.reduce((a, p) => a + p.windSpeed.value, 0) / L.length * k, dir: fromVec(L.filter((p) => p.windDirection && p.windDirection.value != null && p.windSpeed.value > 0).map((p) => [p.windSpeed.value, p.windDirection.value])),
        gust: g.length ? Math.max(...g.map((p) => p.windGust.value)) * k : null, gAge: !now.length && g.length ? Math.round((Date.now() - Date.parse(g[0].timestamp)) / 6e4) : 0, age: Math.round((Date.now() - t0) / 6e4) };
    } catch (e) { return null; } finally { clearTimeout(tm); }
  }
  const fresh = (id) => OBS[id] && OBS[id].age <= STALE;
  function site(k) { const id = CFG.launches[k].ref.find(fresh); return id ? { ...OBS[id], id } : null; }
  function face(k, r) {   /* how the wind meets the launch */
    if (r.dir == null || r.mph < 4) return "light";
    const [a, b] = CFG.launches[k].dir, w = ((b - a) + 360) % 360, off = (((r.dir - a) + 360) % 360) <= w ? 0 : Math.min((a - r.dir + 360) % 360, (r.dir - b + 360) % 360);
    return off <= 5 ? "on launch" : off <= 60 ? "cross" : "over the back";
  }
  const arrow = (d, c, z = 13) => (d == null ? "" : `<svg class="ar" width="${z}" height="${z}" viewBox="-8 -8 16 16"><path d="M0 7L5.5-6L0-3L-5.5-6Z" fill="${c}" transform="rotate(${d.toFixed(0)})"/></svg>`);
  function table() {   /* the launches as a list, where a page has room for it */
    if (!$("sites")) return;
    $("sites").innerHTML = Object.entries(CFG.launches).map(([k, l]) => {
      const r = site(k); if (!r) return `<tr><td class="nm"><i class="dot" style="background:${COL.n}"></i>${esc(l.name)}</td><td class="v">–</td><td class="s">no reading</td></tr>`;
      const f = face(k, r), c = lev(r, k), bad = f === "over the back" || c === "r" || (f === "cross" && c === "y"), col = bad ? COL.r : f === "cross" || c === "y" ? COL.y : COL.g;
      const tx = f === "over the back" ? f : c === "r" ? "too windy" : f === "cross" ? "cross" : c === "y" ? "getting strong" : f;
      return `<tr><td class="nm"><i class="dot" style="background:${col}"></i>${esc(l.name)}<small>${esc(CFG.stations[r.id].name)}</small></td><td class="v">${arrow(r.dir, "#475467")}${r.dir == null ? "" : comp(r.dir)} <b class="w">${say(r).replace(/g(.*)/, `<i${r.gAge ? ' class="old"' : ""}>g$1</i>`)}</b></td><td class="s"><span class="st" style="color:${bad ? "#a92a1c" : col === COL.y ? "#7a5600" : "#1d6b3b"};background:${col}22">${tx}</span></td></tr>`;
    }).join("");
  }
  const STYLE = new URLSearchParams(location.search).get("style") || "a";
  const spare = (id) => { const k = home(id); return k && CFG.launches[k].ref.indexOf(id) > 0 && fresh(CFG.launches[k].ref[0]); };   /* a backup shows only when the first station is silent */
  const cv = document.createElement("canvas").getContext("2d"), wide = (t, px, wt) => { cv.font = `${wt} ${px}px Inter,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif`; return cv.measureText(t).width; };
  const pillWidth = (nm, val, phone) => { const [m, g] = val.split("g"); return Math.ceil((phone ? 27 : 39) + Math.max(wide(nm, phone ? 9 : 11, 600), wide(m, phone ? 15 : 19, 750) + (g ? wide("g" + g, phone ? 11 : 13.5, 650) + 1 : 0))); };
  function pill(id, s, o, val, old, [x, y], w, h, phone) {
    const L = old ? "n" : lev(o, home(id)), rgb = old ? [152, 162, 179] : shade(o), on = sel === id, f = (v) => v.toFixed(1), c = `rgb(${rgb})`, nm = esc(s.short || s.name);
    const n1 = phone ? 9 : 11, n2 = phone ? 15 : 19, n3 = phone ? 11 : 13.5, bw = phone ? 16 : 23, [m, g] = val.split("g");
    const T = { a: { bg: "#fff", nm: "#667085", v: "#0f172a", g: "#475467" }, b: { bg: c, nm: "#fff", v: "#fff", g: "#fff" }, c: { bg: "#0f172a", nm: "#a8b3c4", v: "#fff", g: { g: "#6ee7a0", y: "#ffd24a", r: "#ff8a7a", n: "#cbd5e1" }[L] } }[STYLE];
    const ac = STYLE === "a" ? (rgb[0] * .3 + rgb[1] * .59 + rgb[2] * .11 > 148 ? "#2b2a12" : "#fff") : STYLE === "b" ? "#fff" : T.g, tx = x + bw + (phone ? 4 : 6);
    return `<g data-id="${id}" style="cursor:pointer" tabindex="0" role="button" aria-label="${esc(s.name)}, ${val} mph" filter="url(#sh)"><rect x="${f(x)}" y="${f(y)}" width="${w}" height="${h}" rx="8" fill="${T.bg}"/>`
      + (STYLE === "a" ? `<path d="M${f(x + 8)} ${f(y)}h${bw - 8}v${h}h${8 - bw}a8 8 0 0 1-8-8v${16 - h}a8 8 0 0 1 8-8z" fill="${c}"/>` : "")
      + (o.dir == null || old ? "" : `<path d="M0 7.5L5.5-6L0-3L-5.5-6Z" fill="${ac}" transform="translate(${f(x + bw / 2 + (STYLE === "a" ? 0 : 2))} ${f(y + h / 2)}) rotate(${o.dir.toFixed(0)}) scale(${phone ? .92 : 1.2})"/>`)
      + `<text x="${f(tx)}" y="${f(y + (phone ? 10.5 : 14))}" font-size="${n1}" font-weight="600" fill="${T.nm}">${nm}</text>`
      + `<text x="${f(tx)}" y="${f(y + h - (phone ? 4.5 : 6.5))}" font-size="${n2}" font-weight="750" letter-spacing="-.3" fill="${T.v}">${m}${g ? `<tspan font-size="${n3}" font-weight="650" fill="${T.g}"${o.gAge ? ' opacity=".62"' : ""} dx="1">g${g}</tspan>` : ""}</text>`
      + `<rect x="${f(x)}" y="${f(y)}" width="${w}" height="${h}" rx="8" fill="none" stroke="${on ? "#111827" : STYLE === "a" ? "#cfd6df" : "#fff"}" stroke-width="${on ? 2.2 : 1}"/></g>`;
  }
  /* where the tags and launch names go: no overlaps, every tag on or beside its station (no pointer lines), names beside their triangle */
  let PLAN = null;
  function plan(P, L, W, H, ph) {
    const SIDE = [[9, -8, 0], [0, -8, 1], [0, 7, 3], [0, -23, 4]], OFF = [];
    for (let dx = -84; dx <= 84; dx += 6) for (let dy = -60; dy <= 60; dy += 4) OFF.push([dx, dy]);
    let seed = 7, best = null; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
    for (let n = 0; n < 220; n++) {
      const box = L.map((l) => [l.x - 6, l.y - 7, 12, 12]), lab = {}, tag = {}, far = {}; let cost = 0;
      const hit = (b) => b[0] < 2 || b[1] < 2 || b[0] + b[2] > W - 2 || b[1] + b[3] > H - 17 || box.some((q) => b[0] < q[0] + q[2] + 3 && b[0] + b[2] + 3 > q[0] && b[1] < q[1] + q[3] + 3 && b[1] + b[3] + 3 > q[1]);
      for (const l of L) {
        const S = SIDE.map((s, i) => [i === 0 ? l.x + 9 : i === 1 ? l.x - 9 - l.w : l.x - l.w / 2, l.y + s[1], l.w, 15, s[2]]).filter((q) => !(q[0] < 2 || q[0] + q[2] > W - 2)), k = l.name_left ? 1 : n ? Math.floor(rnd() * rnd() * S.length) : 0;
        const q = [...S.slice(k), ...S.slice(0, k)].find((c) => !hit(c)) || S[0]; if (hit(q)) cost += 200;
        lab[l.name] = q; cost += q[4]; box.push(q);
      }
      /* Little Black: its name on the left of the triangle, the towers' tag always on the right */
      for (const p of P) if (p.s.pin_right) { const l = L.find((q) => q.ref.includes(p.id)), b = [l.x + 10, l.y - ph / 2 - 1, p.w, ph]; if (hit(b)) cost += 500; tag[p.id] = b; far[p.id] = 0; box.push(b); }
      for (const p of n ? P.map((p) => [rnd(), p]).sort((a, b) => a[0] - b[0]).map((a) => a[1]) : P) {
        if (tag[p.id]) continue;
        let b = null, g = 1e9;
        for (const [dx, dy] of OFF) { const c = Math.hypot(Math.max(0, Math.abs(dx) - p.w / 2), Math.max(0, Math.abs(dy) - ph / 2)) * 4 + Math.hypot(dx / 2, dy) / 2; if (c >= g) continue; const q = [p.x + dx - p.w / 2, p.y + dy - ph / 2, p.w, ph]; if (!hit(q)) { g = c; b = q; } }
        if (!b) { b = [Math.max(2, Math.min(W - p.w - 2, p.x - p.w / 2)), p.y - ph / 2, p.w, ph]; g = 300; }
        tag[p.id] = b; box.push(b); far[p.id] = Math.round(Math.hypot(Math.max(0, Math.abs(b[0] + p.w / 2 - p.x) - p.w / 2), Math.max(0, Math.abs(b[1] + ph / 2 - p.y) - ph / 2))); cost += g * g / 20 + (far[p.id] > 12 ? far[p.id] * 8 : 0);
        if (best && cost >= best.cost) break;
      }
      if (!best || cost < best.cost) best = { cost, lab, tag, far };
    }
    return best;
  }
  function map() {
    const W = Math.min(720, Math.max(360, $("wmap").clientWidth)), phone = W < 520, la0 = 32.40, la1 = 34.02, lo0 = -117.52, lo1 = -116.36, cla = (la0 + la1) / 2, cl = Math.cos(cla * Math.PI / 180);
    const H = Math.round(W * (la1 - la0) / ((lo1 - lo0) * cl)), F = basemapFrame(lo0, lo1, cla, W, H), X = F.X, Y = F.Y, f = (v) => v.toFixed(1), o = [];
    o.push(`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Map of the wind stations" style="font-variant-numeric:tabular-nums" font-family="Inter,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"><defs><filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="1.2" stdDeviation="1.4" flood-color="#0f172a" flood-opacity=".28"/></filter></defs><rect width="${W}" height="${H}" fill="#eef2ee"/>`, basemapTiles(F, W, H), `<rect width="${W}" height="${H}" fill="#f6f8fa" opacity=".62" pointer-events="none"/>`);
    const pillsOut = [];
    const fs = phone ? 11 : 12.5, ph = phone ? 29 : 38, P = Object.entries(CFG.stations).filter(([id]) => OBS[id] && !spare(id)).map(([id, s]) => { const old = !fresh(id), val = old ? "–" : say(OBS[id]); return { id, s, old, val, x: X(s.lon), y: Y(s.lat), w: pillWidth(s.short || s.name, val, phone) }; });
    const L = Object.values(CFG.launches).map((l) => ({ ...l, x: X(l.lon), y: Y(l.lat), w: wide(l.name, fs, 700) + 2 }));
    const key = W + P.map((p) => p.id + p.w).join();
    if (!PLAN || PLAN.key !== key) { PLAN = { key, ...plan(P, L, W, H, ph) }; $("wmap").dataset.far = JSON.stringify(PLAN.far); }
    P.forEach((p) => { pillsOut.push(pill(p.id, p.s, OBS[p.id], p.val, p.old, PLAN.tag[p.id], p.w, ph, phone)); });
    L.forEach((l) => o.push(`<path d="M${f(l.x)} ${f(l.y - 7)}l6 11h-12z" fill="#5b21b6" stroke="#fff" stroke-width="1.4"/><text x="${f(PLAN.lab[l.name][0])}" y="${f(PLAN.lab[l.name][1] + 11.5)}" font-size="${fs}" font-weight="700" fill="#5b21b6" stroke="#fff" stroke-width="3" paint-order="stroke">${esc(l.name)}</text>`));
    o.push(pillsOut.join(""), basemapAttr(H), "</svg>"); $("wmap").innerHTML = o.join("");
  }
  function tip() {
    const s = CFG.stations[sel], b = OBS[sel]; if (!s || !b) return;
    $("tip").innerHTML = `<b>${esc(s.sensor ? CFG.launches[home(sel)].name + " " + s.name : s.name)}</b> (${s.ft.toLocaleString()} ft): ${b.dir == null ? "" : comp(b.dir) + " "}${say(b)} mph · ${b.age} min old${b.gAge ? `, gusts ${b.gAge}` : ""}${s.note ? ` · ${s.note}` : ""}`;
  }
  /* the tapped station's last 3 days: steady wind (half-hour means) and the gusts the feed still has */
  const PAST = {};
  async function past(id) {
    if (PAST[id] && Date.now() - PAST[id].at < 10 * 6e4) return PAST[id].v;
    let F;
    if (mock) F = Array.from({ length: 432 }, (_, i) => { const t = Date.now() - i * 6e5, h = new Date(t).getHours(), m = 3 + 9 * Math.max(0, Math.sin((h - 8) / 11 * Math.PI)) + 1.5 * Math.sin(i / 3); return [t, m, i % 6 === 2 ? m * 1.6 + 2 : null, h > 9 && h < 20 ? 260 : 80]; });
    else {
      const r = await fetch(`https://api.weather.gov/stations/${id}/observations?start=${new Date(Date.now() - 3 * 864e5).toISOString().slice(0, 19)}Z&limit=500`, { headers: { Accept: "application/geo+json" } });
      if (!r.ok) throw new Error(r.status);
      const n = (q) => (q && q.value != null ? q.value : null);
      F = (await r.json()).features.map((x) => x.properties).map((p) => [Date.parse(p.timestamp), n(p.windSpeed) == null ? null : n(p.windSpeed) * .621371, n(p.windGust) == null ? null : n(p.windGust) * .621371, n(p.windDirection)]);
    }
    PAST[id] = { at: Date.now(), v: F }; return F;
  }
  async function trend(go) {
    const id = sel, el = $("trend"); if (!id) return;
    if (el.dataset.id !== id) el.innerHTML = `<div class="tiny">Loading the last 3 days…</div>`;
    let F; try { F = await past(id); } catch (e) { if (sel === id) { el.innerHTML = `<div class="tiny">The last 3 days aren't available right now.</div>`; el.dataset.id = ""; } return; }
    if (sel !== id) return;
    const bin = {}; F.forEach(([t, m, g, d]) => { const b = bin[Math.floor(t / 18e5)] = bin[Math.floor(t / 18e5)] || { m: [], g: [], v: [] }; if (m != null) b.m.push(m); if (g != null) b.g.push(g); if (m && d != null) b.v.push([m, d]); });
    const B = Object.entries(bin).map(([k, b]) => ({ t: (+k + .5) * 18e5, m: b.m.length ? b.m.reduce((a, c) => a + c, 0) / b.m.length : null, g: b.g.length ? Math.max(...b.g) : null, d: b.v.length ? fromVec(b.v) : null })).sort((a, b) => a.t - b.t);
    if (B.length < 4) { el.innerHTML = `<div class="tiny">No readings for the last 3 days.</div>`; return; }
    const W = Math.max(300, el.clientWidth), H = 122, l = 20, r = 6, T = 6, b = 32, t1 = Date.now(), t0 = t1 - 3 * 864e5, top = Math.max(15, Math.ceil(Math.max(...B.map((q) => Math.max(q.m || 0, q.g || 0))) / 5) * 5), f = (v) => v.toFixed(1);
    const x = (t) => l + (t - t0) / (t1 - t0) * (W - l - r), y = (v) => T + (1 - v / top) * (H - T - b), hr = (t) => +new Date(t).toLocaleString("en-US", { timeZone: "America/Los_Angeles", hour: "numeric", hourCycle: "h23" });
    let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Steady wind and gusts over the last 3 days">`, n0 = null;
    for (let t = Math.ceil(t0 / 36e5) * 36e5; t <= t1 + 36e5; t += 36e5) { const h = hr(t), dark = (h >= 18 || h < 7) && t <= t1;
      if (dark && n0 == null) n0 = Math.max(t, t0); if (!dark && n0 != null) { s += `<rect x="${f(x(n0))}" y="${T}" width="${f(x(Math.min(t, t1)) - x(n0))}" height="${H - T - b}" fill="#667085" opacity=".09"/>`; n0 = null; }
      if (t > t1) break;
      if (h === 12) s += `<text x="${f(Math.max(l + 14, Math.min(W - 16, x(t))))}" y="${H - 3}" font-size="10.5" text-anchor="middle" fill="#667085">${new Date(t).toLocaleDateString("en-US", { timeZone: "America/Los_Angeles", weekday: "short" })}</text>`; }
    for (let v = 0; v <= top; v += top > 30 ? 20 : top > 15 ? 10 : 5) s += `<path d="M${l} ${f(y(v))}H${W - r}" stroke="#d0d5dd" stroke-width=".6"/><text x="${l - 4}" y="${f(y(v) + 3.2)}" font-size="9.5" text-anchor="end" fill="#667085">${v}</text>`;
    const line = (k, gap) => { let d = "", p = null; B.forEach((q) => { if (q[k] == null) return; d += `${p && q.t - p <= gap ? "L" : "M"}${f(x(q.t))} ${f(y(q[k]))}`; p = q.t; }); return d; };
    s += `<path d="${line("g", 2.6 * 36e5)}" fill="none" stroke="#e8833a" stroke-width="1.1" stroke-linejoin="round" opacity=".75"/>` + B.filter((q) => q.g != null).map((q) => `<circle cx="${f(x(q.t))}" cy="${f(y(q.g))}" r="1.5" fill="#e8833a"/>`).join("");
    s += `<path d="${line("m", 2.6 * 36e5)}" fill="none" stroke="#1f4e8c" stroke-width="1.8" stroke-linejoin="round"/>`;
    let last = -1e9; B.forEach((q) => { if (q.d == null || q.m < 2 || q.t - last < 3.9 * 36e5 || x(q.t) < l + 4) return; last = q.t; s += `<path d="M0 5L3.8-4L0-2L-3.8-4Z" fill="#667085" transform="translate(${f(x(q.t))} ${H - 22}) rotate(${q.d.toFixed(0)})"/>`; });
    el.innerHTML = `<div class="tk"><b>Last 3 days, mph</b><span><i style="background:#1f4e8c"></i>steady</span><span><i style="background:#e8833a"></i>gusts, if reported</span></div>${s}</svg>`; el.dataset.id = id;
    if (go) { const q = el.getBoundingClientRect(); if (q.bottom > innerHeight) el.scrollIntoView({ block: "end", behavior: "smooth" }); }
  }
  const pick = (e) => { const g = e.target.closest && e.target.closest("g[data-id]"); if (g) { sel = g.dataset.id; map(); tip(); trend(true); } };
  $("wmap").addEventListener("click", pick); $("wmap").addEventListener("keydown", (e) => { if (e.key === "Enter") pick(e); });
  /* lab (live.html?lab): did an offshore morning at Little Black go calm or turn west? Hourly wind of the four stations around
     the launch. In 2026, 21 mornings were offshore; it went calm (under 4 mph) on 9 of them and turned west after 7 of those 9. */
  const LAB = /[?&]lab\b/.test(location.search), LB = ["HF004", "BMRSD", "WRBSD", "RPQSD"];
  if (LAB && document.getElementById("back")) { $("back").href = "lab.html"; $("back").textContent = "← Lab"; }
  const la = (t, o) => new Date(t).toLocaleString("en-US", { timeZone: "America/Los_Angeles", ...o }), hourOf = (t) => +la(t, { hour: "numeric", hourCycle: "h23" });
  async function switching() {
    const el = $("switch"), now = Date.now(); el.hidden = true;
    if (hourOf(now) < 10 || hourOf(now) > 17) return;
    const day = la(now, { dateStyle: "short" }), H = {};
    await Promise.all(LB.map(async (id) => {
      try {
        const r = await fetch(`https://api.weather.gov/stations/${id}/observations?start=${new Date(now - 10 * 36e5).toISOString().slice(0, 19)}Z&limit=120`, { headers: { Accept: "application/geo+json" } });
        if (!r.ok) return;
        for (const { properties: p } of (await r.json()).features) {
          const t = Date.parse(p.timestamp), s = p.windSpeed && p.windSpeed.value, d = p.windDirection && p.windDirection.value;
          if (s == null || (d == null && s > 0) || la(t, { dateStyle: "short" }) !== day) continue;
          const h = hourOf(t), a = (d || 0) * Math.PI / 180, q = H[h] = H[h] || { u: 0, v: 0, n: 0, ids: new Set() }; q.u += s * .621371 * Math.sin(a); q.v += s * .621371 * Math.cos(a); q.n++; q.ids.add(id);
        }
      } catch (e) { /* that station is left out */ }
    }));
    const W = {}; for (const [h, q] of Object.entries(H)) if (q.ids.size >= 2) W[h] = { v: Math.hypot(q.u, q.v) / q.n, d: (Math.atan2(q.u, q.v) * 180 / Math.PI + 360) % 360 };
    const off = (w) => w && w.d >= 10 && w.d <= 150 && w.v >= 3, west = (w) => w && w.d >= 200 && w.d <= 330 && w.v >= 3, hh = (h) => `${h % 12 || 12} ${h < 12 ? "am" : "pm"}`;
    el.dataset.w = JSON.stringify(W);
    if ([9, 10, 11].filter((h) => off(W[h])).length < 2) return;
    const last = Math.max(...Object.keys(W).map(Number)), sw = Object.keys(W).map(Number).find((h) => h >= 11 && west(W[h]) && (!W[h + 1] || west(W[h + 1])));
    if (sw != null && west(W[last])) { el.className = "done"; el.innerHTML = `<b>Little Black switched</b> to west around ${hh(sw)}, after an offshore morning.`; }
    else if (last >= 10 && W[last].v < 4) { let c = last; while (W[c - 1] && W[c - 1].v < 4) c--; el.className = ""; el.innerHTML = `<b>Little Black may be switching:</b> calm since about ${hh(c)}, after an offshore morning.`; }
    else return;
    el.hidden = false;
  }
  async function load() {
    $("again").disabled = true; $("when").textContent = "loading wind…";
    try { CFG = CFG || await (await fetch("data/wind_stations.json", { cache: "no-cache" })).json(); } catch (e) { $("when").textContent = "Couldn't load the station list."; $("again").disabled = false; return; }
    const ids = Object.keys(CFG.stations), q = ids.slice(), got = {};
    await Promise.all(Array.from({ length: 8 }, async () => { while (q.length) { const id = q.shift(), r = await one(id); if (r) got[id] = r; } }));
    if (Object.keys(got).length || !Object.keys(OBS).length) OBS = got;
    const open = ids.filter((id) => !CFG.stations[id].note && !spare(id)), A = ids.filter(fresh).map((id) => OBS[id].age).sort((a, b) => a - b);
    $("when").textContent = A.length ? `wind ${A[A.length >> 1]} min old` : "No station readings right now. Try again in a minute.";
    $("wn").textContent = open.filter(fresh).length || open.length; table(); map(); tip(); trend(); $("again").disabled = false; if (LAB) switching();
  }
  $("again").addEventListener("click", load); let rt; window.addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(() => { if (CFG) { map(); trend(); } }, 150); });
  load(); setInterval(() => { if (!document.hidden) load(); }, 10 * 60e3);
})();
