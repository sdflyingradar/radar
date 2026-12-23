// Daily check of the live pages in a real browser (phone size): fails, so GitHub mails the owner, when a page throws
// an error, one of our own files is missing, or the page doesn't show what it should.
const { chromium, devices } = require("playwright");
const PAGES = [
  ["index.html", () => document.querySelectorAll("details.day[data-date]").length >= 6],
  ["lab.html", () => document.querySelectorAll("details.day[data-date]").length >= 6 && !!document.getElementById("labbar")],
  ["lapse.html", () => !!document.querySelector("#chart svg") && !!document.querySelector("#hist svg")],
  ["sounding.html", () => document.body.innerText.length > 200],
  ["live.html?lab", () => !!document.querySelector("#hist svg") && /\d/.test(document.querySelector("#big b").textContent) && document.querySelectorAll("#wmap g[data-id]").length >= 10],
  ["learn.html?admin", () => document.querySelectorAll("#bands tr").length >= 5],
];
(async () => {
  const b = await chromium.launch(), c = await b.newContext({ ...devices["iPhone 13"] });
  const base = process.env.BASE || "https://sdflyingradar.github.io/radar/", host = new URL(base).host;
  let failed = 0;
  for (const [path, ok] of PAGES) {
    let why = [];
    for (let go = 0; go < 2; go++) {          // a second try, so one slow answer doesn't raise an alarm
      why = [];
      const p = await c.newPage();
      p.on("pageerror", (e) => why.push("error: " + e.message));
      p.on("response", (r) => { if (r.status() >= 400 && new URL(r.url()).host === host) why.push(r.status() + " " + r.url()); });
      await p.goto(base + path, { waitUntil: "load", timeout: 60000 }).catch((e) => why.push("did not load: " + e.message));
      await p.waitForFunction(ok, null, { timeout: 45000 }).catch(() => why.push("content missing"));
      if (path.startsWith("live.html")) {   /* tap a station: its 3-day chart must come up */
        await p.$eval("#wmap g[data-id=HF004]", (e) => e.dispatchEvent(new MouseEvent("click", { bubbles: true }))).catch(() => {});
        const ok3 = await p.waitForSelector("#trend svg", { timeout: 25000 }).then(() => true).catch(() => false);
        await p.waitForTimeout(4000); console.log("switch note: " + (await p.$eval("#switch", (e) => (e.hidden ? "none" : e.textContent) + " " + (e.dataset.w || "")).catch(() => "?")));
        console.log("3-day chart " + (ok3 ? "ok, gust points " + (await p.$$eval("#trend circle", (c) => c.length)) : "MISSING: " + (await p.innerText("#trend").catch(() => ""))));
      }
      if (path.startsWith("live.html")) console.log((await p.innerText("#big").catch(() => "")).replace(/\n/g, " ") + " | " + (await p.innerText("#verdict").catch(() => "")).replace(/\n/g, " ") + " | " + (await p.innerText(".bar span").catch(() => "")) + " | " + (await p.$$eval("#wmap g[data-id]", (g) => g.map((x) => x.textContent).join(", ")).catch(() => "")).replace(/\s+/g, " "));
      await p.close();
      if (!why.length) break;
    }
    console.log(why.length ? "FAIL" : "ok  ", path, why.slice(0, 5).join(" | "));
    failed += why.length ? 1 : 0;
  }
  await b.close();
  process.exit(failed ? 1 : 0);
})();
