// SD Radar Regions map: clean, modern, flat (pure SVG, no tiles).
// Light land, pale water, soft relief, roads, towns, clear launch pins, regions as a soft heat glow in score colours,
// region names lettered across each region (placed by a collision search). mapSVG(D, day, radar) -> SVG
const FM = { lon0: -117.74, lon1: -116.20, lat0: 32.47, lat1: 34.46, W: 800 };   // east edge: just past the Santa Rosas
FM.H = Math.round(FM.W * (FM.lat1 - FM.lat0) / ((FM.lon1 - FM.lon0) * Math.cos(33.2 * Math.PI / 180)));
const fx = lo => (lo - FM.lon0) / (FM.lon1 - FM.lon0) * FM.W;
const fy = la => (FM.lat1 - la) / (FM.lat1 - FM.lat0) * FM.H;
const P = ([la, lo]) => `${fx(lo).toFixed(1)},${fy(la).toFixed(1)}`;

/* how the areas are drawn (the map only: what each area measures is its own polygon in build_region.py): a bit
   more generous, so they fill the map between them, and with rounded corners */
const SHAPES = {
  coast: [[33.46, -117.62], [33.46, -117.42], [33.22, -117.30], [33.10, -117.25], [32.95, -117.18], [32.80, -117.13], [32.65, -117.03],
          [32.54, -117.00], [32.53, -117.20], [32.70, -117.32], [32.95, -117.34], [33.15, -117.45]],
  palomar: [[33.45, -116.98], [33.45, -116.66], [33.22, -116.66], [33.22, -117.06], [33.33, -117.05]],
  inland_empire: [[33.95, -117.70], [33.95, -116.80], [33.45, -116.80], [33.45, -116.98], [33.33, -117.05], [33.22, -117.06],
                  [33.22, -117.30], [33.46, -117.42], [33.62, -117.70]],
  palmsj: [[34.05, -116.80], [34.05, -116.27], [33.18, -116.27], [33.18, -116.68], [33.22, -116.66], [33.45, -116.66], [33.45, -116.80]],
  mountains: [[33.18, -116.68], [33.18, -116.27], [32.53, -116.27], [32.53, -116.72], [32.78, -116.72], [32.78, -116.62], [32.95, -116.62], [33.10, -116.70]],
  marshall: [[34.44, -117.72], [34.44, -116.65], [34.05, -116.65], [34.05, -116.80], [33.95, -116.80], [33.95, -117.70], [34.05, -117.72]],
};
const shapeOf = (rg) => SHAPES[rg.id] || rg.poly;
/* a closed path through pixel points with rounded corners (radius r, less on short edges) */
function roundD(pts, r) {
  const n = pts.length, out = [];
  for (let i = 0; i < n; i++) {
    const a = pts[(i - 1 + n) % n], b = pts[i], c = pts[(i + 1) % n];
    const la = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, lc = Math.hypot(c[0] - b[0], c[1] - b[1]) || 1;
    const ra = Math.min(r, la / 2.2), rc = Math.min(r, lc / 2.2);
    const p0 = [b[0] + (a[0] - b[0]) * ra / la, b[1] + (a[1] - b[1]) * ra / la], p1 = [b[0] + (c[0] - b[0]) * rc / lc, b[1] + (c[1] - b[1]) * rc / lc];
    out.push(`${i ? 'L' : 'M'}${p0[0].toFixed(1)} ${p0[1].toFixed(1)}Q${b[0].toFixed(1)} ${b[1].toFixed(1)} ${p1[0].toFixed(1)} ${p1[1].toFixed(1)}`);
  }
  return out.join('') + 'Z';
}
const regionD = (rg, r = 30) => roundD(shapeOf(rg).map(([la, lo]) => [fx(lo), fy(la)]), r);
const SCORE_COL = { 1: '#d8402f', 2: '#f0991e', 3: '#e6cb2e', 4: '#3aa457', 5: '#2f7fcf' };
function scoreCol(r) {
  const x = Math.max(1, Math.min(5, r)), lo = Math.floor(x), hi = Math.min(5, lo + 1), t = x - lo;
  const h = c => [1, 3, 5].map(k => parseInt(c.slice(k, k + 2), 16));
  const a = h(SCORE_COL[lo]), b = h(SCORE_COL[hi]);
  return '#' + a.map((v, k) => Math.round(v + (b[k] - v) * t).toString(16).padStart(2, '0')).join('');
}
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
const COAST = [[34.4, -118.6], [34.0, -118.2], [33.75, -118.05], [33.62, -117.93], [33.54, -117.79], [33.47, -117.71], [33.42, -117.62], [33.37, -117.56],
  [33.30, -117.47], [33.21, -117.40], [33.13, -117.34], [33.05, -117.30], [32.96, -117.27], [32.88, -117.255], [32.85, -117.28],
  [32.80, -117.26], [32.77, -117.25], [32.75, -117.255], [32.72, -117.255], [32.67, -117.245], [32.69, -117.21], [32.68, -117.185],
  [32.62, -117.14], [32.58, -117.13], [32.535, -117.125], [32.48, -117.12], [32.40, -117.10]];

const BAY = [[32.715, -117.175], [32.70, -117.155], [32.66, -117.12], [32.625, -117.105], [32.605, -117.12], [32.63, -117.14],
  [32.665, -117.165], [32.685, -117.185], [32.70, -117.215], [32.712, -117.205]];

const ROADS = [
  ['5', [[32.54, -117.04], [32.62, -117.09], [32.70, -117.15], [32.76, -117.20], [32.86, -117.22], [32.95, -117.24], [33.05, -117.28], [33.15, -117.33], [33.21, -117.37], [33.30, -117.47], [33.42, -117.61], [33.50, -117.67], [33.62, -117.71], [33.75, -117.82]], 0.55],
  ['15', [[32.70, -117.11], [32.82, -117.11], [32.95, -117.10], [33.02, -117.08], [33.12, -117.09], [33.25, -117.15], [33.40, -117.15], [33.49, -117.15], [33.58, -117.24], [33.66, -117.30], [33.75, -117.38], [33.90, -117.48], [34.06, -117.50], [34.18, -117.42], [34.30, -117.47], [34.40, -117.40]], 0.35],
  ['10', [[34.07, -117.85], [34.07, -117.60], [34.06, -117.40], [34.05, -117.20], [33.99, -117.00], [33.93, -116.80], [33.90, -116.50], [33.80, -116.20], [33.75, -116.0]], 0.5],
  ['8', [[32.765, -117.21], [32.77, -117.10], [32.79, -116.96], [32.84, -116.77], [32.835, -116.65], [32.825, -116.53], [32.79, -116.47], [32.744, -116.423], [32.70, -116.405], [32.675, -116.33], [32.665, -116.27], [32.645, -116.21], [32.66, -116.12], [32.70, -116.05], [32.74, -115.99]], 0.28],
  ['805', [[32.56, -117.05], [32.70, -117.10], [32.80, -117.15], [32.90, -117.22]], 0.3],
  ['215', [[33.58, -117.24], [33.68, -117.21], [33.78, -117.23], [33.95, -117.28], [34.07, -117.29], [34.15, -117.33], [34.20, -117.40]], 0.6],
  ['78', [[33.20, -117.36], [33.14, -117.20], [33.12, -117.09], [33.05, -116.88], [33.08, -116.60], [33.10, -116.40], [33.15, -116.10]], 0.25],
  ['94', [[32.72, -117.10], [32.72, -116.90], [32.65, -116.70], [32.60, -116.50]], 0.12],
  ['79', [[33.49, -117.15], [33.40, -116.95], [33.25, -116.73], [33.08, -116.60], [32.90, -116.55], [32.84, -116.62]], 0.3],
  ['74', [[33.50, -117.66], [33.62, -117.42], [33.66, -117.33], [33.75, -117.10], [33.80, -116.97], [33.70, -116.60]], 0.45],
];

const RANGES = [
  [[[33.85, -117.66], [33.70, -117.55], [33.58, -117.47], [33.47, -117.38]], 13, 10],      // Santa Ana Mtns
  [[[33.43, -116.98], [33.36, -116.86], [33.30, -116.74]], 14, 6],                          // Palomar
  [[[33.36, -116.66], [33.30, -116.56], [33.22, -116.52]], 12, 5],                          // Hot Springs
  [[[33.14, -116.66], [33.04, -116.62], [32.95, -116.60], [32.88, -116.54]], 13, 7],        // Volcan / Cuyamaca
  [[[32.95, -116.45], [32.86, -116.42], [32.74, -116.40], [32.62, -116.42]], 12, 6],        // Laguna
  [[[33.90, -116.74], [33.81, -116.68], [33.72, -116.62]], 18, 5],                          // San Jacinto
  [[[34.24, -117.42], [34.24, -117.25], [34.22, -117.05], [34.18, -116.85]], 15, 9],      // San Bernardino Mtns
  [[[34.30, -117.80], [34.27, -117.62], [34.26, -117.50]], 15, 5],                        // San Gabriel Mtns
  [[[33.62, -116.48], [33.52, -116.38], [33.44, -116.27]], 13, 5],                          // Santa Rosa Mtns
  [[[32.92, -116.82], [32.89, -116.78]], 9, 2],                                             // El Cajon Mtn
  [[[32.62, -116.88], [32.58, -116.82]], 9, 2],                                             // Otay Mtn
  [[[33.02, -116.98], [33.00, -116.94]], 7, 2],                                             // Woodson / Poway hills
];

const TOWNS = [['San Diego', 32.72, -117.16, 3], ['Tijuana', 32.52, -117.03, 2], ['Oceanside', 33.20, -117.38, 2], ['Escondido', 33.12, -117.09, 2],
  ['El Cajon', 32.79, -116.96, 2], ['Ramona', 33.04, -116.87, 1], ['Julian', 33.08, -116.60, 1], ['Temecula', 33.49, -117.15, 2],
  ['Lake Elsinore', 33.68, -117.33, 1], ['Riverside', 33.95, -117.40, 2], ['San Bernardino', 34.11, -117.29, 2], ['Lake Arrowhead', 34.25, -117.19, 1], ['Hemet', 33.75, -116.97, 2], ['Borrego Springs', 33.26, -116.37, 1], ['Alpine', 32.84, -116.77, 1]];

const SITES = [['Torrey Pines', 32.890, -117.252], ['Little Black', 32.988, -117.122], ['Blossom', 32.877, -116.848], ['Otay', 32.574, -116.894],
  ["Whale's V", 32.645, -116.887, 'left'], ['Laguna', 32.934, -116.482], ['Horse / Fuzz', 32.744, -116.423], ['Elsinore', 33.630, -117.371], ['Soboba', 33.822, -116.959], ['Marshall', 34.210, -117.303, 'left']];

const SUMMITS = [['Palomar Mtn', 33.363, -116.836, 6140], ['Hot Springs Mtn', 33.312, -116.582, 6533], ['Cuyamaca Pk', 32.947, -116.606, 6512],
    ['Laguna Mtns', 32.867, -116.422, 6271], ['El Cajon Mtn', 32.902, -116.807, 3675], ['Otay Mtn', 32.601, -116.846, 3566],
    ['Santiago Pk', 33.711, -117.534, 5689], ['San Jacinto Pk', 33.815, -116.679, 10834], ['San Gorgonio', 34.099, -116.825, 11503],
    ['Toro Pk', 33.524, -116.425, 8716]];
const SITE_NAME = { santabarbara: 'Santa Barbara', owens: 'Owens', torrey: 'Torrey', lb: 'Little Black', blossom: 'Blossom', otay: 'Otay', whalesv: "Whale's V", lagunahorse: 'Laguna', elsinore: 'Elsinore', soboba: 'Soboba', marshall: 'Marshall' };
const WHY_TXT = { offshore: 'offshore flow aloft', otb: 'over the back', cross: 'cross wind', windy: 'blown out', strong: 'strong on launch', gusty: 'gusty',
  lid: 'low lid', weak: 'weak thermals', aloft: 'strong wind aloft', light: 'too light', aloftdir: 'wrong flow aloft', drift: 'strong drift' };
// the radar's verdict for a region on a date: its best launch, score, label and reasons
function radarVerdict(radar, regionId, date) {
  const rd = radar && (radar.days || []).find(x => x.date === date);
  if (!rd) return null;
  const ids = (REGION_SITES[regionId] || []).filter(id => rd.sites?.[id]?.rating != null);
  if (!ids.length) return null;
  const id = ids.reduce((a, b) => (rd.sites[b].rating > rd.sites[a].rating ? b : a));
  const c = rd.sites[id], v = Math.round(c.rating * 2) / 2;
  const why = (c.why || []).map(k => WHY_TXT[k] || k).slice(0, 2).join(', ');
  return { site: SITE_NAME[id] || id, score: v, label: c.label || '', why: v < 2.5 ? why : '', color: scoreCol(v) };
}
const REGION_SITES = { coast: ['torrey'], north: ['lb'], east: ['blossom'], south: ['otay', 'whalesv'], mountains: ['lagunahorse'],
  inland_empire: ['elsinore', 'soboba'], marshall: ['marshall'], santabarbara: ['santabarbara'], owens: ['owens'] };

// the trip areas, toward where they are: Santa Barbara in a band above the map, top left (west-northwest); Owens top
// right (north, inland), from the band down into the map's empty high-desert corner
const TOP = 150;
// trip-area insets: map box [x, y, w, h] in map pixels, geographic bounds [lat0, lat1, lon0, lon1], a coast line
// where there is one, and the launches
const INSETS = [
  { id: 'santabarbara', label: 'SANTA BARBARA ↖', box: [0, -TOP + 6, 440, TOP - 18], bounds: [34.36, 34.62, -119.95, -119.08],
    coast: [[34.41, -119.98], [34.42, -119.85], [34.405, -119.70], [34.42, -119.60], [34.40, -119.52], [34.37, -119.43], [34.34, -119.30], [34.28, -119.20], [34.25, -119.05]],
    sites: [['EJ Bowl · Skyport', 34.49, -119.70], ['Ojai', 34.5023, -119.169, 'end']] },
  { id: 'owens', label: 'OWENS ↗', box: [FM.W - 140, -TOP + 6, 140, TOP + 270], bounds: [36.35, 37.65, -118.55, -117.85],
    sites: [["Walt's Pt", 36.4727, -118.1149], ["Flynn's", 37.3884, -118.295], ['Paiute', 37.5215, -118.295]] },
];

// region lettering: [lat, lon], rotation, size
const NAME_AT = {   // placed by a collision search against every other label
  coast: [[33.00, -117.37], -62, 17], north: [[33.28, -117.12], -66, 17], east: [[33.01, -116.70], -6, 14], south: [[32.72, -116.79], -4, 11],
  mountains: [[32.78, -116.52], -80, 17], palmsj: [[33.70, -116.40], -60, 14],
  marshall: [[34.05, -117.39], -4, 17], inland_empire: [[33.88, -117.22], -3, 18] };

const BOXES = [];
function box(kind, x, y, w, h, rot = 0, anchor = 'start') {
  const cx = anchor === 'middle' ? x : anchor === 'end' ? x - w / 2 : x + w / 2;
  BOXES.push({ kind, cx, cy: y - h * 0.35, w, h, rot });
}
const rect = (kind, cx, cy, w, h) => BOXES.push({ kind, cx, cy, w, h, rot: 0 });
const hitRect = (cx, cy, w, h, kinds) => BOXES.some(b => kinds.includes(b.kind) && Math.abs(b.cx - cx) < (b.w + w) / 2 + 1 && Math.abs(b.cy - cy) < (b.h + h) / 2 + 1);
const tw = (t, fs, k = 0.56, ls = 0) => t.length * (fs * k + ls);
function clashes(x, y, w, h, anchor, kinds) {
  const cx = anchor === 'middle' ? x : anchor === 'end' ? x - w / 2 : x + w / 2, cy = y - h * 0.35;
  return BOXES.some(b => kinds.includes(b.kind) && Math.abs(b.cx - cx) < (b.w + w) / 2 + 2 && Math.abs(b.cy - cy) < (b.h + h) / 2 + 1);
}
const SANS = "Inter, 'Work Sans', -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif";

// a region's colour value for a day: the radar's score for its launches, or its own score where it has no launch
function regionRate(rg, dd, radar) {
  if (rg.own_score) return dd?.summary?.score == null ? null : Math.round(dd.summary.score * 2) / 2;
  const vd = radarVerdict(radar, rg.id, dd?.date);
  const v = vd ? vd.score : dd?.summary?.score;
  return v == null ? null : Math.round(v * 2) / 2;
}

// thumbnail for the day buttons: water, coast and the regions in that day's colours
function miniMapSVG(D, day, radar) {
  const { W, H } = FM;
  const o = [`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet" aria-hidden="true">`,
    `<rect width="${W}" height="${H}" fill="#f5f4f0"/>`,
    `<polygon points="${COAST.map(P).join(' ')} -50,${H + 50} -50,-50" fill="#cfe2ee"/>`];
  for (const rg of D.regions.filter(x => !x.inset)) {
    const dd = rg.days.find(x => x.date === (D.regions[0].days[day] || {}).date) || rg.days[Math.min(day, rg.days.length - 1)];
    const v = regionRate(rg, dd, radar);
    o.push(`<path d="${regionD(rg, 22)}" fill="${v != null ? scoreCol(v) : '#cbd5e1'}" fill-opacity=".6" stroke="#fff" stroke-width="8" stroke-linejoin="round"/>`);
  }
  o.push('</svg>');
  return o.join('');
}

/* every point the numbers are read at: the SkyGram's (per region) and the radar's (launches and height points of
   each site, from sites.json); "inset" names the trip-area inset a point is drawn in */
function measurePoints(D, sites) {
  const insetOf = (la, lo) => { for (const ins of INSETS) { const [a0, a1, b0, b1] = ins.bounds; if (la >= a0 && la <= a1 && lo >= b0 && lo <= b1) return ins.id; } return null; };
  const out = [];
  for (const rg of D.regions || []) for (const p of rg.points || [])
    out.push({ lat: p.lat, lon: p.lon, name: `SkyGram ${rg.name}: ${p.name}`, sg: true, inset: rg.inset ? rg.id : insetOf(p.lat, p.lon) });
  for (const s of sites || []) {
    const pts = [...(s.launches || (s.lat != null ? [{ name: s.short || s.name, lat: s.lat, lon: s.lon }] : [])), ...(s.height_points || [])];
    for (const p of pts) if (p.lat != null) out.push({ lat: p.lat, lon: p.lon, name: `${s.short || s.name}: ${p.name}${p.elev_ft ? ` (${p.elev_ft.toLocaleString('en-US')} ft)` : ''}`, sg: false, inset: insetOf(p.lat, p.lon) });
  }
  return out;
}

function mapSVG(D, day = 0, radar = null, opts = {}) {
  const MTN = opts.mtn || 'peaks';
  BOXES.length = 0;
  const { W, H } = FM, f = v => v.toFixed(1), r = rng(7);
  const LAND = '#f5f4f0', WATER = '#cfe2ee', SHORE = '#9dbdd2', INK = '#1f2937', MUTED = '#6b7280', ROAD = '#e2b36a';
  const rate = (rg, dd) => regionRate(rg, dd, radar);
  const o = [];
  const io = [];   // the insets, drawn outside the map's frame
  o.push(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 ${-TOP} ${W} ${H + TOP}" font-family="${SANS}" fill="${INK}">`);
  o.push(`<defs>
    <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="10"/></filter>
    <filter id="relief" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7"/></filter>
    <filter id="shadow" x="-10%" y="-10%" width="120%" height="140%"><feDropShadow dx="0" dy="1.5" stdDeviation="2" flood-color="#000" flood-opacity=".18"/></filter>
    <clipPath id="frame"><rect width="${W}" height="${H}" rx="12"/></clipPath>
  </defs><g clip-path="url(#frame)">`);
  o.push(`<rect width="${W}" height="${H}" fill="${LAND}"/>`);
  // desert tint east of the crest
  o.push(`<polygon points="${[[34.46, -116.62], [34.46, -116.0], [32.4, -116.0], [32.4, -116.30], [32.75, -116.33], [33.0, -116.40], [33.25, -116.45], [33.45, -116.50], [33.75, -116.62]].map(P).join(' ')}" fill="#f1e9d8" filter="url(#relief)"/>`);
  // soft relief along the ranges (relief style)
  o.push(`<g fill="#d9d6cc" opacity="${MTN === 'relief' ? .75 : .35}" filter="url(#relief)">`);
  for (const [spine, size, n] of RANGES) {
    for (let i = 0; i <= n * 2; i++) {
      const t = i / (n * 2), seg = t * (spine.length - 1), k = Math.min(spine.length - 2, Math.floor(seg)), u = seg - k;
      const la = spine[k][0] + (spine[k + 1][0] - spine[k][0]) * u, lo = spine[k][1] + (spine[k + 1][1] - spine[k][1]) * u;
      o.push(`<circle cx="${f(fx(lo))}" cy="${f(fy(la))}" r="${f(size * (1.5 + r() * 0.6))}"/>`);
    }
  }
  o.push(`</g>`);
  // water
  o.push(`<polygon points="${COAST.map(P).join(' ')} -50,${H + 50} -50,-50" fill="${WATER}"/>`);
  o.push(`<polyline points="${COAST.map(P).join(' ')}" fill="none" stroke="${SHORE}" stroke-width="1.3" stroke-linejoin="round"/>`);
  o.push(`<polygon points="${BAY.map(P).join(' ')}" fill="${WATER}" stroke="${SHORE}"/>`);
  o.push(`<ellipse cx="${f(fx(-117.355))}" cy="${f(fy(33.665))}" rx="9" ry="5" transform="rotate(-25 ${f(fx(-117.355))} ${f(fy(33.665))})" fill="${WATER}" stroke="${SHORE}"/>`);
  o.push(`<path d="M${f(fx(-117.125))} ${f(fy(32.535))} L${W} ${f(fy(32.62))}" stroke="#a3a3a3" stroke-width="1" stroke-dasharray="6 4" fill="none"/>`);
  o.push(`<text x="${f(fx(-116.55))}" y="${f(fy(32.57) + 14)}" font-size="10" fill="${MUTED}" letter-spacing="2">MEXICO</text>`);
  // regions: a rim in the score colour just inside each border (the map stays readable) + thin white borders
  const regs = D.regions;
  for (const rg of regs.filter(x => !x.inset)) {
    const v = rate(rg, rg.days[Math.min(day, rg.days.length - 1)]), d = regionD(rg);
    o.push(`<clipPath id="rc_${rg.id}"><path d="${d}"/></clipPath><path d="${d}" clip-path="url(#rc_${rg.id})" fill="${v != null ? scoreCol(v) : '#cbd5e1'}" fill-opacity=".14" stroke="${v != null ? scoreCol(v) : '#cbd5e1'}" stroke-width="14" stroke-opacity=".85" stroke-linejoin="round"/>`);
  }
  for (const rg of regs.filter(x => !x.inset)) o.push(`<path d="${regionD(rg)}" fill="none" stroke="#ffffff" stroke-width="1.6" stroke-opacity=".9"/>`);
  // mountains over the colours, in the chosen style
  const along = (spine, n, cb) => { for (let i = 0; i <= n; i++) {
    const t = i / n, seg = t * (spine.length - 1), k = Math.min(spine.length - 2, Math.floor(seg)), u = seg - k;
    cb(spine[k][0] + (spine[k + 1][0] - spine[k][0]) * u, spine[k][1] + (spine[k + 1][1] - spine[k][1]) * u, k, i);
  } };
  const rr = rng(11);
  if (MTN === 'relief') {
    o.push(`<g fill="#4a3f2c" opacity=".17" filter="url(#relief)">`);
    for (const [spine, size, n] of RANGES) along(spine, n * 2, (la, lo) => o.push(`<circle cx="${f(fx(lo))}" cy="${f(fy(la))}" r="${f(size * (1.25 + rr() * 0.5))}"/>`));
    o.push(`</g>`);
  } else if (MTN === 'peaks') {
    // flat two-tone peak symbols: lit left face, shaded right face
    for (const [spine, size, n] of RANGES) along(spine, Math.round(n * 1.6), (la, lo) => {
      const x = fx(lo) + (rr() - 0.5) * size * 0.9, y = fy(la) + (rr() - 0.5) * size * 0.9, h = size * (0.75 + rr() * 0.45), w = h * 0.85;
      o.push(`<path d="M${f(x - w)} ${f(y)} L${f(x)} ${f(y - h)} L${f(x)} ${f(y)} Z" fill="#8c8270"/><path d="M${f(x)} ${f(y - h)} L${f(x + w)} ${f(y)} L${f(x)} ${f(y)} Z" fill="#5b5141"/>`);
    });
  } else if (MTN === 'contours') {
    // stylised elevation rings: nested outlines around each range spine
    o.push(`<defs>` + RANGES.map(([spine, size], ri) => [3.4, 2.5, 1.6, 0.8].map((m, li) => {
      const d = 'M' + spine.map(P).join(' L'), w = size * m * 2;
      return `<mask id="ct${ri}_${li}" maskUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}"><rect width="${W}" height="${H}" fill="#000"/><path d="${d}" stroke="#fff" stroke-width="${f(w)}" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="${d}" stroke="#000" stroke-width="${f(w - 2.4)}" stroke-linecap="round" stroke-linejoin="round" fill="none"/></mask>`;
    }).join('')).join('') + `</defs>`);
    RANGES.forEach((r0, ri) => [0, 1, 2, 3].forEach(li => o.push(`<rect width="${W}" height="${H}" fill="#5b5141" opacity="${(0.28 + li * 0.14).toFixed(2)}" mask="url(#ct${ri}_${li})"/>`)));
  } else if (MTN === 'ridges') {
    // crest line with short hachure ticks down both slopes
    for (const [spine, size, n] of RANGES) {
      const pts = spine.map(([la, lo]) => [fx(lo), fy(la)]);
      o.push(`<polyline points="${pts.map(p => p.map(f).join(',')).join(' ')}" fill="none" stroke="#5b5141" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>`);
      along(spine, n * 4, (la, lo, k) => {
        const [x1, y1] = pts[k], [x2, y2] = pts[k + 1], L = Math.hypot(x2 - x1, y2 - y1) || 1, nx = -(y2 - y1) / L, ny = (x2 - x1) / L;
        const x = fx(lo), y = fy(la), len = size * (0.55 + rr() * 0.35);
        o.push(`<path d="M${f(x + nx * 1.5)} ${f(y + ny * 1.5)} l${f(nx * len)} ${f(ny * len)} M${f(x - nx * 1.5)} ${f(y - ny * 1.5)} l${f(-nx * len)} ${f(-ny * len)}" stroke="#5b5141" stroke-width="1.1" stroke-linecap="round" opacity=".7"/>`);
      });
    }
  }
  // where the numbers come from (drawn further down): the SkyGram's points and the radar's launches and height points
  const RADAR_COL = '#d23a2a', SG_COL = '#2563eb';
  const mpts = measurePoints(D, opts.sites);
  for (const m of mpts) if (!m.inset) rect('pt', fx(m.lon), fy(m.lat), 9, 9);
  // label placement first, so no text sits on a point or on other text: the launch pills on their usual side (the
  // other side when that one is taken), then the towns' names right, left, above or below their dot
  const sitePl = SITES.map(([n, la, lo, side]) => {
    const x = fx(lo), y = fy(la), lw = tw(n, 11.5, 0.6) + 12;
    rect('site', x, y - 6, 18, 22);
    const sides = side === 'left' ? ['left', 'right'] : ['right', 'left'];
    const pick = sides.find(sd => !hitRect(sd === 'left' ? x - 12 - lw / 2 : x + 12 + lw / 2, y + 2.5, lw, 17, ['pt', 'site'])) || sides[0];
    const px = pick === 'left' ? x - 12 - lw : x + 12;
    rect('site', px + lw / 2, y + 2.5, lw, 17);
    return [n, x, y, px, lw];
  });
  const townPl = TOWNS.map(([n, la, lo, sz]) => {
    const x = fx(lo), y = fy(la), fs = 10 + sz, w = tw(n, fs, 0.56), h = fs + 2;
    rect('town', x, y, 8, 8);
    const pref = x > W - 130 ? ['l', 'r', 'u', 'd'] : ['r', 'l', 'u', 'd'];
    const at = { r: [x + 7 + w / 2, y], l: [x - 7 - w / 2, y], u: [x, y - 11], d: [x, y + 12] };
    const k = pref.find(q => !hitRect(at[q][0], at[q][1], w, h, ['pt', 'site', 'town'])) || pref[0];
    rect('town', at[k][0], at[k][1], w, h);
    return [n, x, y, sz, k, at[k]];
  });
  // roads: white casing + warm line, small grey route labels
  for (const [num, pts, at] of ROADS) {
    const d = pts.map(P).join(' ');
    o.push(`<polyline points="${d}" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round" stroke-linecap="round" opacity=".9"/>`);
    o.push(`<polyline points="${d}" fill="none" stroke="${ROAD}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>`);
    const k = Math.min(pts.length - 2, Math.floor(at * (pts.length - 1))), a = pts[k], b = pts[k + 1];
    const sx = (fx(a[1]) + fx(b[1])) / 2, sy = (fy(a[0]) + fy(b[0])) / 2, iw = num.length > 2 ? 24 : 18;
    if (hitRect(sx, sy - 0.5, iw, 13, ['site', 'town', 'shield', 'pt'])) continue;
    rect('shield', sx, sy - 0.5, iw, 13);
    o.push(`<g transform="translate(${f(sx)} ${f(sy)})"><rect x="${-iw / 2}" y="-7" width="${iw}" height="13" rx="3" fill="#fff" stroke="#9ca3af" stroke-width=".8"/><text y="3.2" font-size="9" font-weight="700" text-anchor="middle" fill="#4b5563">${num}</text></g>`);
  }
  // the points: SkyGram's open blue rings, the radar's red dots; hover / long-press shows the name
  for (const m of mpts) {
    const x = fx(m.lon), y = fy(m.lat);
    if (x < 4 || x > W - 4 || y < 4 || y > H - 4 || m.inset) continue;
    o.push(m.sg ? `<circle cx="${f(x)}" cy="${f(y)}" r="3.4" fill="#fff" fill-opacity=".7" stroke="${SG_COL}" stroke-width="1.5"><title>${m.name}</title></circle>`
                : `<circle cx="${f(x)}" cy="${f(y)}" r="2.8" fill="${RADAR_COL}" stroke="#fff" stroke-width=".9"><title>${m.name}</title></circle>`);
  }
  // summits
  for (const [n, la, lo, ft] of SUMMITS) {
    const x = fx(lo), y = fy(la);
    if (x < 8 || x > W - 8 || y < 8 || y > H - 8) continue;
    const sw = tw(n + ' ' + ft.toLocaleString('en-US') + "'", 9);
    if (hitRect(x + 6 + sw / 2, y, sw, 10, ['site', 'town', 'shield', 'pt', 'summit']) || hitRect(x, y - 1, 9, 9, ['site', 'town', 'shield', 'pt', 'summit'])) continue;
    rect('summit', x + 6 + sw / 2, y, sw, 10); rect('summit', x, y - 1, 9, 9);
    o.push(`<path d="M${f(x)} ${f(y - 4.5)} l4.2 7 h-8.4 z" fill="#5b5141"/>`);
    o.push(`<text x="${f(x + 6)}" y="${f(y + 3)}" font-size="9" fill="#6b6457" stroke="${LAND}" stroke-width="2.5" paint-order="stroke">${n} ${ft.toLocaleString('en-US')}′</text>`);
  }
  // towns
  for (const [n, x, y, sz, k, [lx, ly]] of townPl) {
    const fs = 10 + sz;
    o.push(`<circle cx="${f(x)}" cy="${f(y)}" r="${sz >= 3 ? 3.6 : 2.6}" fill="#4b5563" stroke="#fff" stroke-width="1.4"/>`);
    o.push(`<text x="${f(lx)}" y="${f(ly + fs * 0.36)}" text-anchor="middle" font-size="${fs}" font-weight="${sz >= 3 ? 600 : 500}" fill="#374151" stroke="${LAND}" stroke-width="3" stroke-opacity=".9" paint-order="stroke">${n}</text>`);
  }
  // launch sites: orange pin with a white glider, label in a white pill
  for (const [n, x, y, px, lw] of sitePl) {
    o.push(`<g filter="url(#shadow)"><path d="M${f(x)} ${f(y + 9)} c-2 -4 -9 -8 -9 -15 a9 9 0 0 1 18 0 c0 7 -7 11 -9 15z" fill="#ea580c" stroke="#fff" stroke-width="1.6"/>
      <path d="M${f(x - 5)} ${f(y - 6)} q5 -5 10 0 M${f(x - 4.5)} ${f(y - 6)} L${f(x)} ${f(y - 1)} L${f(x + 4.5)} ${f(y - 6)}" fill="none" stroke="#fff" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></g>`);
    o.push(`<g filter="url(#shadow)"><rect x="${f(px)}" y="${f(y - 6)}" width="${f(lw)}" height="17" rx="8.5" fill="#fff"/></g>`);
    o.push(`<text x="${f(px + lw / 2)}" y="${f(y + 6.3)}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#9a3412">${n}</text>`);
  }
  // range names (atlas style); a rotated label is checked with its bounding box
  const RANGE_NAMES = [['SANTA ANA MTNS', 33.66, -117.52, -58], ['SAN BERNARDINO MTNS', 34.30, -116.93, -4], ['SAN JACINTO MTNS', 33.70, -116.63, -62],
    ['SANTA ROSA MTNS', 33.47, -116.31, -42], ['LAGUNA MTNS', 32.70, -116.41, -80], ['PALOMAR MTN', 33.40, -116.93, -30], ['CUYAMACA MTNS', 33.00, -116.53, -70]];
  const OFFS = [[0, 0]];
  for (const d of [0.03, 0.06, 0.09, 0.12]) for (const [a1, b1] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]]) OFFS.push([a1 * d, b1 * d]);
  for (const [n, la0, lo0, rot] of RANGE_NAMES) {
    const w = tw(n, 10, 0.62, 2.2), h = 10, a = Math.abs(rot) * Math.PI / 180;
    const bw = w * Math.cos(a) + h * Math.sin(a), bh = w * Math.sin(a) + h * Math.cos(a);
    const spot = OFFS.map(([dla, dlo]) => [fx(lo0 + dlo), fy(la0 + dla)]).find(([x, y]) =>
      x - bw / 2 > 6 && x + bw / 2 < W - 6 && y - bh / 2 > 6 && y + bh / 2 < H - 6 &&
      !clashes(x, y + bh * 0.35, bw, bh, 'middle', ['site', 'town', 'shield', 'summit', 'title', 'compass', 'range', 'pt']));
    if (!spot) continue;
    const [x, y] = spot;
    box('range', x, y + bh * 0.35, bw, bh, 0, 'middle');
    o.push(`<text x="${f(x)}" y="${f(y + 3.5)}" transform="rotate(${rot} ${f(x)} ${f(y)})" text-anchor="middle" font-size="10" font-style="italic" font-weight="600" letter-spacing="2.2" fill="#5b5141" stroke="#fff" stroke-width="2.5" stroke-opacity=".6" paint-order="stroke">${n}</text>`);
  }
  // trip areas as insets, placed toward where they really are: Owens to the north, Santa Barbara to the west-northwest
  for (const ins of INSETS) {
    const rg = regs.find(x => x.id === ins.id);
    if (!rg) continue;
    const [bx, by, bw, bh] = ins.box, [la0, la1, lo0, lo1] = ins.bounds, pad = 8;
    const ix = lo => bx + pad + (lo - lo0) / (lo1 - lo0) * (bw - 2 * pad), iy = la => by + 22 + (la1 - la) / (la1 - la0) * (bh - 22 - pad);
    const IP = ([la, lo]) => `${f(ix(lo))},${f(iy(la))}`;
    const v = rate(rg, rg.days[Math.min(day, rg.days.length - 1)]);
    io.push(`<g filter="url(#shadow)"><rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="10" fill="${LAND}"/></g>`);
    io.push(`<clipPath id="ic_${ins.id}"><rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="10"/></clipPath><g clip-path="url(#ic_${ins.id})">`);
    if (ins.coast) io.push(`<polygon points="${ins.coast.map(IP).join(' ')} ${bx - 20},${by + bh + 20}" fill="${WATER}" stroke="${SHORE}" stroke-width="1.1"/>`);
    const idd = roundD(rg.poly.map(([la, lo]) => [ix(lo), iy(la)]), 9);
    io.push(`<clipPath id="ri_${ins.id}"><path d="${idd}"/></clipPath><path d="${idd}" clip-path="url(#ri_${ins.id})" fill="${v != null ? scoreCol(v) : '#cbd5e1'}" fill-opacity=".14" stroke="${v != null ? scoreCol(v) : '#cbd5e1'}" stroke-width="10" stroke-opacity=".85" stroke-linejoin="round"/><path d="${idd}" fill="none" stroke="#fff" stroke-width="1.4"/>`);
    for (const m of mpts.filter((q) => q.inset === ins.id)) {
      const x = ix(m.lon), y = iy(m.lat);
      io.push(m.sg ? `<circle cx="${f(x)}" cy="${f(y)}" r="2.8" fill="#fff" fill-opacity=".7" stroke="${SG_COL}" stroke-width="1.3"><title>${m.name}</title></circle>`
                  : `<circle cx="${f(x)}" cy="${f(y)}" r="2.4" fill="${RADAR_COL}" stroke="#fff" stroke-width=".8"><title>${m.name}</title></circle>`);
    }
    // inset labels: right, left, above or below their launch, wherever no point or other label sits
    const taken = mpts.filter((q) => q.inset === ins.id).map((q) => [ix(q.lon), iy(q.lat), 8, 8]).concat(ins.sites.map(([, la, lo]) => [ix(lo), iy(la), 9, 9]));
    const free = (cx, cy, w, h, self) => cx - w / 2 > bx + 2 && cx + w / 2 < bx + bw - 2 && cy - h / 2 > by + 18 && cy + h / 2 < by + bh - 2 &&
      !taken.some(([tx, ty, tw_, th], i) => i !== self && Math.abs(tx - cx) < (tw_ + w) / 2 && Math.abs(ty - cy) < (th + h) / 2);
    for (const [si, [n, la, lo, anc]] of ins.sites.entries()) {
      const x = ix(lo), y = iy(la), lw = tw(n, 9.5, 0.6), self = taken.length - ins.sites.length + si;
      const opts_ = { r: [x + 6 + lw / 2, y], l: [x - 6 - lw / 2, y], u: [x, y - 10], d: [x, y + 11], u2: [x, y - 16], d2: [x, y + 17], u3: [x, y - 23], d3: [x, y + 24] };
      const order = anc === 'end' ? ['l', 'u', 'd', 'u2', 'd2', 'u3', 'd3', 'r'] : ['r', 'l', 'u', 'd', 'u2', 'd2', 'u3', 'd3'];
      const k = order.find((q) => free(opts_[q][0], opts_[q][1], lw, 11, self)) || order[0];
      taken.push([opts_[k][0], opts_[k][1], lw, 11]);
      ins._lab = ins._lab || {}; ins._lab[n] = opts_[k];
      io.push(`<circle cx="${f(x)}" cy="${f(y)}" r="3.6" fill="#ea580c" stroke="#fff" stroke-width="1.3"/>`);
      const [lx, ly] = ins._lab[n];
      io.push(`<text x="${f(lx)}" y="${f(ly + 3.4)}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#9a3412" stroke="${LAND}" stroke-width="2.5" paint-order="stroke">${n}</text>`);
    }
    io.push(`</g><rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="10" fill="none" stroke="#d1d5db"/>`);
    io.push(`<text x="${bx + 10}" y="${by + 15}" font-size="9.5" font-weight="800" letter-spacing="1.2" fill="${MUTED}">${ins.label}</text>`);
    io.push(`<g class="rg" data-id="${rg.id}" style="cursor:pointer"><rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="10" fill="#000" fill-opacity="0"/></g>`);
  }
  // tap targets: the whole region (names live in the panel that opens; the map shows colour only)
  for (const rg of regs.filter(x => !x.inset)) o.push(`<g class="rg" data-id="${rg.id}" style="cursor:pointer"><path d="${regionD(rg)}" fill="#000" fill-opacity="0"/></g>`);
  // title card + north arrow (top right), scale bar
  const tx = 452, ty = -TOP + 6;   // title card in the band, between the two trip areas
  io.push(`<g filter="url(#shadow)"><rect x="${tx}" y="${ty}" width="196" height="52" rx="10" fill="#fff"/></g>`);
  io.push(`<text x="${tx + 14}" y="${ty + 23}" font-size="16" font-weight="800" letter-spacing="-.01em">SD Radar Regions</text>`);
  io.push(`<text x="${tx + 14}" y="${ty + 40}" font-size="10.5" fill="${MUTED}">${D.regions[0].days[Math.min(day, D.regions[0].days.length - 1)]?.label || ''} · colour = score</text>`);
  const cx = W - 176, cy = 34;
  box('compass', cx, cy + 12, 30, 40, 0, 'middle');
  o.push(`<g transform="translate(${cx} ${cy})" filter="url(#shadow)"><circle r="13" fill="#fff"/><path d="M0 -9 L4.5 5 L0 2.4 L-4.5 5 Z" fill="${INK}"/></g><text x="${cx}" y="${cy - 17}" text-anchor="middle" font-size="10" font-weight="700" fill="${MUTED}">N</text>`);
  if (mpts.length) {
    const kx = W - 214, ky = H - 74;
    o.push(`<g filter="url(#shadow)"><rect x="${kx}" y="${ky}" width="196" height="36" rx="8" fill="#fff" fill-opacity=".95"/></g>`);
    o.push(`<circle cx="${kx + 12}" cy="${ky + 12}" r="2.8" fill="${RADAR_COL}"/><text x="${kx + 20}" y="${ky + 15}" font-size="9.5" fill="${MUTED}">radar: launches and height points</text>`);
    o.push(`<circle cx="${kx + 12}" cy="${ky + 26}" r="3.2" fill="#fff" stroke="${SG_COL}" stroke-width="1.5"/><text x="${kx + 20}" y="${ky + 29}" font-size="9.5" fill="${MUTED}">SkyGram points</text>`);
  }
  const mi = 10 / 69 / Math.cos(33.2 * Math.PI / 180) / (FM.lon1 - FM.lon0) * W;
  o.push(`<g transform="translate(${f(W - 22 - mi)} ${H - 22})"><rect width="${f(mi)}" height="4" rx="2" fill="#9ca3af"/><rect width="${f(mi / 2)}" height="4" rx="2" fill="#4b5563"/><text y="-5" font-size="9.5" fill="${MUTED}">0</text><text x="${f(mi)}" y="-5" font-size="9.5" text-anchor="end" fill="${MUTED}">10 mi</text></g>`);
  o.push(`</g><rect x=".5" y=".5" width="${W - 1}" height="${H - 1}" rx="12" fill="none" stroke="#d1d5db"/>`);
  o.push(...io);
  o.push('</svg>');
  return o.join('\n');
}

if (typeof module !== 'undefined') module.exports = { mapSVG, miniMapSVG, regionRate, scoreCol, radarVerdict, BOXES, FM };
