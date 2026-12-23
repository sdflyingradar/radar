/* Wind now: raw readings of the exposed stations (data/wind_stations.json), used by live.html */
(() => {
  const $ = (id) => document.getElementById(id), COL = { g: "#2f9e58", y: "#e0a100", r: "#d6402f", n: "#98a2b3" };
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  /* 0 light, 1 getting strong, 2 too windy: by the steady wind or the gusts, whichever is worse */
  const lev = (o, k) => { const l = CFG.launches[k] || { lim: [9, 12], gust: [18, 25] }, n = (v, [a, b]) => (v == null ? 0 : (v = Math.round(v)) >= b ? 2 : v >= a ? 1 : 0); return "gyr"[Math.max(n(o.mph, l.lim), n(o.gust, l.gust))]; };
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
  function table() {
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
  const pillWidth = (nm, val, phone) => { const [m, g] = val.split("g"); return Math.ceil((phone ? 32 : 39) + Math.max(wide(nm, phone ? 9.5 : 11, 600), wide(m, phone ? 16 : 19, 750) + (g ? wide("g" + g, phone ? 11.5 : 13.5, 650) + 1 : 0))); };
  function pill(id, s, o, val, old, [x, y], w, h, phone) {
    const L = old ? "n" : lev(o, home(id)), on = sel === id, f = (v) => v.toFixed(1), c = COL[L], nm = esc(s.short || s.name);
    const n1 = phone ? 9.5 : 11, n2 = phone ? 16 : 19, n3 = phone ? 11.5 : 13.5, bw = phone ? 19 : 23, [m, g] = val.split("g");
    const T = { a: { bg: "#fff", nm: "#667085", v: "#0f172a", g: "#475467" }, b: { bg: c, nm: "#fff", v: "#fff", g: "#fff" }, c: { bg: "#0f172a", nm: "#a8b3c4", v: "#fff", g: { g: "#6ee7a0", y: "#ffd24a", r: "#ff8a7a", n: "#cbd5e1" }[L] } }[STYLE];
    const ac = STYLE === "a" ? (L === "y" ? "#3d2c00" : "#fff") : STYLE === "b" ? "#fff" : T.g, tx = x + bw + (phone ? 5 : 6);
    return `<g data-id="${id}" style="cursor:pointer" tabindex="0" role="button" aria-label="${esc(s.name)}, ${val} mph" filter="url(#sh)"><rect x="${f(x)}" y="${f(y)}" width="${w}" height="${h}" rx="8" fill="${T.bg}"/>`
      + (STYLE === "a" ? `<path d="M${f(x + 8)} ${f(y)}h${bw - 8}v${h}h${8 - bw}a8 8 0 0 1-8-8v${16 - h}a8 8 0 0 1 8-8z" fill="${c}"/>` : "")
      + (o.dir == null || old ? "" : `<path d="M0 7.5L5.5-6L0-3L-5.5-6Z" fill="${ac}" transform="translate(${f(x + bw / 2 + (STYLE === "a" ? 0 : 2))} ${f(y + h / 2)}) rotate(${o.dir.toFixed(0)}) scale(${phone ? 1 : 1.2})"/>`)
      + `<text x="${f(tx)}" y="${f(y + (phone ? 11.5 : 14))}" font-size="${n1}" font-weight="600" fill="${T.nm}">${nm}</text>`
      + `<text x="${f(tx)}" y="${f(y + h - (phone ? 5.5 : 6.5))}" font-size="${n2}" font-weight="750" letter-spacing="-.3" fill="${T.v}">${m}${g ? `<tspan font-size="${n3}" font-weight="650" fill="${T.g}"${o.gAge ? ' opacity=".62"' : ""} dx="1">g${g}</tspan>` : ""}</text>`
      + `<rect x="${f(x)}" y="${f(y)}" width="${w}" height="${h}" rx="8" fill="none" stroke="${on ? "#111827" : STYLE === "a" ? "#cfd6df" : "#fff"}" stroke-width="${on ? 2.2 : 1}"/></g>`;
  }
  function map() {
    const W = Math.min(720, Math.max(360, $("wmap").clientWidth)), phone = W < 520, la0 = 32.40, la1 = 34.02, lo0 = -117.52, lo1 = -116.36, cla = (la0 + la1) / 2, cl = Math.cos(cla * Math.PI / 180);
    const H = Math.round(W * (la1 - la0) / ((lo1 - lo0) * cl)), F = basemapFrame(lo0, lo1, cla, W, H), X = F.X, Y = F.Y, f = (v) => v.toFixed(1), o = [];
    o.push(`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Map of the wind stations" style="font-variant-numeric:tabular-nums" font-family="Inter,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"><defs><filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="1.2" stdDeviation="1.4" flood-color="#0f172a" flood-opacity=".28"/></filter></defs><rect width="${W}" height="${H}" fill="#eef2ee"/>`, basemapTiles(F, W, H), `<rect width="${W}" height="${H}" fill="#f6f8fa" opacity=".62" pointer-events="none"/>`);
    const boxes = [], hit = (b) => b[0] < 2 || b[1] < 2 || b[0] + b[2] > W - 2 || b[1] + b[3] > H - 17 || boxes.some((q) => b[0] < q[0] + q[2] + 3 && b[0] + b[2] + 3 > q[0] && b[1] < q[1] + q[3] + 3 && b[1] + b[3] + 3 > q[1]);
    const fs = phone ? 11 : 12.5, L = Object.values(CFG.launches).map((l) => ({ ...l, x: X(l.lon), y: Y(l.lat), sensor: l.ref.some((id) => CFG.stations[id].sensor && OBS[id]) }));
    L.forEach((l) => boxes.push([l.x - 6, l.y - 7, 12, 12]));
    L.forEach((l) => { const w = l.sensor ? 0 : l.name.length * fs * .6; let b; for (const c of [[9, -8], [-w - 9, -8], [-w / 2, 8], [-w / 2, -24], [9, 6], [-w - 9, 6]]) { b = [l.x + c[0], l.y + c[1], w, 15]; if (!hit(b)) break; } if (w) boxes.push(b); l.b = b; });
    const lines = [], pills = [];
    const ph = phone ? 32 : 38;
    Object.entries(CFG.stations).filter(([id]) => OBS[id] && !spare(id)).sort((a, b) => (b[1].first || 0) - (a[1].first || 0) || b[1].lat - a[1].lat).forEach(([id, s]) => {
      const x = X(s.lon), y = Y(s.lat), ob = OBS[id], old = !fresh(id), val = old ? "–" : say(ob), pw = pillWidth(s.short || s.name, val, phone);
      let b = null; for (const r of [0, 20, 30, 40, 52, 66, 82]) { for (let a = 0; a < 16; a++) { const q = [x + Math.cos(a * Math.PI / 8) * r * 1.3 - pw / 2, y + Math.sin(a * Math.PI / 8) * r - ph / 2, pw, ph]; if (!hit(q)) { b = q; break; } if (!r) break; } if (b) break; }
      b = b || [x - pw / 2, y - ph / 2, pw, ph]; boxes.push(b);
      const cx = b[0] + pw / 2, cy = b[1] + ph / 2;
      if (Math.hypot(cx - x, cy - y) > 9) lines.push(`<path d="M${f(x)} ${f(y)}L${f(cx)} ${f(cy)}" stroke="#475467" stroke-width="1"/><circle cx="${f(x)}" cy="${f(y)}" r="2.4" fill="#475467"/>`);
      pills.push(pill(id, s, ob, val, old, b, pw, ph, phone));
    });
    o.push(lines.join(""));
    L.forEach((l) => o.push(`<path d="M${f(l.x)} ${f(l.y - 7)}l6 11h-12z" fill="#5b21b6" stroke="#fff" stroke-width="1.4"/><text x="${f(l.b[0])}" y="${f(l.b[1] + 11.5)}" font-size="${fs}" font-weight="700" fill="#5b21b6" stroke="#fff" stroke-width="3" paint-order="stroke">${l.sensor ? "" : esc(l.name)}</text>`));
    o.push(pills.join(""), basemapAttr(H), "</svg>"); $("wmap").innerHTML = o.join("");
  }
  function tip() {
    const s = CFG.stations[sel], b = OBS[sel]; if (!s || !b) return;
    $("tip").innerHTML = `<b>${esc(s.sensor ? CFG.launches[home(sel)].name + " " + s.name : s.name)}</b> (${s.ft.toLocaleString()} ft): ${b.dir == null ? "" : comp(b.dir) + " "}${say(b)} mph · ${b.age} min old${b.gAge ? `, gusts ${b.gAge}` : ""}`;
  }
  const pick = (e) => { const g = e.target.closest && e.target.closest("g[data-id]"); if (g) { sel = g.dataset.id; map(); tip(); } };
  $("wmap").addEventListener("click", pick); $("wmap").addEventListener("keydown", (e) => { if (e.key === "Enter") pick(e); });
  async function load() {
    $("again").disabled = true; $("when").textContent = "loading wind…";
    try { CFG = CFG || await (await fetch("data/wind_stations.json", { cache: "no-cache" })).json(); } catch (e) { $("when").textContent = "Couldn't load the station list."; $("again").disabled = false; return; }
    const ids = Object.keys(CFG.stations), q = ids.slice(), got = {};
    await Promise.all(Array.from({ length: 8 }, async () => { while (q.length) { const id = q.shift(), r = await one(id); if (r) got[id] = r; } }));
    if (Object.keys(got).length || !Object.keys(OBS).length) OBS = got;
    const A = ids.filter(fresh).map((id) => OBS[id].age).sort((a, b) => a - b);
    $("when").textContent = A.length ? `wind ${A[A.length >> 1]} min old` : "No station readings right now. Try again in a minute.";
    $("wn").textContent = A.length || ids.length; table(); map(); tip(); $("again").disabled = false;
  }
  $("again").addEventListener("click", load); let rt; window.addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(() => CFG && map(), 150); });
  load(); setInterval(() => { if (!document.hidden) load(); }, 10 * 60e3);
})();
