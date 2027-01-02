// How telling is "days like this"? Each flown thermal day is hidden in turn; its height over launch is guessed as the
// middle of the flights the button would list, and compared with what was flown.   node scripts/history/days_like_check.js
const fs = require("fs"); require("../ui/dayslike.js"); const D = globalThis.DaysLike;
const med = (v) => { const s = [...v].sort((a, b) => a - b); return (s[(s.length - 1) >> 1] + s[s.length >> 1]) / 2; };
const P = [];
JSON.parse(fs.readFileSync("data/days/sites.json")).filter((s) => !D.isRidge(s)).forEach((s) => {
  const days = JSON.parse(fs.readFileSync(`data/days/${s}.json`)).days, base = days.map((x) => Math.max(...x.fl.map((f) => f.gain)));
  days.forEach((t, i) => { const F = D.find(t, days.filter((x) => x !== t), false); if (F.length) P.push({ s, like: F[0].like, guess: med(F.map((f) => f.gain)), got: base[i], avg: med(base.filter((_, k) => k !== i)) }); });
});
const miss = (Q, k) => Math.round(med(Q.map((p) => Math.abs(p[k] - p.got))));
[["all", 0, 101], ["best match 80%+", 80, 101], ["60-79%", 60, 80], ["under 60%", 0, 60]].forEach(([n, a, b]) => { const Q = P.filter((p) => p.like >= a && p.like < b); if (Q.length) console.log(n.padEnd(16), Q.length, "days; typical miss", miss(Q, "guess"), "ft | site's usual height", miss(Q, "avg"), "ft"); });
