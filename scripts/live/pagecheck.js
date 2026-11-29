// One-off check of the live lab pages in a real browser: console errors, failed requests, what the pages say.
const { chromium, devices } = require("playwright");
(async () => {
  const b = await chromium.launch();
  const c = await b.newContext({ ...devices["iPhone 13"] });
  const base = "https://sdflyingradar.github.io/radar/";
  for (const path of ["lab.html", "lapse.html"]) {
    const p = await c.newPage(); const errs = [], bad = [];
    p.on("pageerror", (e) => errs.push("pageerror " + e.message));
    p.on("console", (m) => { if (m.type() === "error" || m.type() === "warning") errs.push(m.type() + " " + m.text().slice(0, 200)); });
    p.on("requestfailed", (r) => bad.push("FAILED " + r.url().slice(0, 120) + " " + (r.failure() || {}).errorText));
    p.on("response", (r) => { if (r.status() >= 400) bad.push(r.status() + " " + r.url().slice(0, 120)); });
    await p.goto(base + path + "?t=" + Date.now(), { waitUntil: "networkidle", timeout: 90000 }).catch((e) => errs.push("goto " + e.message));
    await p.waitForTimeout(8000);
    console.log("=== " + path);
    if (path === "lapse.html") {
      for (const k of ["inland", "lb", "blossom", "coast", "otay"]) {
        await p.click(`button[data-k=${k}]`).catch(() => {}); await p.waitForTimeout(6000);
        const t = await p.evaluate(() => ({ v: document.getElementById("verdict").innerText, asof: document.getElementById("asof").innerText,
          chart: !!document.querySelector("#chart svg"), err: (document.querySelector("#chart .err") || {}).innerText || "",
          bands: [...document.querySelectorAll("#bands tr")].slice(1).map((r) => r.innerText.replace(/\s+/g, " ")).join(" | ") }));
        console.log(k, JSON.stringify(t));
      }
    } else {
      const t = await p.evaluate(() => ({ lapse: !!document.querySelector('a.asset[href="lapse.html"]'), bar: (document.querySelector("#labbar, .labbar") || {}).innerText || "", title: document.title }));
      console.log(JSON.stringify(t));
    }
    console.log("errors:", JSON.stringify(errs.slice(0, 20)));
    console.log("bad requests:", JSON.stringify(bad.slice(0, 30)));
    await p.close();
  }
  await b.close();
})();
