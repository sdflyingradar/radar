/* "Days like this", a button on the day card: for each site worth flying that day (best score first), the flown days with
   the closest weather, in a popup: a short list of flights, their tracks on a map and the height over the day. Data: data/days/<site>.json and data/days/tracks/
   (scripts/history/days_like.py). To add flights, run that script's build step again with more IGC files. */
(function (root) {
  const uv = (dir, sp) => (dir == null || sp == null ? [0, 0] : [-sp * Math.sin(dir * Math.PI / 180), -sp * Math.cos(dir * Math.PI / 180)]);
  const gap = (a, b) => { const A = uv(...a), B = uv(...b); return Math.hypot(A[0] - B[0], A[1] - B[1]); };
  const doy = (d) => { const t = new Date(d + "T12:00Z"); return (t - Date.UTC(t.getUTCFullYear(), 0, 0)) / 864e5; };
  /* [weight, the difference that counts as "one step" apart]; thermal sites and the coastal ridge */
  const W = { top: [.22, 700], prof: [.25, 7], w: [.18, .45], wind: [.15, 5], gust: [.05, 7], wet: [.05, .4], score: [.05, .8], season: [.05, 45] };
  const WR = { wind: [.5, 5], prof: [.2, 8], gust: [.2, 6], season: [.1, 60] };
  /* how alike two days are, 0-100: all the same = 100, everything one step apart = 61 */
  function alike(a, b, ridge) {
    const sd = Math.abs(doy(a.date) - doy(b.date));
    const D = { top: a.top - b.top, w: a.w - b.w, wind: gap(a.wind, b.wind), gust: (a.wind[2] || 0) - (b.wind[2] || 0), wet: a.wet - b.wet,
      score: a.rating - b.rating, season: Math.min(sd, 365 - sd), prof: Math.sqrt(a.prof.reduce((s, p, i) => s + gap(p, b.prof[i]) ** 2, 0) / a.prof.length) };
    let q = 0;
    Object.entries(ridge ? WR : W).forEach(([k, [wt, one]]) => { q += wt * (D[k] / one) ** 2; });
    return Math.round(100 * Math.exp(-q / 2));
  }
  const isRidge = (s) => s === "torrey";
  const ABOVE = [1000, 2000, 3000, 4500];
  /* the day shown: lift and launch wind from the models the radar used, the wind profile from the SkyGram (11 am-2 pm) */
  function today(date, c, hours, launchFt) {
    const M = Object.values(c.diag || {}).filter((g) => g.used && g.top != null && g.w != null && g.wind);
    if (!M.length) return null;
    const mean = (f) => M.reduce((a, g) => a + (f(g) || 0), 0) / M.length;
    const vec = (P) => { const v = P.map((p) => uv(p[0], p[1])), x = v.reduce((a, q) => a + q[0], 0) / v.length, y = v.reduce((a, q) => a + q[1], 0) / v.length;
      return [(Math.atan2(-x, -y) * 180 / Math.PI + 360) % 360, Math.hypot(x, y)]; };
    const aloft = vec(M.map((g) => g.aloft || [0, 0]));
    const at = (wl, z) => { const P = [...wl].sort((a, b) => a[0] - b[0]), i = P.findIndex((p) => p[0] >= z); if (i < 0) return P[P.length - 1].slice(1, 3); if (!i) return P[0].slice(1, 3);
      const a = P[i - 1], b = P[i], q = (z - a[0]) / (b[0] - a[0] || 1), A = uv(a[1], a[2]), B = uv(b[1], b[2]), x = A[0] + q * (B[0] - A[0]), y = A[1] + q * (B[1] - A[1]);
      return [(Math.atan2(-x, -y) * 180 / Math.PI + 360) % 360, Math.hypot(x, y)]; };
    const H = [11, 12, 13, 14].map((h) => hours && hours[h] && hours[h].wl).filter((x) => x && x.length > 1);
    const prof = ABOVE.map((up) => (H.length ? vec(H.map((wl) => at(wl, launchFt + up))) : aloft));
    return { date, rating: c.rating, top: mean((g) => g.top), w: mean((g) => g.w), wind: [...vec(M.map((g) => g.wind)), mean((g) => g.wind[2])], prof, wet: mean((g) => g.wet) };
  }
  /* the 5 closest days, one flight (the longest) each; a day's second flight only to fill up to 3. Under OK % they are greyed */
  const MAX = 5, OK = 70;
  function find(t, days, ridge) {
    const D = days.map((x) => ({ ...x, like: x.date === t.date ? 100 : alike(t, x, ridge), same: x.date === t.date })).sort((a, b) => b.like - a.like);
    const P = D.map((x) => ({ x, fl: [...x.fl].sort((a, b) => b.h - a.h) })), out = P.slice(0, MAX).map((p) => ({ ...p.fl[0], date: p.x.date, like: p.x.like, same: p.x.same, day: p.x }));
    for (const p of P) { if (out.length >= 3) break; if (p.fl[1]) out.push({ ...p.fl[1], date: p.x.date, like: p.x.like, same: p.x.same, day: p.x }); }
    return out.sort((a, b) => b.like - a.like || b.h - a.h);
  }
  root.DaysLike = { alike, today, find, isRidge };
  if (typeof document === "undefined") return;

  const COL = ["#1d6fd8", "#e2570c", "#138a63", "#a13aa0", "#a37a00"];
  const get = (u) => fetch(u).then((r) => { if (!r.ok) throw new Error(u); return r.json(); });
  const C = {}; const once = (u) => (C[u] = C[u] || get(u).catch((e) => { delete C[u]; throw e; }));
  const ft = (v) => (Math.round(v / 100) * 100).toLocaleString("en-US");
  const clock = (s) => { const m = Math.round(s / 60), h = Math.floor(m / 60) % 24; return `${h % 12 || 12}:${String(m % 60).padStart(2, "0")} ${h < 12 ? "am" : "pm"}`; };
  const dur = (h) => (h < 1 ? `${Math.round(h * 60)} min` : `${Math.floor(h)} h ${String(Math.round(h * 60) % 60).padStart(2, "0")}`);
  const dateL = (d) => new Date(d + "T12:00").toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
  const unpack = (j) => { const o = []; let p = [0, 0, 0, 0]; for (let i = 0; i < j.d.length; i += 4) { p = [p[0] + j.d[i], p[1] + j.d[i + 1], p[2] + j.d[i + 2], p[3] + j.d[i + 3]]; o.push({ t: j.t0 + p[0], ll: [p[1] / 1e5, p[2] / 1e5], ft: p[3] }); } return o; };
  const leaflet = () => (C.leaflet = C.leaflet || new Promise((ok, no) => {
    const l = document.createElement("link"); l.rel = "stylesheet"; l.href = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css"; document.head.appendChild(l);
    const s = document.createElement("script"); s.src = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"; s.onload = () => ok(window.L); s.onerror = () => { delete C.leaflet; no(new Error("map")); }; document.head.appendChild(s);
  }));

  let ov = null, map = null;
  const close = (back) => { if (!ov) return; if (map) { map.remove(); map = null; } ov.remove(); ov = null; document.documentElement.style.overflow = ""; if (!back && history.state && history.state.dl) history.back(); };
  window.addEventListener("popstate", () => close(true));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });

  async function open({ d, sites, hours, col }) {
    ov = document.createElement("div"); ov.id = "dlpop";
    const day = new Date(d.date + "T12:00"), old = Date.now() - day > 7 * 864e5 || d.frozen_at && Date.now() - day > 864e5;
    ov.innerHTML = `<div class="dlp-card" role="dialog" aria-label="Days like this"><div class="dlp-hd"><b>Days like ${day.toLocaleDateString("en-US", old ? { month: "short", day: "numeric" } : { weekday: "long" })}</b><button type="button" class="dlp-x" aria-label="Close"><svg viewBox="0 0 14 14" width="14" height="14"><path d="M2.5 2.5 L11.5 11.5 M11.5 2.5 L2.5 11.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div>
      <div class="dlp-tabs" role="tablist"></div><div class="dlp-c"></div>
      <div class="dlp-b"></div></div>`;
    document.body.appendChild(ov); document.documentElement.style.overflow = "hidden"; history.pushState({ dl: 1 }, "");
    const me = ov; let tabs = [];
    ov.addEventListener("click", (e) => {
      if (e.target === ov || e.target.closest(".dlp-x")) { close(); return; }
      const t = e.target.closest("[data-t]"); if (t) show(d, tabs[+t.dataset.t], col);
    });
    /* the sites by their best match, Torrey always last */
    try {
      tabs = (await Promise.all(sites.map(async (s) => {
        const t = today(d.date, d.sites[s.id], hours(s.id, d.date), d.sites[s.id].launch_ft || 0), F = t ? find(t, (await once(`data/days/${s.id}.json`)).days, isRidge(s.id)) : [];
        return { ...s, t, F, like: F.length ? F[0].like : 0 };
      }))).filter((s) => s.F.length).sort((a, b) => isRidge(a.id) - isRidge(b.id) || b.like - a.like);
    } catch (e) { if (ov === me) me.querySelector(".dlp-b").innerHTML = `<p class="dlp-n">The flights didn't load. Close this and try again.</p>`; return; }
    if (ov !== me) return;
    me.querySelector(".dlp-tabs").innerHTML = tabs.map((s, i) => `<button type="button" role="tab" data-t="${i}" class="${s.like < OK ? "dim" : ""}" aria-selected="false"><i style="background:${s.col}"></i>${s.name} <span>${s.like}%</span></button>`).join("");
    if (tabs.length) show(d, tabs[0], col);
  }
  async function show(d, s, col) {
    if (map) { map.remove(); map = null; }
    ov.querySelectorAll("[data-t]").forEach((b) => b.setAttribute("aria-selected", String(b.textContent.startsWith(s.name + " "))));
    const me = document.createElement("div"); me.className = "dlp-b";
    me.innerHTML = `<div class="dlp-l"></div><div class="dlp-r"><div class="dlp-m"></div><div class="dlp-a"></div></div>`;
    ov.querySelector(".dlp-b").replaceWith(me);
    const gone = () => !me.isConnected;
    const list = me.querySelector(".dlp-l"), right = me.querySelector(".dlp-r");
    try {
      const { t, F } = s, ridge = isRidge(s.id);
      ov.querySelector(".dlp-c").innerHTML = "";
      list.innerHTML = F.map((f, i) => `<button type="button" class="dlp-f${f.like < OK && !f.same ? " dim" : ""}" data-i="${i}" style="--c:${COL[i]}"><span class="dlp-s ${f.like >= 85 ? "hi" : f.like >= OK ? "md" : "lo"}">${f.same ? "<em>that day</em>" : `<b>${f.like}</b>%`}</span><span class="dlp-t"><b>${dateL(f.date)}</b>
        <i>${f.off.replace(/^(\d+):(\d+)$/, (_, h, m) => clock(h * 3600 + m * 60))} · ${dur(f.h)}${f.km >= 10 ? ` · ${Math.round(f.km)} km` : ""}</i></span><span class="dlp-h"><b>${ft(f.max)}</b> ft</span><b class="dlp-q" style="background:${col(f.day.rating)}" title="the radar's score that day">${f.day.rating.toFixed(1)}</b></button>`).join("");
      const [L, ...T] = await Promise.all([leaflet(), ...F.map((f) => once(`data/days/tracks/${f.id}.json`).then(unpack))]);
      if (gone()) return;
      map = L.map(right.querySelector(".dlp-m"), { zoomControl: false, attributionControl: true, preferCanvas: false, zoomSnap: .25 });
      map.fitBounds(L.latLngBounds(T[0].map((q) => q.ll)), { padding: [22, 22], maxZoom: 15 });      // layers need a view first
      map.attributionControl.setPrefix(false);
      L.control.zoom({ position: "topright" }).addTo(map);
      L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}", { maxZoom: 17, attribution: "Tiles © Esri, HERE, Garmin, USGS, NOAA" }).addTo(map);
      const lines = T.map((p, i) => { const ll = p.map((q) => q.ll); const g = L.layerGroup([L.polyline(ll, { color: "#fff", weight: 5, opacity: .8, interactive: false }), L.polyline(ll, { color: COL[i], weight: 2.5 }), L.polyline(ll, { color: COL[i], weight: 18, opacity: 0 }).on("click", () => pick(i))]).addTo(map); return { g, ln: g.getLayers(), b: L.latLngBounds(ll) }; });
      const dot = L.circleMarker(T[0][0].ll, { radius: 6, color: "#fff", weight: 2, fillColor: "#111", fillOpacity: 1, interactive: false }).addTo(map);
      const alt = right.querySelector(".dlp-a");
      let sel = -1;
      const pick = (i) => {
        sel = i;
        list.querySelectorAll(".dlp-f").forEach((b, k) => b.setAttribute("aria-pressed", String(k === i)));
        lines.forEach(({ ln, g }, k) => { ln[0].setStyle({ opacity: k === i ? .9 : .35, weight: k === i ? 4.5 : 3.5 }); ln[1].setStyle({ opacity: k === i ? 1 : .45, weight: k === i ? 2.4 : 1.8 }); if (k === i) g.eachLayer((x) => x.bringToFront()); });
        map.fitBounds(lines[i].b, { padding: [22, 22], maxZoom: 15 });
        compare(F[i], COL[i]); drawAlt(T[i], F[i], COL[i]); at(T[i].reduce((m, p, k) => (p.ft > T[i][m].ft ? k : m), 0));
      };
      /* the radar's numbers for the day shown and for the selected flight's day; the second row is coloured by how close */
      const arrow = (w, g) => `<svg viewBox="0 0 10 12" aria-hidden="true" style="transform:rotate(${Math.round(w[0] + 180) % 360}deg)"><path d="M5 0 L9 6 H6.2 V12 H3.8 V6 H1 Z" fill="currentColor"/></svg>${Math.round(w[1])}${g ? `<small>g${Math.round(w[2] || 0)}</small>` : ""}`;
      const C0 = d.sites[s.id], climb = (w) => Math.max(0, (C0.core || 1.4) * w - (C0.sink || 1.1)).toFixed(1), UP = 1;
      const compare = (f, c) => {
        const x = f.day, near = (q) => (q < .7 ? "g" : q < 1.5 ? "y" : "r");
        const K = [["score", (v) => `<b class="dlp-q" style="background:${col(v.rating)}">${v.rating.toFixed(1)}</b>`, Math.abs(t.rating - x.rating) / .8],
          ...(ridge ? [] : [["top ft", (v) => ft(v.top), Math.abs(t.top - x.top) / 700], ["climb m/s", (v) => climb(v.w), Math.abs(t.w - x.w) / .45]]),
          ["launch wind", (v) => arrow(v.wind, true), Math.hypot(gap(t.wind, x.wind) / 5, ((t.wind[2] || 0) - (x.wind[2] || 0)) / 12)], ["wind 2k up", (v) => arrow(v.prof[UP]), gap(t.prof[UP], x.prof[UP]) / 7]];
        const sd = (v) => new Date(v + "T12:00").toLocaleDateString("en-US", { month: "short", day: "numeric" });
        ov.querySelector(".dlp-c").innerHTML = `<table><tr><th></th>${K.map((q) => `<th>${q[0]}</th>`).join("")}</tr><tr><td>${sd(d.date)}</td>${K.map((q) => `<td>${q[1](t)}</td>`).join("")}</tr>
          <tr><td style="color:${c}">${sd(f.date)} <small>’${f.date.slice(2, 4)}</small></td>${K.map((q) => `<td class="${f.same ? "" : near(q[2])}">${q[1](x)}</td>`).join("")}</tr></table>`;
      };
      let geo = null;
      const drawAlt = (p, f, col) => {
        const w = alt.clientWidth, h = alt.clientHeight, x0 = 44, x1 = w - 10, y0 = 24, y1 = h - 20, t0 = p[0].t, t1 = p[p.length - 1].t;
        const rt = ridge ? 0 : f.day.top, hi = Math.ceil((Math.max(rt, ...p.map((q) => q.ft)) + 100) / 500) * 500, lo = Math.floor(Math.min(...p.map((q) => q.ft)) / 500) * 500;
        const X = (v) => x0 + (v - t0) / (t1 - t0 || 1) * (x1 - x0), Y = (v) => y1 - (v - lo) / (hi - lo) * (y1 - y0);
        const sy = [500, 1000, 2000, 2500, 5000].find((q) => (hi - lo) / q <= 4) || 5000, sx = [300, 600, 900, 1800, 3600, 7200].find((q) => (t1 - t0) / q <= Math.max(3, w / 90)) || 7200;
        let o = ""; for (let v = Math.ceil(lo / sy) * sy; v <= hi; v += sy) o += `<line x1="${x0}" x2="${x1}" y1="${Y(v)}" y2="${Y(v)}" stroke="#e7eaee"/><text x="${x0 - 6}" y="${Y(v) + 3.5}" text-anchor="end">${v.toLocaleString("en-US")}</text>`;
        for (let v = Math.ceil(t0 / sx) * sx; v <= t1; v += sx) { const q = X(v); if (q > x0 + 12 && q < x1 - 14) o += `<text x="${q}" y="${h - 5}" text-anchor="middle">${clock(v).replace(/ [ap]m$/, "")}</text>`; }
        const d = p.map((q) => `${X(q.t).toFixed(1)},${Y(q.ft).toFixed(1)}`).join(" L");
        alt.innerHTML = `<svg width="${w}" height="${h}" role="img" aria-label="Height over time">${o}${f.launch_ft > lo && f.launch_ft < hi ? `<line x1="${x0}" x2="${x1}" y1="${Y(f.launch_ft)}" y2="${Y(f.launch_ft)}" stroke="#98a2b3" stroke-dasharray="3 4"/><text x="${x1}" y="${Y(f.launch_ft) - 4}" text-anchor="end">launch</text>` : ""}${rt > lo ? `<line x1="${x0}" x2="${x1}" y1="${Y(rt)}" y2="${Y(rt)}" stroke="#c2410c" stroke-width="1.3" stroke-dasharray="6 4"/><text x="${x0 + 4}" y="${Y(rt) + 12}" style="fill:#c2410c">radar top</text>` : ""}
          <path d="M${d} L${X(t1)},${y1} L${x0},${y1} Z" fill="${col}" opacity=".13"/><path d="M${d}" fill="none" stroke="${col}" stroke-width="2" stroke-linejoin="round"/><line class="cx" y1="${y0}" y2="${y1}" stroke="#111" stroke-width="1"/><circle class="cd" r="4" fill="#111" stroke="#fff" stroke-width="1.5"/><text class="ct" y="14"></text></svg>`;
        geo = { X, Y, x0, x1, t0, t1, w };
      };
      const at = (k) => {
        const q = T[sel][k], x = geo.X(q.t), e = (c) => alt.querySelector(c), tx = e(".ct");
        e(".cx").setAttribute("x1", x); e(".cx").setAttribute("x2", x); e(".cd").setAttribute("cx", x); e(".cd").setAttribute("cy", geo.Y(q.ft));
        tx.textContent = `${clock(q.t)} · ${(Math.round(q.ft / 10) * 10).toLocaleString("en-US")} ft`;
        tx.setAttribute("x", Math.max(geo.x0 + 50, Math.min(geo.x1 - 50, x))); tx.setAttribute("text-anchor", "middle"); dot.setLatLng(q.ll); dot.bringToFront();
      };
      const near = (e) => { const v = geo.t0 + Math.max(0, Math.min(1, (e.clientX - alt.getBoundingClientRect().left - geo.x0) / (geo.x1 - geo.x0))) * (geo.t1 - geo.t0), p = T[sel]; let k = 0; while (k < p.length - 1 && p[k].t < v) k++; at(k); };
      alt.addEventListener("pointerdown", (e) => { alt.setPointerCapture(e.pointerId); near(e); });
      alt.addEventListener("pointermove", (e) => { if (e.pointerType === "mouse" || e.buttons) near(e); });
      list.addEventListener("click", (e) => { const b = e.target.closest(".dlp-f"); if (b) pick(+b.dataset.i); });
      pick(0);
    } catch (e) { console.error(e); if (!gone()) { list.insertAdjacentHTML("beforeend", `<p class="dlp-n">The flights didn't load. Close this and try again.</p>`); } }
  }

  /* the button: on days with a site scored 2.5 or better; the popup has every site from 2.0 with flights on file */
  const ASK = {}, GOOD = 2.45, SHOW = 1.95; let HAVE = null;
  /* every site with flights on file, however poor the match: the percentage says so */
  const fits = (k) => { const l = ASK[k].all.filter((x) => HAVE.includes(x.id)); return l.length && l[0].rating >= GOOD ? l : null; };
  get("data/days/sites.json").then((ids) => { HAVE = ids; document.querySelectorAll(".dl-b").forEach((b) => { b.hidden = !fits(b.dataset.dl); }); }).catch(() => {});
  /* sites: [{ id, name, rating, col }] of the day; hours(id, date): that day's SkyGram hours, if there are any */
  root.daysLikeButton = (d, sites, hours, col) => {
    const all = sites.filter((x) => x.rating >= SHOW).sort((a, b) => b.rating - a.rating);
    ASK[d.date] = { d, all, hours, col };
    return `<button type="button" class="dl-b" data-dl="${d.date}"${HAVE && fits(d.date) ? "" : " hidden"}><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3.2a4.8 4.8 0 1 1-4.5 3.1M3 3v3.5h3.5M8 5.3V8l2 1.3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>Days like this</button>`;
  };
  /* before the card's own handler, so the tap doesn't also open or close the day */
  document.addEventListener("click", (e) => {
    const b = e.target.closest && e.target.closest(".dl-b"); if (!b) return;
    e.preventDefault(); e.stopPropagation();
    const a = ASK[b.dataset.dl]; if (!ov) open({ ...a, sites: fits(b.dataset.dl) });
  }, true);
})(typeof window === "undefined" ? globalThis : window);
