/* "Days like this": the past days (2021 on, HRRR archive) whose weather at this site was closest to the day shown, and
   what the flights we have did on them. Each row links to XContest's flights of that day around the launch.
   Needs data/days/<site>.json (scripts/history/days_like.py). */
(function (root) {
  const uv = (dir, sp) => (dir == null || sp == null ? [0, 0] : [-sp * Math.sin(dir * Math.PI / 180), -sp * Math.cos(dir * Math.PI / 180)]);
  const doy = (d) => { const t = new Date(d + "T12:00Z"); return (t - Date.UTC(t.getUTCFullYear(), 0, 0)) / 864e5; };
  /* how far apart two days are: 1 in any term is a difference a pilot would notice */
  function dist(a, b, ridge) {
    const A = uv(a.dir, a.mph), B = uv(b.dir, b.mph), C = uv(a.ad, a.am), D = uv(b.ad, b.am);
    let s = ((A[0] - B[0]) ** 2 + (A[1] - B[1]) ** 2) / 25 + (((a.gust || 0) - (b.gust || 0)) / 6) ** 2 + (((a.wet || 0) - (b.wet || 0)) / 0.3) ** 2;
    const sd = Math.abs(doy(a.date) - doy(b.date)), se = Math.min(sd, 365 - sd) / 75;
    s += se * se * 0.5;
    if (!ridge) s += ((a.top - b.top) / 700) ** 2 + ((a.w - b.w) / 0.4) ** 2 + ((C[0] - D[0]) ** 2 + (C[1] - D[1]) ** 2) / 49;
    return Math.sqrt(s);
  }
  const row = (r) => ({ date: r[0], rating: r[1], top: r[2], w: r[3], dir: r[4], mph: r[5], gust: r[6], ad: r[7], am: r[8], wet: r[9], gain: r[10], hours: r[11], km: r[12], n: r[13] || 0 });
  /* the day shown, from the models the radar used for it */
  function today(date, c) {
    const M = Object.values(c.diag || {}).filter((g) => g.used && g.top != null && g.w != null && g.wind);
    if (!M.length) return null;
    const mean = (f) => M.reduce((a, g) => a + (f(g) || 0), 0) / M.length;
    const vec = (f) => { const v = M.map((g) => uv(f(g)[0], f(g)[1])), x = v.reduce((a, q) => a + q[0], 0) / M.length, y = v.reduce((a, q) => a + q[1], 0) / M.length;
      return [(Math.atan2(-x, -y) * 180 / Math.PI + 360) % 360, Math.hypot(x, y)]; };
    const W = vec((g) => g.wind), L = vec((g) => g.aloft || [0, 0]);
    return { date, top: mean((g) => g.top), w: mean((g) => g.w), dir: W[0], mph: W[1], gust: mean((g) => g.wind[2]), ad: L[0], am: L[1], wet: mean((g) => g.wet) };
  }
  const CLOSE = 1.5, FAIR = 2.5;
  function find(t, days, ridge) {
    const all = days.filter((x) => x.date !== t.date).map((x) => ({ ...x, d: dist(t, x, ridge) })).sort((a, b) => a.d - b.d);
    return { flown: all.filter((x) => x.n && x.d < FAIR).slice(0, 4), near: all.filter((x) => !x.n && x.d < FAIR).slice(0, 5) };
  }
  root.DaysLike = { dist, row, today, find, CLOSE, FAIR };
  if (typeof document === "undefined") return;

  const CACHE = {};
  const load = (s) => (CACHE[s] = CACHE[s] || fetch(`data/days/${s}.json`).then((r) => { if (!r.ok) throw 0; return r.json(); }).then((j) => j.days.map(row)).catch((e) => { delete CACHE[s]; throw e; }));
  const k = (v) => Math.round(v / 100) * 100;
  const ft = (v) => k(v).toLocaleString("en-US");
  const day = (d) => { const t = new Date(d + "T12:00"); return `${t.toLocaleDateString("en-US", { month: "short", day: "numeric" })} <i>’${d.slice(2, 4)}</i>`; };
  const arrow = (dir, mph) => (mph < 1 ? "calm" : `<svg viewBox="0 0 10 12" aria-hidden="true" style="transform:rotate(${Math.round(dir + 180) % 360}deg)"><path d="M5 0 L9 6 H6.2 V12 H3.8 V6 H1 Z" fill="currentColor"/></svg>${Math.round(mph)}`);
  const match = (d) => { const n = d < CLOSE ? 3 : d < 2 ? 2 : 1; return `<span class="dl-m" title="${["", "loose", "fair", "close"][n]} match">${[1, 2, 3].map((q) => `<i class="${q <= n ? "on" : ""}"></i>`).join("")}</span>`; };
  const xc = (d, s) => { const [y, m, q] = d.split("-"); return `https://www.xcontest.org/world/en/flights-search/?list[sort]=pts&list[dir]=down&filter[point]=${s.lon.toFixed(4)}+${s.lat.toFixed(4)}&filter[radius]=8000&filter[mode]=START&filter[date_mode]=dmy&filter[date]=${q}.${m}.${y}`; };
  const line = (x, s, ridge, col) => `<tr class="${x.n ? "fl" : ""}"><td>${match(x.d)}</td><td class="dl-d">${day(x.date)}</td><td><b class="dl-r" style="background:${col(x.rating)}">${x.rating.toFixed(1)}</b></td>
    ${ridge ? "" : `<td class="dl-t">${ft(x.top)}</td>`}<td class="dl-w">${arrow(x.dir, x.mph)}</td>
    <td class="dl-f">${x.n ? `<span class="dl-g"><b>${ridge ? "" : x.gain < 150 ? "sledder" : `+${ft(x.gain)} ft`}</b> ${x.hours < 1 ? `${Math.round(x.hours * 60)} min` : `${x.hours.toFixed(1)} h`}</span>` : ""}${s.lat ? `<a href="${xc(x.date, s)}" target="_blank" rel="noopener" title="That day's flights on XContest"><span>XC </span>↗</a>` : ""}</td></tr>`;
  const panel = (t, days, s, col) => {
    const ridge = s.style === "ridge" || s.id === "torrey", r = find(t, days, ridge), L = (a) => a.map((x) => line(x, s, ridge, col)).join("");
    if (!r.flown.length && !r.near.length) return `<p class="dl-n">No past day comes close: an unusual one.</p>`;
    const g = r.flown.map((x) => x.gain).sort((a, b) => a - b), md = g.length > 1 ? (g[Math.floor((g.length - 1) / 2)] + g[Math.ceil((g.length - 1) / 2)]) / 2 : null;
    const cols = ridge ? 5 : 6;
    return `<table><thead><tr><th></th><th></th><th>score</th>${ridge ? "" : '<th class="dl-t">top ft</th>'}<th>wind</th><th></th></tr></thead><tbody>
      ${r.flown.length ? `<tr class="dl-h"><td colspan="${cols}">Flown${md != null && !ridge ? ` · typically +${ft(md)} ft over launch` : ""}</td></tr>${L(r.flown)}` : ""}
      ${r.near.length ? `<tr class="dl-h"><td colspan="${cols}">${r.flown.length ? "Also close, no flight on file" : "Closest days, no flight on file"}</td></tr>${L(r.near)}` : ""}</tbody></table>`;
  };
  /* the button goes at the end of every opened site-day; what it needs is kept here until it is tapped */
  const ASK = {};
  root.daysLikeButton = (d, s, col) => {
    const key = `${d.date}|${s.id}`;
    ASK[key] = { d, s, col };
    return `<div class="dsec dlk"><button type="button" class="dl-b" data-dl="${key}" aria-expanded="false"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3.2a4.8 4.8 0 1 1-4.5 3.1M3 3v3.5h3.5M8 5.3V8l2 1.3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>Days like this</button><div class="dl-p" hidden></div></div>`;
  };
  document.addEventListener("click", async (e) => {
    const b = e.target.closest && e.target.closest(".dl-b");
    if (!b) return;
    const p = b.nextElementSibling, open = b.getAttribute("aria-expanded") === "true";
    b.setAttribute("aria-expanded", String(!open)); p.hidden = open;
    if (open || p.dataset.done) return;
    const { d, s, col } = ASK[b.dataset.dl];
    p.innerHTML = `<p class="dl-n">Looking through 6 years…</p>`;
    try {
      const t = today(d.date, d.sites[s.id]), days = await load(s.id);
      p.innerHTML = t ? panel(t, days, s, col) : `<p class="dl-n">Not enough data for this day.</p>`; p.dataset.done = 1;
    } catch (err) { p.innerHTML = `<p class="dl-n">Past days didn't load. Tap again.</p>`; b.setAttribute("aria-expanded", "false"); }
  });
})(typeof window === "undefined" ? globalThis : window);
