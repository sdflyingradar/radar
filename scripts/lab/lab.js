/* LAB bar: which scores the lab shows (lab rules from the 'lab' branch, or live), and what the lab changes */
(function () {
  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const bar = document.createElement("div");
  bar.id = "labbar";
  /* what the lab tries besides scoring rules (keep this list current) */
  const TRYING = ["Days like this"];
  bar.innerHTML = `<b>LAB</b><span>scores = live</span><i class="lt">+ ${TRYING.map(esc).join(", ")}</i><a href="live.html">Live ›</a>`;
  document.body.appendChild(bar);
  const get = (u) => fetch(`${u}?t=${Date.now()}`, { cache: "no-store" }).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  const live = /[?&]live/.test(location.search);
  get("data/lab/state.json").then((st) => Promise.all([st && st.lab ? get("data/lab/forecast.json") : null, get("data/forecast.json")])).then(([L, F]) => {
    if (!L) return;
    const sp = bar.querySelector("span");
    const t = (L.lab && L.lab.rescored) ? new Date(L.lab.rescored).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" }) : "";
    /* every site/day where the lab score moves by a quarter point or more */
    const ch = [];
    (L.days || []).forEach((d) => {
      const f = (F && F.days || []).find((x) => x.date === d.date);
      if (!f) return;
      Object.entries(d.sites || {}).forEach(([k, c]) => {
        const o = f.sites && f.sites[k];
        if (c && o && c.rating != null && o.rating != null && Math.abs(c.rating - o.rating) >= 0.25) ch.push([d.date, k, o.rating, c.rating]);
      });
    });
    sp.textContent = live ? "showing live" : `lab rules · ${ch.length} change${ch.length === 1 ? "" : "s"}`;
    const sw = document.createElement("a");
    sw.href = live ? "lab.html" : "lab.html?live"; sw.textContent = live ? "lab ›" : "live ›";
    const cb = document.createElement("button"); cb.textContent = "what changed"; cb.type = "button";
    bar.append(cb, sw);
    cb.onclick = () => {
      let dl = document.getElementById("labDlg");
      if (!dl) { dl = document.createElement("dialog"); dl.id = "labDlg"; document.body.appendChild(dl); dl.addEventListener("click", (e) => { if (e.target === dl) dl.close(); }); }
      const wd = (s) => new Date(s + "T12:00").toLocaleDateString([], { weekday: "short", month: "short", day: "numeric" });
      const f1 = (v) => (Math.round(v * 10) / 10).toFixed(1);
      dl.innerHTML = `<div class="lbw"><h3>Lab vs live</h3><p>${esc((L.lab && L.lab.note) || "lab rules")}${t ? ` · scored ${esc(t)}` : ""}</p>
        ${ch.length ? `<table>${ch.map(([d, k, o, n]) => `<tr><td>${esc(wd(d))}</td><td>${esc(k)}</td><td>${f1(o)} → <b>${f1(n)}</b></td><td class="${n > o ? "up" : "dn"}">${n > o ? "+" : "−"}${f1(Math.abs(n - o))}</td></tr>`).join("")}</table>` : "<p>No score moves by a quarter point or more.</p>"}
        <button type="button" class="lbx">Close</button></div>`;
      dl.querySelector(".lbx").onclick = () => dl.close();
      dl.showModal();
    };
  });
})();

/* "Days like this" needs the launch position for its XContest link; sites without past days get no button */
(() => {
  const LL = { torrey: [32.89032, -117.25186], lb: [32.98796, -117.12232], blossom: [32.87661, -116.84838], elsinore: [33.62981, -117.37144], soboba: [33.8223, -116.9588],
    otay: [32.57401, -116.89399], whalesv: [32.6454, -116.8867], lagunahorse: [32.7747, -116.477], marshall: [34.20999, -117.30286] };
  const btn = window.daysLikeButton;
  window.daysLikeButton = (d, s, col) => (LL[s.id] ? btn(d, { ...s, lat: LL[s.id][0], lon: LL[s.id][1] }, col) : "");
})();
