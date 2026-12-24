/* County lapse rate from the checked stations; draws lapse.html in full and the lapse part of live.html */
(() => {
  /* ---- profiles: height bands of three or more stations (NWS ids), low to high ---- */
  /* one lapse rate for the county: every station checked against aircraft and balloon air (data/lapse_corr.json),
     only the reliable ones used, each with its time-of-day offset removed. Regions were tested and gave the same
     lapse rate (east and north within 0.1-0.2 °C per 1,000 ft; the west only noisier), so the county line it is. */
  const P = {
    county: { short: "County", name: "SD County", site: "lb", base: 1000, launches: ["torrey", "lb", "blossom", "whalesv", "otay", "horse", "laguna"], lz: [["LB / Blossom LZ", 725]], region: null, bands: [], keepAll: true },
  };
  /* launches (name, lat, lon, ft) from sites.json, and the stations' names and positions (from the station inventory) */
  /* Little Black has three launches (pilots call them the 300, 500 and 800: feet over the LZ); here, like every other site, by height above sea level */
  const LAUNCH = { lb: ["Little Black", 32.988, -117.122, 1050, [["LB", 1050], ["LB", 1250], ["LB", 1550]]], blossom: ["Blossom", 32.877, -116.848, 1500], whalesv: ["Whale's V", 32.645, -116.887, 1600],
    otay: ["Otay", 32.574, -116.894, 1550], horse: ["Horse", 32.775, -116.477, 4540], laguna: ["Laguna", 32.934, -116.482, 5630], torrey: ["Torrey", 32.890, -117.252, 300] };
  const STN = {"ANESD":["Alpine",32.827,-116.773,1801],"ARHSD":["Archie Moore",33.04,-116.959,1506],"AVYSD":["Anderson Valley",32.865,-116.748,2684],"BLUSD":["Blue Sky",33.015,-117.005,797],"BMRSD":["Black Mountain Ranch",32.995,-117.133,659],"BNASD":["Barona",32.934,-116.876,1316],"BVDC1":["Mission Valley",32.783,-117.136,299],"BVYSD":["Blossom Valley",32.868,-116.843,1168],"COCSD":["Los Coches",32.851,-116.896,751],"CSTSD":["Crest",32.812,-116.854,1483],"CTMSD":["Corte Madera",32.783,-116.55,4009],"DCOSD":["Descanso",32.855,-116.601,3498],"DDHSD":["Del Dios Highway",33.037,-117.165,308],"DDSSD":["Del Dios South",33.059,-117.122,495],"DEHSD":["Dehesa",32.787,-116.835,761],"DHVSD":["Deerhorn Valley",32.687,-116.762,2392],"DZRSD":["Dulzura",32.615,-116.758,1450],"ECJSD":["El Cajon",32.795,-116.973,436],"ELMSD":["El Monte Road",32.867,-116.896,436],"EUCSD":["Eucalyptus Hills",32.875,-116.932,758],"GTYSD":["Guatay",32.855,-116.574,3904],"GVYSD":["Green Valley",32.909,-116.575,3983],"HARSD":["Harbison Canyon",32.822,-116.829,991],"HDMSD":["Hodges Dam",33.043,-117.135,417],"HF004":["Little Black launch",32.982,-117.117,1558],"HP030":["Los Pinos",32.735,-116.578,4807],"HVLSD":["High Valley",32.997,-116.992,1447],"HVWSD":["Highland Valley West",33.067,-116.99,1142],"HVYSD":["Highland Valley",33.029,-116.936,1365],"IMTSD":["Iron Mountain Trail",32.976,-116.973,1611],"JAMSD":["Jamul",32.714,-116.87,1040],"KMYF":["Montgomery Field",32.814,-117.136,420],"KNKX":["Miramar MCAS/Mitscher Field A",32.868,-117.142,479],"KRNM":["Ramona, Ramona Airport",33.038,-116.916,1391],"KSDM":["Brown Field Fieldrt",32.575,-116.993,538],"KSEE":["Gillespie Field Airport",32.827,-116.974,364],"LAGSD":["Laguna",32.845,-116.472,5036],"LCMSD":["Lake Cuyamaca",32.997,-116.595,4800],"LFRSD":["Lucky Five Ranch",32.933,-116.528,4751],"LJAC1":["La Jolla",32.867,-117.258,0],"LJHSD":["La Jolla Heights",32.844,-117.24,427],"LLDSD":["Loveland",32.808,-116.789,1818],"LOGSD":["Longs Gulch",32.96,-116.875,1673],"MADSD":["Maderas",33.041,-117.03,623],"MIGSD":["San Miguel",32.685,-116.981,489],"MLGC1":["Mt. Laguna",32.881,-116.429,5738],"MLGSD":["Mt. Laguna",32.878,-116.424,5775],"MPEC1":["Camp Elliott",32.859,-117.106,538],"MPESD":["Camp Elliott",32.852,-117.119,443],"MSDSD":["Mt. Soledad",32.814,-117.241,335],"MVNSD":["Mission Valley North",32.781,-117.138,262],"MWGSD":["Mt. Woodson Golf Club",33.017,-116.972,1706],"NDCSD":["North Descanso",32.883,-116.647,3379],"OLVSD":["Olivenhain",33.08,-117.13,1168],"OMBSD":["Otay Mesa Border",32.558,-116.9,568],"OTMSD":["Otay Mountain",32.599,-116.843,3360],"OTYC1":["Otay Mountain",32.601,-116.841,3284],"OTYSD":["Otay",32.72,-116.928,866],"PIVSD":["Pine Valley",32.817,-116.521,3957],"POWSD":["Poway",32.982,-117.04,751],"PSQC1":["San Pasqual",33.091,-117.012,256],"PTZSD":["Peutz Valley",32.859,-116.768,1591],"PVDSD":["Palo Verde",32.813,-116.734,1834],"PWRSD":["Power Ranch",32.9,-116.867,1601],"RIOSD":["Rios Canyon",32.843,-116.881,659],"RODB1":["Presa  Abelardo L Rodriguez",32.614,-116.908,732],"RPQSD":["Rancho Penasquitos",32.972,-117.117,830],"SDRSD":["San Dieguito River",33.023,-117.169,249],"SQTSD":["Sequan Truck Trail",32.798,-116.779,1828],"SRHSD":["Sunrise Highway",32.808,-116.508,4019],"SVCSD":["San Vicente",32.912,-116.952,532],"SWRSD":["Sweetwater River",32.832,-116.628,3412],"SYCSD":["Sycamore Canyon",32.915,-117.03,1020],"TAVSD":["Tavern",32.846,-116.786,1824],"TCNSD":["Tecolote Canyon",32.791,-117.184,282],"VGDSD":["Viejas Grade",32.864,-116.662,3238],"VICSD":["Victoria",32.846,-116.752,2320],"VJSSD":["Viejas",32.845,-116.706,2336],"VMTSD":["Viejas Mtn Trail",32.854,-116.742,2644],"WALSD":["West Alpine",32.83,-116.8,1578],"WCVSD":["Wisecarver",32.733,-116.762,2530],"WRBSD":["West Rancho Bernardo",33.031,-117.122,745],"PAUSD":["Pauma Valley",33.371,-117.079,413],"PZAC1":["Pala",33.361,-117.106,456],"MCNSD":["Marion Canyon",33.369,-117.04,699],"PMASD":["Pauma",33.312,-117.004,745],"RCESD":["Rincon Central",33.271,-116.946,892],"RCRSD":["Rincon Reservation",33.251,-116.957,925],"KCKSD":["Keyes Creek",33.313,-117.086,1024],"PCKSD":["Pauma Creek",33.329,-116.981,1030],"RINSD":["Rincon",33.288,-116.956,1060],"ROVSD":["Rim of the Valley",33.286,-116.987,1663],"CGDSD":["Cole Grade",33.285,-117.016,1690],"CVYSD":["Cool Valley",33.265,-116.994,1801],"NHGSD":["Nate Harrison Grade",33.322,-116.962,1814],"FTVSD":["Fruitvale",33.256,-116.982,1828],"LHCSD":["Lower Hellhole Canyon",33.22,-116.959,1847],"GURSD":["Guejito Ranch",33.167,-116.955,1923],"HHCSD":["Hellhole Canyon",33.224,-116.924,2001],"PMTSD":["Paradise Mountain",33.203,-116.93,2215],"POMSD":["Poomacha",33.276,-116.873,2471],"CCRSD":["Cuca Ranch",33.301,-116.913,2539],"DIASD":["Diamond Hill",33.286,-116.871,2690],"MGDSD":["Mesa Grande",33.168,-116.759,3343],"HP016":["Big Black Mountain",33.16,-116.808,3993],"HP004":["Mesa Grande",33.188,-116.761,4282],"HP014":["Boucher Hill",33.335,-116.92,5414],"PAMSD":["Mt. Palomar",33.352,-116.863,5486],"PAMC1":["Palomar",33.352,-116.863,5486],"CLNSD":["Crestline",33.308,-116.855,5551]};
  let CORR = null;
  const CUTS = [0, 350, 700, 1000, 1300, 1600, 1900, 2300, 2800, 3500, 4300, 5200, 7000];
  function buildBands() {
    const st = (CORR && CORR.stations) || {};
    for (const p of Object.values(P)) {
      const mine = Object.keys(STN).filter((id) => st[id] && (p.region == null || st[id].region === p.region));
      const ok = mine.filter((id) => st[id].keep);
      p.dropped = mine.filter((id) => !st[id].keep);
      p.bands = CUTS.slice(1).map((c, i) => ok.filter((id) => STN[id][3] >= CUTS[i] && STN[id][3] < c)).filter((b) => b.length);
    }
  }
  /* a station's offset from the free air at its height for this local hour (9 am-5 pm measured; nearest hour otherwise) */
  const offAt = (id, time) => {
    const e = CORR && CORR.stations[id]; if (!e || !e.off) return 0;
    const h = +new Intl.DateTimeFormat("en-US", { hour: "numeric", hourCycle: "h23", timeZone: "America/Los_Angeles" }).format(new Date(time));
    const mo = new Intl.DateTimeFormat("en-US", { month: "numeric", timeZone: "America/Los_Angeles" }).format(new Date(time));
    const k = String(Math.min(17, Math.max(9, h)));
    const o = (e.offm && e.offm[mo]) || e.off;      /* this month's offsets when the check has them, else all months */
    return o[k] != null ? o[k] : (e.off[k] != null ? e.off[k] : 0);
  };
  const NAMES = Object.fromEntries(Object.entries(STN).map(([k, v]) => [k, v[0]]));
  const FT = 3.28084, MAXAGE = 90 * 60e3, OUT_C = 2.0;
  /* lapse rate (°C lost per 1,000 ft) -> class, colour, words; the radar's score colours, red = bad to blue = great */
  const LR = [
    [-99, 0, "inv", "#d8402f", "inversion"], [0, 1.5, "stab", "#f0991e", "stable"], [1.5, 2.3, "weak", "#e6cb2e", "weak"],
    [2.3, 2.9, "good", "#3aa457", "good"], [2.9, 99, "strong", "#2f7fcf", "strong"]];
  const lrc = (x) => LR.find((r) => x >= r[0] && x < r[1]) || LR[0];
  const ink = (c) => `color-mix(in srgb, ${c} 80%, #4a2a00)`;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const med = (a) => { const b = [...a].sort((x, y) => x - y), n = b.length; return n ? (n % 2 ? b[(n - 1) / 2] : (b[n / 2 - 1] + b[n / 2]) / 2) : null; };
  const mock = /[?&]mock\b/.test(location.search);
  let cur = "county";
  try { cur = localStorage.getItem("lapseTab") || cur; } catch (e) {}
  cur = "county";

  /* ---- data: the latest observation of each station, straight from the NWS (cached for 5 minutes) ---- */
  const OBS = {}; let MOCK = null;
  async function getObs(id) {
    const c = OBS[id];
    if (c && Date.now() - c.at < 5 * 60e3) return c.v;
    let v = null;
    try {
      if (mock) {
        MOCK = MOCK || await (await fetch("scripts/lab/lapse_mock.json")).json();
        const m = MOCK[id];
        v = m && m.t != null ? { t: m.t, e: m.e, time: Date.now() - 20 * 60e3, name: id } : null;
      } else {
        const ctl = new AbortController(), to = setTimeout(() => ctl.abort(), 15000);
        const r = await fetch(`https://api.weather.gov/stations/${id}/observations/latest`, { signal: ctl.signal, headers: { Accept: "application/geo+json" } });
        clearTimeout(to);
        if (r.ok) {
          let p = (await r.json()).properties || {};
          /* airports often post a short special report without temperature: then the newest of the last few with one */
          if (p.temperature == null || p.temperature.value == null) {
            const r2 = await fetch(`https://api.weather.gov/stations/${id}/observations?limit=6`, { headers: { Accept: "application/geo+json" } });
            if (r2.ok) { const f = ((await r2.json()).features || []).map((x) => x.properties).find((q) => q.temperature && q.temperature.value != null); if (f) p = f; }
          }
          const t = p.temperature && p.temperature.value, e = p.elevation && p.elevation.value;
          if (t != null && e != null) v = { t, e, time: Date.parse(p.timestamp) };
        }
      }
    } catch (e) { v = null; }
    OBS[id] = { at: Date.now(), v };
    return v;
  }
  const PREV = {};
  async function getPrev(id, t0) {
    const k = `${id}@${t0}`; if (k in PREV) return PREV[k];
    let v = null;
    try {
      const iso = (ms) => new Date(ms).toISOString().replace(/\.\d+Z$/, "Z");
      const r = await fetch(`https://api.weather.gov/stations/${id}/observations?start=${iso(t0 - 100 * 60e3)}&end=${iso(t0 - 45 * 60e3)}&limit=3`, { headers: { Accept: "application/geo+json" } });
      if (r.ok) { const f = ((await r.json()).features || []).map((x) => x.properties).find((q) => q.temperature && q.temperature.value != null); if (f) v = { t: f.temperature.value, time: Date.parse(f.timestamp) }; }
    } catch (e) { v = null; }
    return (PREV[k] = v);
  }
  async function pool(ids, n, fn) {
    const out = {}; let k = 0;
    await Promise.all(Array.from({ length: n }, async () => { while (k < ids.length) { const id = ids[k++]; out[id] = await fn(id); } }));
    return out;
  }

  /* ---- bands: median of the fresh stations, outliers out ---- */
  function bandsOf(prof, obs) {
    const now = Date.now();
    return prof.bands.map((ids) => {
      const st = ids.map((id) => ({ id, o: obs[id] })).filter((x) => x.o && now - x.o.time <= MAXAGE);
      if (!st.length) return null;
      const m0 = med(st.map((x) => x.o.t));
      st.forEach((x) => { x.out = !prof.keepAll && st.length >= 3 && Math.abs(x.o.t - m0) > OUT_C; });
      const used = st.filter((x) => !x.out);
      /* how sure the band's median is: about one standard error, 0.93 x the middle half's spread / sqrt(n) (a quarter
         of the range with fewer than three stations), at least 0.1 °C */
      const ts = used.map((x) => x.o.t).sort((a, b) => a - b), n = ts.length, t = med(ts);
      const q = (p) => { const i = (n - 1) * p, k = Math.floor(i); return ts[k] + (ts[Math.min(n - 1, k + 1)] - ts[k]) * (i - k); };
      const w = Math.max(0.1, n >= 3 ? 0.93 * (q(0.75) - q(0.25)) / Math.sqrt(n) : (ts[n - 1] - ts[0]) / 4);
      return { st, t, h: med(used.map((x) => x.o.e * FT)), lo: ts[0], hi: ts[n - 1], ci0: t - w, ci1: t + w, n, thin: n < 3 };
    }).filter(Boolean).sort((a, b) => a.h - b.h);
  }
  /* each layer's lapse rate, and how much better or worse it could be: the two bands' uncertainties combined
     (square root of the sum of squares), not both extremes at once */
  const segs = (B) => B.slice(1).map((b, i) => {
    const a = B[i], dh = (b.h - a.h) / 1000, lr = (a.t - b.t) / dh, u = Math.hypot((a.ci1 - a.ci0) / 2, (b.ci1 - b.ci0) / 2) / dh;
    const best = lr + u, worst = lr - u;
    return { a, b, lr, best, worst, c: lrc(lr), thin: a.thin || b.thin };
  });

  /* the headline reads from here up: the lowest launch, or the chart's own base where it has no launch (Palomar) */
  const baseFt = (prof) => { if (prof.base != null) return prof.base; const h = (prof.launches || []).map((k) => LAUNCH[k] && LAUNCH[k][3]).filter((x) => x != null); return h.length ? Math.min(...h) : null; };
  /* ---- the radar's forecast top (today, this profile's site) ---- */
  let FC = null, BAL = null;
  const fcTop = (site) => {
    try {
      const day = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Los_Angeles" }).format(new Date());
      if (!site) return null;
      const d = FC.days.find((x) => x.date === day); const s = d && d.sites[site];
      return s ? { top: s.top_ft, r: s.rating, label: s.label } : null;
    } catch (e) { return null; }
  };

  /* ---- chart ---- */
  function chartSVG(B, S, prof) {
    const W = 640, H = 470, L = 46, R = 112, T = 14, Bm = 34;
    const hMax = Math.max(...B.map((b) => b.h)), hMin = Math.min(...B.map((b) => b.h));
    /* the chart starts just under the lowest station (or the LZ, if that's lower) */
    const lz0 = (prof.lz || []).length ? Math.min(...prof.lz.map((z) => z[1])) : Infinity;
    const top = Math.ceil((hMax + 600) / 500) * 500, bot = Math.max(0, Math.floor((Math.min(hMin, lz0) - 150) / 100) * 100);
    const temps = B.flatMap((b) => b.st.map((x) => x.o.t));
    let t0 = Math.floor(Math.min(...temps) - 3), t1 = Math.ceil(Math.max(...temps) + 3);
    if (t1 - t0 < 12) { const c = (t0 + t1) / 2; t0 = Math.floor(c - 6); t1 = Math.ceil(c + 6); }
    const X = (t) => L + (t - t0) / (t1 - t0) * (W - L - R), Y = (h) => T + (top - h) / (top - bot) * (H - T - Bm);
    const o = [`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Temperature against height">`,
      `<defs><clipPath id="pl"><rect x="${L}" y="${T}" width="${W - L - R}" height="${H - T - Bm}"/></clipPath></defs>`,
      `<rect x="${L}" y="${T}" width="${W - L - R}" height="${H - T - Bm}" fill="none"/>`];
    const step = top - bot > 4000 ? 1000 : 500;
    for (let h = Math.ceil(bot / step) * step; h <= top; h += step)
      o.push(`<line x1="${L}" x2="${W - R}" y1="${Y(h)}" y2="${Y(h)}" stroke="#f1f3f5"/><text x="${L - 6}" y="${Y(h) + 3.5}" text-anchor="end" font-size="10.5" fill="#98a2b3">${h.toLocaleString()}</text>`);
    for (let t = Math.ceil(t0 / 5) * 5; t <= t1; t += 5)
      o.push(`<line x1="${X(t)}" x2="${X(t)}" y1="${H - Bm}" y2="${H - Bm + 4}" stroke="#d0d5dd"/><text x="${X(t)}" y="${H - Bm + 14}" text-anchor="middle" font-size="10.5" fill="#98a2b3">${t}°C</text><text x="${X(t)}" y="${H - Bm + 26}" text-anchor="middle" font-size="9" fill="#c0c6cf">${Math.round(t * 9 / 5 + 32)}°F</text>`);
    o.push(`<text x="10" y="${T + (H - T - Bm) / 2}" transform="rotate(-90 10 ${T + (H - T - Bm) / 2})" text-anchor="middle" font-size="10" fill="#98a2b3">feet</text>`);
    o.push(`<g clip-path="url(#pl)">`);
    /* dry adiabats: 2.98 °C per 1,000 ft, orange as on the balloon chart, thin and dashed */
    for (let t = t0 - 40; t <= t1 + 10; t += 4) o.push(`<line x1="${X(t)}" y1="${Y(0)}" x2="${X(t - 2.98 * 20)}" y2="${Y(20000)}" stroke="#f5a524" stroke-width=".9" stroke-opacity=".45" stroke-dasharray="2 5" stroke-linecap="round"/>`);
    /* the ground: the LZ line below marks the valley floor (no shading: kept clean) */
    const floor = lz0 < Infinity ? lz0 : null;
    const lh = (prof.launches || []).map((k) => LAUNCH[k]).filter(Boolean).flatMap((l) => (l[4] ? l[4].map((x) => x[1]) : [l[3]]));
    const hiL = lh.length ? Math.max(...lh) : null;
    /* the latest Miramar balloon: the free air over the coast, for comparison */
    if (BAL) {
      const pts = BAL.rows.filter((r) => isFinite(r.t) && r.hf <= top + 500).map((r) => `${X(r.t).toFixed(1)},${Y(r.hf).toFixed(1)}`);
      if (pts.length > 1) o.push(`<polyline points="${pts.join(" ")}" fill="none" stroke="#9aa4b2" stroke-width="2" stroke-linejoin="round" opacity=".9"/>`);
    }
    /* the forecast top for today */
    const f = fcTop(prof.site);
    if (f && f.top && f.top < top) o.push(`<line x1="${L}" x2="${W - R}" y1="${Y(f.top)}" y2="${Y(f.top)}" stroke="#111827" stroke-width="1.8" stroke-dasharray="7 4"/><text x="${W - R - 6}" y="${Y(f.top) - 5}" text-anchor="end" font-size="11" font-weight="700" fill="#111827" paint-order="stroke" stroke="#fbfcfd" stroke-width="3">predicted top of lift ${Math.round(f.top).toLocaleString()} ft</text>`);
    /* the launches this chart is for: a tick and name at launch height */
    /* (launches close in height share one label row: "Otay 1,550 · Blossom 1,500 · Whale's V 1,600") */
    const ls = (prof.launches || []).map((k) => LAUNCH[k]).filter(Boolean).flatMap((l) => (l[4] ? l[4].map(([n, ft]) => [n, l[1], l[2], ft]) : [l]))
      .filter((l) => l[3] >= bot && l[3] <= top).sort((a, b) => a[3] - b[3]);
    const rows = [], lbox = [], ltxt = [];      // launch labels: kept clear of the station codes, drawn on top
    ls.forEach((l) => { const r = rows[rows.length - 1]; if (r && Math.abs(Y(r[0][3]) - Y(l[3])) < 13) r.push(l); else rows.push([l]); });
    rows.forEach((r) => {
      r.forEach((l) => o.push(`<line x1="${L}" x2="${W - R}" y1="${Y(l[3])}" y2="${Y(l[3])}" stroke="#7c3aed" stroke-opacity=".12" stroke-dasharray="1 4"/><path d="M${L} ${Y(l[3])} l8 -5 v10z" fill="#7c3aed"/>`));
      const ym = r.reduce((s, l) => s + Y(l[3]), 0) / r.length;
      const lt = r.map((l) => `${esc(l[0])} ${l[3].toLocaleString()}`).join(" · ");
      ltxt.push(`<text x="${L + 11}" y="${ym + 3.5}" font-size="10" font-weight="600" fill="#6d28d9" paint-order="stroke" stroke="#fff" stroke-width="3.5">${lt}</text>`);
      lbox.push([L + 9, ym - 6, lt.length * 5.6 + 4, 12]);
    });
    /* the landing zones (valley floor) in the area charts: a green dashed line and its height */
    (prof.lz || []).filter(([, ft]) => ft >= bot && ft <= top).forEach(([n, ft]) => {
      o.push(`<line x1="${L}" x2="${W - R}" y1="${Y(ft)}" y2="${Y(ft)}" stroke="#2f855a" stroke-width="1.2" stroke-dasharray="6 4" opacity=".7"/><text x="${W - R - 6}" y="${Y(ft) - 4}" text-anchor="end" font-size="10" font-weight="600" fill="#276749" paint-order="stroke" stroke="#fbfcfd" stroke-width="3">${esc(n)} ${ft.toLocaleString()}</text>`);
    });
    /* simple view (default): a smooth line through the band medians, each piece shaded into its neighbours' colours
       at the joints, on a white halo. Detailed view: the lapse ribbon, as wide as each band's interval, smooth between bands; across it, the colour runs from the best
       lapse rate the intervals allow (left) through the median's (middle) to the worst (right) */
    const hex = (c) => [1, 3, 5].map((k) => parseInt(c.slice(k, k + 2), 16));
    const mix = (a, b) => "#" + hex(a).map((v, k) => Math.round((v + hex(b)[k]) / 2).toString(16).padStart(2, "0")).join("");
    const kcr = 1 / 9;   // gentle smoothing: little overshoot past the data
    const bez = (P, i) => {   // the Catmull-Rom piece i -> i+1 of the points P, as [p1, c1, c2, p2]
      const p0 = P[Math.max(0, i - 1)], p1 = P[i], p2 = P[i + 1], p3 = P[Math.min(P.length - 1, i + 2)];
      return [p1, [p1[0] + (p2[0] - p0[0]) * kcr, p1[1] + (p2[1] - p0[1]) * kcr], [p2[0] - (p3[0] - p1[0]) * kcr, p2[1] - (p3[1] - p1[1]) * kcr], p2];
    };
    const q = (p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`;
    const mid = B.map((b) => [X(b.t), Y(b.h)]), lft = B.map((b) => [X(b.ci0), Y(b.h)]), rgt = B.map((b) => [X(b.ci1), Y(b.h)]);
    const ribbon = (i) => { const l = bez(lft, i), r = bez(rgt, i);
      return `M${q(l[0])}C${q(l[1])} ${q(l[2])} ${q(l[3])}L${q(r[3])}C${q(r[2])} ${q(r[1])} ${q(r[0])}Z`; };
    if (!DET) {
      S.forEach((s, i) => { const m = bez(mid, i); o.push(`<path d="M${q(m[0])}C${q(m[1])} ${q(m[2])} ${q(m[3])}" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" opacity=".9"/>`); });
      S.forEach((s, i) => {
        const c = s.c[3], c0 = i > 0 ? mix(S[i - 1].c[3], c) : c, c1 = i < S.length - 1 ? mix(c, S[i + 1].c[3]) : c, m = bez(mid, i);
        o.push(`<linearGradient id="lg${i}" gradientUnits="userSpaceOnUse" x1="${mid[i][0]}" y1="${mid[i][1]}" x2="${mid[i + 1][0]}" y2="${mid[i + 1][1]}"><stop offset="0" stop-color="${c0}"/><stop offset=".3" stop-color="${c}"/><stop offset=".7" stop-color="${c}"/><stop offset="1" stop-color="${c1}"/></linearGradient>`);
        o.push(`<path d="M${q(m[0])}C${q(m[1])} ${q(m[2])} ${q(m[3])}" fill="none" stroke="url(#lg${i})" stroke-width="6" stroke-linecap="round"/>`);
      });
    } else {
    o.push(`<filter id="soft" x="-20%" y="-5%" width="140%" height="110%"><feGaussianBlur stdDeviation=".9"/></filter>`);
    S.forEach((s, i) => o.push(`<path d="${ribbon(i)}" fill="#fff" stroke="#fff" stroke-width="5" stroke-linejoin="round" opacity=".9"/>`));
    S.forEach((s, i) => {
      const xa = Math.min(lft[i][0], lft[i + 1][0]) - 1, xb = Math.max(rgt[i][0], rgt[i + 1][0]) + 1;
      o.push(`<linearGradient id="rg${i}" gradientUnits="userSpaceOnUse" x1="${xa}" y1="0" x2="${xb}" y2="0"><stop offset="0" stop-color="${lrc(s.best)[3]}"/><stop offset=".3" stop-color="${s.c[3]}"/><stop offset=".7" stop-color="${s.c[3]}"/><stop offset="1" stop-color="${lrc(s.worst)[3]}"/></linearGradient>`);
      o.push(`<path d="${ribbon(i)}" fill="url(#rg${i})" opacity=".92" filter="url(#soft)"/>`);
    });
    /* the median as a thin line through it */
    S.forEach((s, i) => { const m = bez(mid, i); o.push(`<path d="M${q(m[0])}C${q(m[1])} ${q(m[2])} ${q(m[3])}" fill="none" stroke="#1f2937" stroke-width="1.3" opacity=".65"/>`); });
    }
    /* stations (dot in its height colour, as on the map, and its two-letter code) and band medians */
    const lbl = [];
    B.forEach((b) => {
      b.st.forEach((x) => {
        const cx = X(x.o.t), cy = Y(x.o.e * FT), ft = x.o.e * FT;
        o.push(`<circle cx="${cx}" cy="${cy}" r="3.6" fill="${x.out ? "#fff" : hcol(ft)}" stroke="#3f3a36" stroke-width="1"><title>${esc(NAMES[x.id] || x.id)} · ${Math.round(ft).toLocaleString()} ft · ${x.o.t.toFixed(1)} °C corrected (reads ${Math.round(x.o.raw * 9 / 5 + 32)} °F)${x.out ? " (left out)" : ""}</title></circle>`);
        /* no codes on the chart any more: the map shows each station's temperature, and a dot names its station on tap */
      });

    });
    /* the codes where they fit (dense bands keep only some; the map and the table have them all) */
    const taken = B.map((b) => [X(b.t) - 4, Y(b.h) - 4, 8, 8]).concat(lbox);
    lbl.sort((a, b) => a[1] - b[1]).forEach(([cx, cy, c]) => {
      for (const [dx, dy, anc] of [[5, 0, "start"], [-5, 0, "end"], [5, -7, "start"], [-5, -7, "end"], [5, 7, "start"], [-5, 7, "end"], [12, 0, "start"], [-12, 0, "end"]]) {
        const x0 = anc === "start" ? cx + dx : cx + dx - 10, box = [x0, cy + dy - 4, 10, 8];
        if (!taken.some((t) => box[0] < t[0] + t[2] && box[0] + box[2] > t[0] && box[1] < t[1] + t[3] && box[1] + box[3] > t[1])) {
          taken.push(box); o.push(`<text x="${cx + dx}" y="${cy + dy + 2.6}" text-anchor="${anc}" font-size="7.5" font-weight="600" fill="#57534e" paint-order="stroke" stroke="#fbfcfd" stroke-width="2">${c}</text>`); break;
        }
      }
    });
    B.forEach((b) => o.push(`<circle cx="${X(b.t)}" cy="${Y(b.h)}" r="2.6" fill="#1f2937" stroke="#fff" stroke-width="1.2"/>`));   // the band medians, small on the line
    o.push(ltxt.join(""), `</g>`);
    /* the side strip: one block per segment with its rate */
    const sx = W - R + 10;
    S.forEach((s) => {
      const y0 = Y(s.b.h), y1 = Y(s.a.h);
      o.push(`<rect x="${sx}" y="${y0 + 1}" width="10" height="${Math.max(2, y1 - y0 - 2)}" rx="3" fill="${s.c[3]}"/>`);
      const r1 = (v) => (Math.abs(v) < 0.05 ? 0 : v).toFixed(1);
      if (y1 - y0 > 15) o.push(`<text x="${sx + 15}" y="${(y0 + y1) / 2 + (y1 - y0 > 30 ? -1 : 3.5)}" font-size="10.5" font-weight="700" fill="${ink(s.c[3])}">${r1(s.lr)}°</text>`);
      if (DET && y1 - y0 > 30) o.push(`<text x="${sx + 15}" y="${(y0 + y1) / 2 + 10}" font-size="8.5" fill="#98a2b3">${r1(s.best)} to ${r1(s.worst)}</text>`);
    });
    o.push(`<text x="${sx - 2}" y="${H - Bm + 14}" font-size="9" fill="#98a2b3">°C/1000ft</text>`);
    o.push(`</svg>`);
    return o.join("");
  }

  /* two-letter codes for the stations of a chart (initials, or the first letters), unique within it, shared by chart and map */
  function codesOf(ids) {
    const out = {}, used = new Set();
    ids.forEach((id) => {
      const w = (STN[id] ? STN[id][0] : id).replace(/[^A-Za-z ]/g, " ").split(/\s+/).filter((x) => x && !/^(mt|of|the|de|la|el|san|rd|airport|field)$/i.test(x));
      const word = (w.length ? w : [id]).join("").toUpperCase(), cands = [];
      if (w.length > 1) cands.push((w[0][0] + w[1][0]).toUpperCase());
      for (let k = 1; k < word.length; k++) cands.push(word[0] + word[k]);
      for (let a = 0; a < word.length; a++) for (let b = a + 1; b < word.length; b++) cands.push(word[a] + word[b]);
      const c = cands.find((x) => !used.has(x)) || id.slice(0, 2);
      used.add(c); out[id] = c;
    });
    return out;
  }

  /* ---- map: topo tiles, height shading and contours, the stations by band and the launches ---- */
  const HB = [[0, "#eef5ea"], [500, "#e2eed5"], [1000, "#e9e9c9"], [1500, "#efdfb9"], [2000, "#e9cfa6"], [3000, "#dcbd9b"], [4000, "#ccad94"], [5000, "#bda08f"]];
  const hcol = (ft) => { let c = HB[0][1]; HB.forEach(([h, v]) => { if (ft >= h) c = v; }); return c; };
  let TER = null;
  function mapSVG(prof, B) {
    const ids = [...new Set(prof.bands.flat())].filter((id) => STN[id]);
    const drop = (prof.dropped || []).filter((id) => STN[id]);
    const pts = ids.concat(drop).map((id) => [STN[id][1], STN[id][2]]).concat((prof.launches || []).map((k) => LAUNCH[k]).filter(Boolean).map((l) => [l[1], l[2]]));
    let la0 = Math.min(...pts.map((p) => p[0])), la1 = Math.max(...pts.map((p) => p[0])), lo0 = Math.min(...pts.map((p) => p[1])), lo1 = Math.max(...pts.map((p) => p[1]));
    const W = 600, H = prof.keepAll ? 560 : 400, cla = (la0 + la1) / 2, clo = (lo0 + lo1) / 2, cl = Math.cos(cla * Math.PI / 180);
    let hw = Math.max((lo1 - lo0) / 2 * 1.25, 0.08), hh = Math.max((la1 - la0) / 2 * 1.25, 0.055);
    if (hw * cl / hh > W / H) hh = hw * cl / (W / H); else hw = hh * (W / H) / cl;
    const F = basemapFrame(clo - hw, clo + hw, cla, W, H), X = F.X, Y = F.Y, f = (v) => v.toFixed(1);
    const o = [`<svg viewBox="0 0 ${W} ${H}" font-family="Inter,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif" role="img" aria-label="Map of the stations">`,
      `<defs><clipPath id="mc"><rect width="${W}" height="${H}" rx="10"/></clipPath></defs><g clip-path="url(#mc)">`,
      `<rect width="${W}" height="${H}" fill="#eef2ee"/>`, basemapTiles(F, W, H), `<rect width="${W}" height="${H}" fill="#fff" opacity=".35"/>`];
    if (TER) {
      const P = (ring) => ring.map(([la, lo]) => `${f(X(lo))},${f(Y(la))}`).join(" ");
      TER.bands.forEach((b) => { if (b.from_ft > 0 && b.polys.length) o.push(`<path d="${b.polys.map((r) => "M" + P(r).replace(/ /g, "L") + "Z").join("")}" fill="${hcol(b.from_ft)}" fill-opacity=".62" fill-rule="evenodd"/>`); });
      TER.lines.forEach((l) => {
        const major = l.ft % 1000 === 0;
        o.push(`<path d="${l.lines.map((r) => "M" + P(r).replace(/ /g, "L")).join("")}" fill="none" stroke="#8b6f55" stroke-width="${major ? 0.9 : 0.5}" stroke-opacity="${major ? 0.55 : 0.3}"/>`);
        if (major) { // one label per line, on its longest piece, inside the frame
          const r = l.lines.filter((x) => x.length > 8).sort((a, b) => b.length - a.length)[0];
          if (r) { const m = r[Math.floor(r.length / 2)], x = X(m[1]), y = Y(m[0]);
            if (x > 20 && x < W - 40 && y > 14 && y < H - 14) o.push(`<text x="${f(x)}" y="${f(y)}" font-size="8.5" fill="#7a5c3e" paint-order="stroke" stroke="#f6efe4" stroke-width="2.5" text-anchor="middle">${(l.ft / 1000).toFixed(0)}k</text>`); }
        }
      });
    }
    /* stations: dot coloured by height, ringed; left-out ones hollow; labels where they fit */
    const placed = [];
    const outIds = new Set(B.flatMap((b) => b.st.filter((x) => x.out).map((x) => x.id)));
    drop.forEach((id) => { const [nm, la, lo, ft] = STN[id], why = (CORR.stations[id] || {}).why || "";
      o.push(`<circle cx="${f(X(lo))}" cy="${f(Y(la))}" r="3.6" fill="#d1d5db" stroke="#9ca3af" stroke-width="1"><title>${esc(nm)} · ${ft.toLocaleString()} ft · left out: ${esc(why)}</title></circle>`); placed.push([X(lo) - 4, Y(la) - 4, 8, 8]); });
    const byH = ids.slice().sort((a, b) => STN[b][3] - STN[a][3]);
    byH.forEach((id) => { const [, la, lo, ft] = STN[id]; o.push(`<circle cx="${f(X(lo))}" cy="${f(Y(la))}" r="4.6" fill="${outIds.has(id) ? "#fff" : hcol(ft)}" stroke="#3f3a36" stroke-width="1.3"><title>${esc(STN[id][0])} · ${ft.toLocaleString()} ft</title></circle>`); placed.push([X(lo) - 5, Y(la) - 5, 10, 10]); });
    /* launches */
    (prof.launches || []).map((k) => LAUNCH[k]).filter(Boolean).forEach((l) => {
      const x = X(l[2]), y = Y(l[1]);
      o.push(`<path d="M${f(x)} ${f(y - 8)} l7 12 h-14z" fill="#7c3aed" stroke="#fff" stroke-width="1.6"/>`);
      const t = l[4] ? `${l[0]} ${l[4].map((x) => x[1].toLocaleString()).join(" · ")}` : `${l[0]} ${l[3].toLocaleString()}`, w = t.length * 6.4;
      o.push(`<text x="${f(x + 9)}" y="${f(y + 2)}" font-size="11" font-weight="700" fill="#5b21b6" paint-order="stroke" stroke="#fff" stroke-width="3">${esc(t)}</text>`);
      placed.push([x - 8, y - 10, w + 18, 16]);
    });
    /* every station gets its label: tried close first, then further out in 16 directions with a thin leader line;
       the hardest (most crowded) stations are placed first */
    /* boxes are [left, top, width, height] */
    const hits = (b) => b[0] < 2 || b[0] + b[2] > W - 2 || b[1] < 2 || b[1] + b[3] > H - 14 || placed.some((q) => b[0] < q[0] + q[2] && b[0] + b[2] > q[0] && b[1] < q[1] + q[3] && b[1] + b[3] > q[1]);
    const box = (x, y, w, anc) => [(anc === "end" ? x - w : x) - 1, y - 9, w + 2, 12];   // a label with its baseline at x,y
    const isFree = (b) => !hits(b);
    const crowd = (id) => byH.filter((k) => Math.hypot(X(STN[k][2]) - X(STN[id][2]), Y(STN[k][1]) - Y(STN[id][1])) < 45).length;
    const lines = [], texts = [];
    const dirs = Array.from({ length: 24 }, (_, k) => k * Math.PI / 12);
    byH.slice().sort((a, b) => crowd(b) - crowd(a)).forEach((id) => {
      const [nm, la, lo, ft] = STN[id], x = X(lo), y = Y(la);
      /* the area maps: code, name and height; the county map (111 stations): the code, with the key under the map */
      const tr = TEMPS[id], full = tr != null ? `${Math.round(tr * 9 / 5 + 32)}°` : "–";
      let done = false;
      for (const t of [full]) {
        const w = t.length * 6.6;
        for (const r of prof.keepAll ? [6, 11, 17, 24, 32, 42] : [7, 14, 24, 36, 50, 66, 84, 104, 128]) {
          for (const a of dirs) {
            const dx = Math.cos(a) * r, dy = Math.sin(a) * r, anc = dx < -1 ? "end" : "start", tx = x + dx, ty = y + dy + 3.5;
            const b = box(tx, ty, w, anc);
            if (!isFree(b)) continue;
            placed.push(b);
            if (r > 8) lines.push(`<path d="M${f(x)} ${f(y)}L${f(tx)} ${f(ty - 3.5)}" stroke="#57534e" stroke-width=".7" opacity=".55"/>`);
            texts.push(`<text x="${f(tx)}" y="${f(ty)}" text-anchor="${anc}" font-size="11" font-weight="700" fill="#1f2937" paint-order="stroke" stroke="#fff" stroke-width="3"><title>${esc(nm)} · ${ft.toLocaleString()} ft</title>${esc(t)}</text>`);
            done = true; break;
          }
          if (done) break;
        }
        if (done) break;
      }
      if (!done) texts.push(`<text x="${f(x + 6)}" y="${f(y + 3.5)}" font-size="11" font-weight="700" fill="#1f2937" paint-order="stroke" stroke="#fff" stroke-width="3">${esc(full)}</text>`);
    });
    o.push(lines.join(""), texts.join(""));
    const mi5 = 8047 / (111200 * cl) / (2 * hw) * W;
    o.push(`<path d="M${f(W - 18 - mi5)} ${H - 16}h${f(mi5)}" stroke="#6b7280" stroke-width="1.6"/><text x="${f(W - 18 - mi5 / 2)}" y="${H - 22}" text-anchor="middle" font-size="10" fill="#6b7280">5 mi</text>`);
    o.push(`<text x="${W - 16}" y="20" text-anchor="middle" font-size="11" font-weight="700" fill="#6b7280">N</text><path d="M${W - 16} 24l-5 12 5-3 5 3z" fill="#8a929d"/>`);
    o.push(basemapAttr(H), "</g></svg>");
    return o.join("");
  }

  /* ---- the one number: lapse rate 700-5,600 ft (the stations' real range) from a straight line through the corrected stations ---- */
  function lineLapse(pts) {
    const P = pts.filter((p) => p.h >= 700 && p.h <= 5600);
    if (P.length < 12) return null;
    const n = P.length, mh = P.reduce((s, p) => s + p.h, 0) / n, mt = P.reduce((s, p) => s + p.t, 0) / n;
    let a = 0, b = 0; P.forEach((p) => { a += (p.h - mh) * (p.t - mt); b += (p.h - mh) ** 2; });
    return b ? -a / b * 1000 : null;
  }
  /* ---- headline: how high it thermals now, read from the lowest launch up ---- */
  const r100 = (h) => (Math.round(h / 100) * 100).toLocaleString();
  /* the thermal top, parcel style: the sun-warmed air at the 700-1,600 ft stations (their raw, uncorrected readings)
     rises cooling at the dry rate, 3 °C per 1,000 ft, until it is no warmer than the corrected profile (the free air).
     Checked against county flights Oct-Dec 2026, it lands near the heights flown; the old rule (first layer under
     2.3 °C/1,000 ft) said ~1,000 ft every day. */
  function parcel(B, obs, prof) {
    const now = Date.now(), ids = [...new Set(prof.bands.flat())];
    const low = ids.map((id) => obs[id]).filter((o) => o && now - o.time <= MAXAGE && o.e * FT >= 700 && o.e * FT < 1600);
    if (low.length < 3 || B.length < 3) return null;
    const hb = med(low.map((o) => o.e * FT)), tp = med(low.map((o) => o.raw));
    const prAt = (h) => { for (let i = 1; i < B.length; i++) if (h <= B[i].h) { const a = B[i - 1], b = B[i]; return a.t + (b.t - a.t) * (h - a.h) / (b.h - a.h); } return null; };
    for (let h = hb; h <= B[B.length - 1].h; h += 50) { const pr = prAt(h); if (pr != null && tp - 3.0 * (h - hb) / 1000 < pr) return { top: h, base: hb, atLeast: false, none: h - hb < 100 }; }
    return { top: B[B.length - 1].h, base: hb, atLeast: true, none: false };
  }
  function verdict(B, S, prof, obs) {
    const f = fcTop(prof.site), base = baseFt(prof) || B[0].h;
    const up = S.filter((s) => s.b.h > base + 50);                 // the layers above launch
    const where = (prof.launches || []).length ? "launch" : `${base.toLocaleString()} ft`;
    if (!up.length) return { b: "No stations above launch", s: "", chip: null, top: null, f };
    let k = 0; while (k < up.length && up[k].lr >= 2.3) k++;
    let b, chip;
    if (k === 0) { b = up[0].lr < 0 ? `Lid right above ${where}` : up[0].lr < 1.5 ? `Stable above ${where}` : `Weak above ${where}`; chip = up[0].c; }
    else if (k === up.length) { b = `Thermals to at least ${r100(B[B.length - 1].h)} ft`; chip = up[k - 1].c; }
    else { b = `Thermals now to about ${r100(up[k].a.h)} ft`; chip = up[k - 1].c; }
    const bits = [];
    const lid = up.slice(k).find((s) => s.lr < 0);
    if (lid) bits.push(`lid ${r100(lid.a.h)}–${r100(lid.b.h)} ft`);
    if (f && f.top) bits.push(`predicted top of lift ${r100(f.top)} ft (${f.r.toFixed(1)} ${f.label})`);
    const pc = obs ? parcel(B, obs, prof) : null;
    if (pc) return { b, s: bits.join(" · ") || "&nbsp;", chip, top: pc.top, atLeast: pc.atLeast, none: pc.none, lid: up.find((x) => x.lr < 0 && x.a.h >= pc.top - 50), f };
    const top = k === 0 ? base : k === up.length ? B[B.length - 1].h : up[k].a.h;
    return { b, s: bits.join(" · ") || "&nbsp;", chip, top, atLeast: k === up.length && k > 0, lid, f };
  }

  /* ---- render ---- */
  const LIVE = !!document.getElementById("live"), EMB = document.documentElement.classList.contains("embed"), NIL = {};   /* live.html shows only the number, the thermal top and a slim days chart; what it leaves out is drawn into nothing */
  const $ = (id) => document.getElementById(id) || (NIL[id] = NIL[id] || document.createElement("div"));
  if (Object.keys(P).length < 2) $("tabs").style.display = "none";
  $("tabs").innerHTML = Object.entries(P).map(([k, p]) => `<button type="button" data-k="${k}" title="${esc(p.name)}">${esc(p.short || p.name)}</button>`).join("");
  $("mleg").innerHTML = HB.map(([h, c], i) => `<span><span class="hs" style="background:${c}"></span>${i === HB.length - 1 ? `${h.toLocaleString()}+` : `${h.toLocaleString()}–${HB[i + 1][0].toLocaleString()}`}</span>`).join("") + `<span>ft · contours every 500 ft · <b style="color:#7c3aed">▲</b> launch · <span class="hs" style="background:#d1d5db;border-radius:50%"></span>left out (unreliable)</span>`;
  $("tabs").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; cur = b.dataset.k; try { localStorage.setItem("lapseTab", cur); } catch (x) {} draw(); });
  let DET = false; try { DET = localStorage.getItem("lapseDetail") === "1"; } catch (x) {}
  const detBtn = $("det"); detBtn.setAttribute("aria-pressed", DET);
  detBtn.addEventListener("click", () => { DET = !DET; detBtn.setAttribute("aria-pressed", DET); try { localStorage.setItem("lapseDetail", DET ? "1" : "0"); } catch (x) {} draw(); });
  $("reload").addEventListener("click", () => { Object.keys(OBS).forEach((k) => delete OBS[k]); draw(); });
  if (LIVE) $("again").addEventListener("click", () => $("reload").click());
  let busy = 0, CODES = {}, TEMPS = {};
  async function draw() {
    const me = ++busy, prof = P[cur];
    [...$("tabs").children].forEach((b) => b.classList.toggle("on", b.dataset.k === cur));
    $("pname").textContent = "";
    const ids = [...new Set(prof.bands.flat())];
    CODES = codesOf(ids);
    const raw = await pool(ids, 6, getObs);
    if (me !== busy) return;
    const obs = Object.fromEntries(Object.entries(raw).map(([id, o]) => [id, o ? { ...o, raw: o.t, t: o.t - offAt(id, o.time) } : o]));
    const B = bandsOf(prof, obs), S = segs(B);
    const got = ids.filter((id) => obs[id]).length;
    if (B.length < 2) {
      $("chart").innerHTML = `<div class="err">Only ${got} of ${ids.length} stations answered. The station service may be busy; try Refresh in a minute.</div>`;
      $("verdict").innerHTML = `<b>–</b><small>not enough stations reporting</small>`; $("chip").hidden = true; $("big").innerHTML = `<b>–</b><small>°C per 1,000 ft</small><i>no data</i>`;
      if (!LIVE) $("map").innerHTML = mapSVG(prof, []); return;
    }
    if (!LIVE) $("chart").innerHTML = chartSVG(B, S, prof);
    $("leg").innerHTML = LR.map((r) => `<span><i style="background:${r[3]}"></i>${r[4]} ${r[0] < -50 ? "(warmer up)" : r[1] > 50 ? `${r[0]}+` : `${r[0]}–${r[1]}`}</span>`).join("")
    + `<span><span class="ln"></span>dry adiabat</span>${BAL ? `<span><span class="bl"></span>balloon ${BAL.when}</span>` : ""}<span><b style="color:#7c3aed">▶</b> launch</span>${(P[cur].lz || []).length ? `<span><span class="ln" style="border-color:#2f855a"></span>LZ</span>` : ""}`;

    const now = Date.now(), fresh = ids.filter((id) => obs[id] && now - obs[id].time <= MAXAGE);
    const lr = lineLapse(fresh.map((id) => ({ h: obs[id].e * FT, t: obs[id].t })));
    $("ln").textContent = fresh.filter((id) => obs[id].e * FT >= 700 && obs[id].e * FT <= 5600).length;
    const lr0 = null;   // the hour-earlier line comes in the background, below
    TEMPS = Object.fromEntries(fresh.map((id) => [id, raw[id].t]));
    if (!LIVE) $("map").innerHTML = mapSVG(prof, B);
    const v = verdict(B, S, prof, obs);
    let trend = "";
    let arrow = "";
    if (lr != null && lr0 != null) { const d = lr - lr0; [trend, arrow] = Math.abs(d) < 0.15 ? ["steady", "→"] : d > 0 ? ["increasing", "↑"] : ["decreasing", "↓"]; }
    const bg = $("big");
    if (lr != null) { const c = lrc(lr); bg.style.background = c[3]; bg.innerHTML = `<b>${lr.toFixed(1)}${arrow ? `<span class="tr" title="last hour: ${trend}">${arrow}</span>` : ""}</b><small>°C / 1,000 ft${LIVE ? "" : " · 700–5,600 ft"}</small><i>${c[4]}${trend ? ` · ${trend}` : ""}</i>`; }
    else { bg.style.background = "#98a2b3"; bg.innerHTML = `<b>–</b><small>°C per 1,000 ft</small><i>too few</i>`; }
    const tTxt = v.top == null ? "–" : v.none ? "no climb yet" : `${v.atLeast ? "≥ " : "~"}${r100(v.top)} ft`;
    $("verdict").innerHTML = `<b>${tTxt}</b><small>thermals reach now${v.lid && !EMB ? ` · lid ${r100(v.lid.a.h)}–${r100(v.lid.b.h)} ft` : ""}${v.f && v.f.top ? ` · radar ${EMB ? "" : "forecast "}${r100(v.f.top)} ft` : ""}</small>`;
    const curC = lr == null ? null : lrc(lr);
    $("scale").innerHTML = LR.map((r) => `<div class="${curC && curC[2] === r[2] ? "on" : ""}" style="background:${r[3]}"><b>${r[4]}</b>${r[0] < -50 ? "below 0" : r[1] > 50 ? `${r[0]}+` : `${r[0]}–${r[1]}`}</div>`).join("");
    $("chip").hidden = true;
    /* the trend: the same line from readings about an hour earlier, fetched after the page has drawn */
    if (lr != null && !mock) pool(fresh, 6, (id) => getPrev(id, raw[id].time)).then((pv) => {
      if (me !== busy) return;
      const pts = fresh.filter((id) => pv[id]).map((id) => ({ h: obs[id].e * FT, t: pv[id].t - offAt(id, pv[id].time) }));
      const l0 = pts.length >= 0.7 * fresh.length ? lineLapse(pts) : null;
      if (l0 == null) return;
      const d = lr - l0, [tw, ar] = Math.abs(d) < 0.15 ? ["steady", "→"] : d > 0 ? ["increasing", "↑"] : ["decreasing", "↓"], c = lrc(lr);
      bg.innerHTML = `<b>${lr.toFixed(1)}<span class="tr" title="last hour: ${tw}">${ar}</span></b><small>°C / 1,000 ft${LIVE ? "" : " · 700–5,600 ft"}</small><i>${c[4]} · ${tw}</i>`;
    });
    const newest = Math.max(...ids.map((id) => (obs[id] && obs[id].time) || 0));
    if (newest) $("tage").textContent = `${EMB ? "Temps" : "Temperatures"} ${Math.max(0, Math.round((now - med(fresh.map((id) => obs[id].time))) / 6e4))}${EMB ? "" : " min"}, `;
    $("asof").textContent = `${got} of ${ids.length} checked stations, corrected for time of day · ${(prof.dropped || []).length} left out (grey) · newest ${new Date(newest).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", timeZone: "America/Los_Angeles" })}${mock ? " · test data" : ""}`;
  }
  Promise.all([
    fetch(`data/lapse_corr.json?t=${Date.now()}`, { cache: "no-store" }).then((r) => r.json()).then((j) => { CORR = j; }).catch(() => {}),
    LIVE ? null : fetch("data/terrain/sd_contours.json").then((r) => (r.ok ? r.json() : null)).then((j) => { TER = j; }).catch(() => {}),
    fetch(`data/forecast.json?t=${Date.now()}`, { cache: "no-store" }).then((r) => r.json()).then((j) => { FC = j; }).catch(() => {}),
    LIVE ? null : fetch(`data/sounding/nkx_latest.txt?t=${Date.now()}`, { cache: "no-store" }).then((r) => r.text()).then((t) => {
      const p = parseSounding(t), m = /_(\d{2})00Z_(\d{1,2})_(\w{3})_(\d{4})/.exec(p.title || "");
      const at = m ? Date.UTC(+m[4], "JanFebMarAprMayJunJulAugSepOctNovDec".indexOf(m[3]) / 3, +m[2], +m[1]) : NaN;
      if (!m || +m[1] !== 0) return;          // only the afternoon balloon (00Z, 4 pm): the night one shows cold morning air
      BAL = { rows: p.levels.map((r) => ({ hf: r.z * 1000, t: (r.t - 32) * 5 / 9 })),
        when: isFinite(at) ? new Date(at).toLocaleString("en-US", { weekday: "short", hour: "numeric", timeZone: "America/Los_Angeles" }) : "" };
    }).catch(() => {}),
  ]).then(() => { buildBands(); return draw(); }).then(() => { const a = !LIVE && location.hash === "#stations" && document.getElementById("stations"); if (a && window.scrollY < a.offsetTop) a.scrollIntoView(); });   /* the page grows while it loads */
  setInterval(() => { if (!document.hidden) { Object.keys(OBS).forEach((k) => delete OBS[k]); draw(); } }, 10 * 60e3);

  /* ---- history: the hourly number since recording began (lapse-data branch, lapse_history.json), a week per step ---- */
  (async () => {
    const el = $("hist"), back = $("hback"), fwd = $("hfwd"), ttl = $("htitle");
    let H;
    try {
      const url = mock ? "data/lapse_history.json" : "https://raw.githubusercontent.com/sdflyingradar/radar/lapse-data/lapse_history.json?" + Date.now();
      H = (await (await fetch(url)).json()).hourly;
    } catch (e) { el.textContent = "No history yet."; back.disabled = true; return; }
    /* the SD day score under the chart: as the radar said it on the day, and before that archive began, the
       radar's replay from HRRR history (data/dayscore_replay.json) */
    let DS = {};
    try { const [a, b] = await Promise.all(["data/dayscore_replay.json", "data/dayscore.json"].map((u) => fetch(u + "?" + Date.now()).then((r) => r.json()).catch(() => ({}))));
      DS = { ...a, ...b }; } catch (e) {}
    const pts = Object.entries(H).map(([k, v]) => [Date.parse(k + ":00:00Z"), v]).sort((a, b) => a[0] - b[0]);
    if (!pts.length) { el.textContent = "No history yet."; back.disabled = true; return; }
    const first = pts[0][0], WEEK = 7 * 864e5, TZ = "America/Los_Angeles";
    const lh = (t) => +new Date(t).toLocaleString("en-US", { timeZone: TZ, hour: "numeric", hourCycle: "h23" });
    const dkey = (t) => new Date(t).toLocaleDateString("en-CA", { timeZone: TZ });
    let k = 0;
    const dkMax = (P) => { const D = {}; for (const [t, v] of P) { const h = lh(t); if (h < 9 || h > 17) continue; const dk = dkey(t); if (!D[dk] || v > D[dk][1]) D[dk] = [t, v]; } return Object.values(D); };
    /* live.html: the last 7 days in one slim strip, as wide as the page */
    const slim = () => {
      const t1 = Date.now(), t0 = t1 - WEEK, P = pts.filter(([t]) => t >= t0 && t <= t1), W = Math.max(EMB ? 200 : 300, el.clientWidth), Hh = EMB ? (el.clientWidth > 450 ? 88 : 64) : 104, L = 16, R = 6, T = 14, B = EMB ? 13 : 16, y0 = -1, y1 = 3.5, f = (v) => v.toFixed(1);
      const X = (t) => L + (t - t0) / WEEK * (W - L - R), Y = (v) => T + (y1 - Math.max(y0, Math.min(y1, v))) / (y1 - y0) * (Hh - T - B);
      let s = `<svg viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Lapse rate over the last 7 days, with each day's highest value">`, d = "", prev = null;
      for (const r of LR) { const a = Math.max(y0, r[0]), b = Math.min(y1, r[1]); if (b > a) s += `<rect x="${L}" y="${f(Y(b))}" width="${W - L - R}" height="${f(Y(a) - Y(b))}" fill="${r[3]}" opacity=".15"/>`; }
      for (let t = t0 - (t0 % 36e5) + 36e5; t <= t1; t += 36e5) { const h = lh(t);
        if (h === 0) s += `<path d="M${f(X(t))} ${T}V${Hh - B}" stroke="#c5ccd6" stroke-width=".7"/>`;
        if (h === 12 && X(t) < W - 56) s += `<text x="${f(X(t))}" y="${Hh - 4}" font-size="10.5" text-anchor="middle" fill="#667085">${new Date(t).toLocaleDateString("en-US", { timeZone: TZ, weekday: "short" })}</text>`; }
      s += `<text x="${W - R}" y="${Hh - 4}" font-size="10.5" font-weight="700" text-anchor="end" fill="#344054">Today</text>`;
      for (const v of [0, 1, 2, 3]) s += `<text x="${L - 4}" y="${f(Y(v) + 3.2)}" font-size="9" text-anchor="end" fill="#98a2b3">${v}</text>`;
      for (const [t, v] of P) { d += `${prev && t - prev < 3 * 36e5 ? "L" : "M"}${f(X(t))} ${f(Y(v))}`; prev = t; }
      s += `<path d="${d}" fill="none" stroke="#344054" stroke-width="1.2" stroke-linejoin="round"/>`;
      for (const [t, v] of dkMax(P)) s += `<circle cx="${f(X(t))}" cy="${f(Y(v))}" r="4" fill="${lrc(v)[3]}" stroke="#111827" stroke-width="1"/><text x="${f(Math.min(W - 10, X(t)))}" y="${f(Y(v) - 7)}" font-size="11" font-weight="700" text-anchor="middle" fill="#111827" paint-order="stroke" stroke="#fff" stroke-width="3">${f(v)}</text>`;
      el.innerHTML = s + "</svg>";
    };
    if (LIVE) { slim(); let rt; window.addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(slim, 150); }); return; }
    const show = () => {
      const t1 = Date.now() - k * WEEK, t0 = t1 - WEEK;
      const P = pts.filter(([t]) => t >= t0 && t <= t1);
      const W = 760, Hh = 230, L = 40, R = 14, T = 10, B = 34, y0 = -1, y1 = 3.5;
      const X = (t) => L + (t - t0) / WEEK * (W - L - R), Y = (v) => T + (y1 - Math.max(y0, Math.min(y1, v))) / (y1 - y0) * (Hh - T - B);
      let s = `<svg viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Lapse rate by hour">`;
      /* class bands behind, faint */
      for (const r of LR) { const a = Math.max(y0, r[0]), b = Math.min(y1, r[1]); if (b > a) s += `<rect x="${L}" y="${Y(b)}" width="${W - L - R}" height="${Y(a) - Y(b)}" fill="${r[3]}" opacity=".13"/>`; }
      /* night shading (6 pm to 7 am local) and day labels at local noon */
      let nStart = null;
      const night = (a, b) => { a = Math.max(a, t0); b = Math.min(b, t1); if (b > a) s += `<rect x="${X(a).toFixed(1)}" y="${T}" width="${(X(b) - X(a)).toFixed(1)}" height="${Hh - T - B}" fill="#667085" opacity=".11"/>`; };
      for (let t = t0 - (t0 % 36e5); t <= t1 + 36e5; t += 36e5) { const h = lh(t), dark = h >= 18 || h < 7;
        if (dark && nStart === null) nStart = t; if (!dark && nStart !== null) { night(nStart, t); nStart = null; } }
      if (nStart !== null) night(nStart, t1);
      for (let t = t0 - (t0 % 36e5); t <= t1; t += 36e5) { const h = lh(t);
        if (h === 12) s += `<text x="${X(t)}" y="${Hh - B + 14}" font-size="11" text-anchor="middle" fill="#475467">${new Date(t).toLocaleDateString("en-US", { timeZone: TZ, weekday: "short" })}</text><text x="${X(t)}" y="${Hh - B + 27}" font-size="10" text-anchor="middle" fill="#98a2b3">${new Date(t).toLocaleDateString("en-US", { timeZone: TZ, month: "short", day: "numeric" })}</text>`;
        if (h === 0) s += `<line x1="${X(t)}" x2="${X(t)}" y1="${T}" y2="${Hh - B}" stroke="#d0d5dd" stroke-width=".6"/>`; }
      for (const v of [-1, 0, 1, 2, 3]) s += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="#d0d5dd" stroke-width=".5"/><text x="${L - 5}" y="${Y(v) + 3.5}" font-size="10" text-anchor="end" fill="#667085">${v}</text>`;
      /* the line, broken at gaps over 3 h */
      let d = "", prev = null;
      for (const [t, v] of P) { d += `${prev && t - prev < 3 * 36e5 ? "L" : "M"}${X(t).toFixed(1)} ${Y(v).toFixed(1)}`; prev = t; }
      s += `<path d="${d}" fill="none" stroke="#111827" stroke-width="1.6" stroke-linejoin="round"/>`;
      /* each day's highest value in the flying hours (9 am – 5 pm): dot in its class colour, number above */
      const days = {};
      for (const [t, v] of P) { const h = lh(t); if (h < 9 || h > 17) continue; const dk = dkey(t); if (!days[dk] || v > days[dk][1]) days[dk] = [t, v]; }
      /* the time of the peak beside the bubble (local hour of the reading) */
      const hm = (t) => new Date(t).toLocaleTimeString("en-US", { timeZone: TZ, hour: "numeric" }).replace(" AM", "a").replace(" PM", "p");
      for (const [t, v] of Object.values(days)) s += `<circle cx="${X(t)}" cy="${Y(v)}" r="5.4" fill="${lrc(v)[3]}" stroke="#111827" stroke-width="1.2"/>`
        + `<text x="${X(t)}" y="${Y(v) - 9}" font-size="10.5" font-weight="700" text-anchor="middle" fill="#111827" paint-order="stroke" stroke="#fff" stroke-width="3">${v.toFixed(1)}</text>`
        + (X(t) > W - R - 28 ? `<text x="${X(t) - 8}" y="${Y(v) + 3.5}" font-size="9.5" text-anchor="end" fill="#344054" paint-order="stroke" stroke="#fff" stroke-width="3">${hm(t)}</text>`
                             : `<text x="${X(t) + 8}" y="${Y(v) + 3.5}" font-size="9.5" fill="#344054" paint-order="stroke" stroke="#fff" stroke-width="3">${hm(t)}</text>`);
      s += `<text x="11" y="${T}" font-size="9.5" fill="#667085" transform="rotate(-90 11 ${T})" text-anchor="end">°C / 1,000 ft</text>`;
      el.innerHTML = s + "</svg>" + (typeof dayScoreSVG === "function" ? dayScoreSVG(DS, { t0, t1 }) : "");
      $("hleg").innerHTML = `${LR.map((r) => `<span><i style="display:inline-block;width:10px;height:10px;border-radius:2px;background:${r[3]};opacity:.55;vertical-align:-1px;margin-right:4px"></i>${r[4]}</span>`).join("")}`;
      const f = (t) => new Date(t).toLocaleDateString("en-US", { timeZone: TZ, month: "short", day: "numeric" });
      el.scrollLeft = el.scrollWidth;   /* phones: start at the newest end */
      ttl.textContent = k === 0 ? "Last 7 days" : `${f(t0)} – ${f(t1)}`;
      fwd.disabled = k === 0; back.disabled = t0 <= first;
    };
    back.addEventListener("click", () => { k++; show(); });
    fwd.addEventListener("click", () => { if (k > 0) { k--; show(); } });
    show();
  })();
})();
