// Does "days like this" say anything? For every flown day: the middle height gain of the closest other flown days at the
// same site, against what was flown, next to the radar's own top and score. Also how many days find a match.
const fs = require("fs"); require("../ui/dayslike.js"); const D = globalThis.DaysLike;
const rank = (v) => { const i = v.map((x, k) => [x, k]).sort((a, b) => a[0] - b[0]); const r = []; i.forEach(([, k], n) => { r[k] = n; }); return r; };
const corr = (a, b) => { const m = (v) => v.reduce((x, y) => x + y, 0) / v.length, A = m(a), B = m(b); let x = 0, y = 0, z = 0; a.forEach((v, i) => { x += (v - A) * (b[i] - B); y += (v - A) ** 2; z += (b[i] - B) ** 2; }); return x / Math.sqrt(y * z); };
const med = (v) => { const s = [...v].sort((a, b) => a - b); return s[(s.length - 1) / 2 | 0] / 2 + s[s.length / 2 | 0] / 2; };
const P = [];
for (const s of ["torrey", "lb", "blossom", "elsinore", "soboba", "otay", "whalesv", "lagunahorse", "marshall"]) {
  const days = JSON.parse(fs.readFileSync(`data/days/${s}.json`)).days.map(D.row), ridge = s === "torrey"; let any = 0, fl = 0, n = 0; const near = [];
  days.forEach((t, i) => { if (i % 5) return; const r = D.find(t, days, ridge); n++; any += r.near.length + r.flown.length > 0; fl += r.flown.length > 0; if (r.near[0]) near.push(r.near[0].d); });
  console.log(s.padEnd(12), days.length, "days; any match", Math.round(100 * any / n) + "%, a flown match", Math.round(100 * fl / n) + "%, closest (median)", med(near).toFixed(2));
  if (!ridge) days.filter((x) => x.n).forEach((t) => { const r = D.find(t, days, ridge).flown; if (r.length) P.push([med(r.map((x) => x.gain)), t.gain, t.top, t.rating, r[0].d, s]); });
}
const c = (k, Q) => corr(rank(Q.map((p) => p[k])), rank(Q.map((p) => p[1]))).toFixed(2);
console.log("flown thermal days with a flown match:", P.length, "| rank r with height flown: closest days", c(0, P), " radar top", c(2, P), " radar score", c(3, P));
console.log("typical miss (ft):", Math.round(med(P.map((p) => Math.abs(p[0] - p[1])))), "| always the average day:", Math.round(med(P.map((p) => Math.abs(med(P.map((q) => q[1])) - p[1])))));
