/* The balloon picker on the sounding page: one little scene per launch site, with the time of its last flight.
   The scenes keep their subject between x 30 and 130, because a phone shows only the middle of each. */
(() => {
  const sky = (id, a, b) => `<defs><linearGradient id="${id}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient></defs><rect width="160" height="90" fill="url(#${id})"/>`;
  const cloud = (x, y, k = 1) => `<g fill="#fff" opacity=".9" transform="translate(${x} ${y}) scale(${k})"><ellipse rx="9" ry="3.4"/><ellipse cx="4" cy="-2.4" rx="5" ry="3.4"/><ellipse cx="-4" cy="-1.5" rx="4" ry="2.8"/></g>`;
  const balloon = (x, y) => `<g transform="translate(${x} ${y})"><g class="bln"><path d="M0 10 q-2.5 6 0 12 q2 5 -.5 8" fill="none" stroke="#64748b" stroke-width=".8"/><rect x="-2.6" y="30" width="4.6" height="3.8" rx=".6" fill="#e8590c"/><path d="M-2 9.3 L0 11.4 L2 9.3 Z" fill="#fff" stroke="#9fb1c4" stroke-width=".6"/><ellipse rx="8.4" ry="10" fill="#fff" stroke="#9fb1c4" stroke-width=".8"/><ellipse cx="-3" cy="-3.5" rx="2.2" ry="3.4" fill="#eef3f8"/></g></g>`;
  const sun = (x, y, r = 7) => `<circle cx="${x}" cy="${y}" r="${r * 1.45}" fill="#ffd45c" opacity=".28"/><circle cx="${x}" cy="${y}" r="${r}" fill="#ffd45c"/>`;
  const ART = {
    // Miramar: airfield, control tower, a jet overhead, the ocean behind
    nkx: sky("pkA", "#a9d8f2", "#f1f9fd") + cloud(30, 14) + cloud(136, 30, .8)
      + `<path d="M0 55 H160 V66 H0 Z" fill="#4d9bcb"/><path d="M10 60 q4 -2 8 0 M50 61 q4 -2 8 0 M132 60 q4 -2 8 0" stroke="#d7eef9" fill="none" stroke-linecap="round"/>
         <path d="M0 63 Q40 58 84 62 T160 61 V90 H0 Z" fill="#cdbf86"/><path d="M0 69 Q50 64 100 67 T160 67 V90 H0 Z" fill="#a9b877"/>
         <path d="M30 90 L68 70 H92 L130 90 Z" fill="#6b7480"/><path d="M80 72 V75 M80 78 V82 M80 85 V90" stroke="#fff" stroke-width="1.6"/>
         <path d="M106 68 L107.5 44 H114.5 L116 68 Z" fill="#eef1f4" stroke="#93a0ad" stroke-width=".7"/><path d="M103 44 L101.5 35 H120.5 L119 44 Z" fill="#4c7ea3" stroke="#33566f" stroke-width=".7"/><path d="M108 35 V44 M114 35 V44" stroke="#dcebf5" stroke-width=".7"/><rect x="101" y="32" width="20" height="3" rx="1" fill="#e4e8ec" stroke="#93a0ad" stroke-width=".6"/><path d="M111 32 V25" stroke="#93a0ad"/><circle cx="111" cy="24.6" r="1.3" fill="#d9372c"/>
         <g transform="translate(76 38) rotate(-14)"><path d="M-30 1.5 H-17" stroke="#fff" stroke-width="2.6" stroke-linecap="round" opacity=".85"/><path d="M-15 -1 L-19 -10 H-14.5 L-7 -2 Z" fill="#6f7f90"/><path d="M-16 -2 Q4 -5 17 .5 Q6 4 -16 3.4 Z" fill="#8b9aab" stroke="#5b6a7a" stroke-width=".6"/><path d="M-3 1 L-13 10 H-7.5 L6 1.4 Z" fill="#6f7f90" stroke="#5b6a7a" stroke-width=".5"/><path d="M4 -2.9 Q9 -5 12 -.8 Z" fill="#2f4a61"/></g>`
      + balloon(46, 17),
    // Edwards: dry lakebed, a Joshua tree, a white delta-wing test plane
    edw: sky("pkB", "#a7d3ee", "#fdf3df") + sun(114, 16, 6)
      + `<path d="M0 56 L22 46 L40 52 L66 42 L92 53 L118 45 L160 55 V66 H0 Z" fill="#b99a86"/><path d="M0 60 H160 V90 H0 Z" fill="#ecd9b2"/><path d="M0 60 H160 V65 H0 Z" fill="#dcc497"/>
         <path d="M8 74 L30 71 L44 77 L70 73 L92 79 L118 74 L152 78 M30 71 L26 64 M44 77 L38 88 M92 79 L98 89 M118 74 L124 66 M70 73 L72 66" fill="none" stroke="#cdb383" stroke-width=".8"/>
         <g stroke="#7a5a3a" fill="none" stroke-linecap="round"><path d="M44 78 V56" stroke-width="4"/><path d="M44 65 Q35 63 35 53 M44 61 Q53 59 53 48 M44 57 Q43 50 45 43" stroke-width="3"/></g>
         <g stroke="#4f7a45" stroke-width="1.5" stroke-linecap="round">${[[35, 51], [53, 46], [45, 41]].map(([x, y]) => [0, 40, 80, 120, 160, 200, 240, 280, 320].map((a) => `<path d="M${x} ${y} L${(x + 7 * Math.cos(a * Math.PI / 180)).toFixed(1)} ${(y - 7 * Math.sin(a * Math.PI / 180)).toFixed(1)}"/>`).join("")).join("")}</g>
         <g transform="translate(98 70)"><ellipse cx="0" cy="9.4" rx="27" ry="2.4" fill="#c9ad7c"/><path d="M-20 -1 L-25 -15 H-19 L-8 -3 Z" fill="#e4e9ee" stroke="#7d8b99" stroke-width=".7"/><path d="M-24 4 V-1 Q0 -9 19 -4 Q29 -1 32 3 Q20 6 -24 4 Z" fill="#fff" stroke="#7d8b99" stroke-width=".8"/><path d="M-22 4.4 L-18 1 H2 L16 4.4 Z" fill="#33414f"/><path d="M14 -5 Q21 -5 23 -1.6 L14 -2 Z" fill="#2f4a61"/><path d="M-14 4.6 V8 M17 4.6 V8" stroke="#55626f" stroke-width="1.2"/><circle cx="-14" cy="8.4" r="1.8" fill="#2b333c"/><circle cx="17" cy="8.4" r="1.8" fill="#2b333c"/></g>`
      + balloon(82, 15),
    // Vandenberg: a rocket leaving the coastal bluff
    vbg: sky("pkC", "#9fcbe8", "#f4f8fb") + cloud(130, 20, .9)
      + `<path d="M0 56 H160 V90 H0 Z" fill="#3f8fc0"/><path d="M6 64 q5 -2 10 0 M20 74 q5 -2 10 0 M4 83 q5 -2 10 0 M44 66 q4 -2 8 0" stroke="#d5ecf8" fill="none" stroke-linecap="round"/>
         <path d="M160 52 H92 Q70 54 62 62 L56 74 Q50 82 44 90 H160 Z" fill="#c9ab7a"/><path d="M160 50 H94 Q72 52 62 61 Q92 58 160 60 Z" fill="#8fae6b"/><path d="M60 68 L52 82 M72 62 L62 86 M90 62 L84 88" stroke="#ab8d5d" stroke-width="1" fill="none"/><path d="M40 90 Q46 80 54 76" stroke="#fff" stroke-width="2" fill="none" opacity=".8"/>
         <g stroke="#7e8a96" fill="none"><path d="M106 58 V27 M112 58 V27" stroke-width="1.3"/><path d="M106 32 L112 38 L106 44 L112 50 L106 56 M106 27 H112" stroke-width=".8"/></g>
         <g fill="#fff"><circle cx="78" cy="56" r="8"/><circle cx="90" cy="58" r="8.5"/><circle cx="101" cy="57" r="6.5"/><circle cx="67" cy="59" r="5.5"/><circle cx="89" cy="50" r="6"/></g><g fill="#e3e8ed"><circle cx="82" cy="61" r="4.6"/><circle cx="96" cy="61.5" r="4.4"/></g>
         <g transform="translate(88 22)"><path d="M-3.6 13 Q0 34 3.6 13 Z" fill="#ff9d2e"/><path d="M-1.9 13 Q0 24 1.9 13 Z" fill="#ffe58a"/><path d="M-4 5 L-9 14 L-4 12 Z M4 5 L9 14 L4 12 Z" fill="#d9372c"/><path d="M-4.4 13 V-7 Q-4 -14 0 -18 Q4 -14 4.4 -7 V13 Z" fill="#fff" stroke="#8a97a5" stroke-width=".8"/><path d="M-3.9 -9 Q-3 -14.6 0 -18 Q3 -14.6 3.9 -9 Z" fill="#d9372c"/><circle cy="-3" r="2" fill="#4c7ea3" stroke="#33566f" stroke-width=".6"/><path d="M-4.4 7 H4.4" stroke="#33414f" stroke-width="1.6"/></g>`
      + balloon(48, 20),
    // Yuma: saguaros, mesas and a lizard in the sun
    yum: sky("pkD", "#ffd9a0", "#fff4e0") + sun(112, 22, 10)
      + `<path d="M0 58 L10 44 H34 L42 58 Z M58 58 L68 40 H92 L100 52 L122 58 Z M126 58 L134 47 H160 V58 Z" fill="#c9775a"/><path d="M10 44 H34 L36 48 H7 Z M68 40 H92 L95 45 H65 Z M134 47 H160 V51 H131 Z" fill="#dd9474"/>
         <path d="M0 57 Q50 52 100 57 T160 56 V90 H0 Z" fill="#edbd7d"/><path d="M0 72 Q40 66 90 71 T160 70 V90 H0 Z" fill="#e2a962"/>
         <g fill="none" stroke="#3d7d4c" stroke-linecap="round" stroke-linejoin="round"><path d="M80 78 V34" stroke-width="9"/><path d="M80 62 H66 V47" stroke-width="6.5"/><path d="M80 55 H94 V42" stroke-width="6.5"/></g><g fill="none" stroke="#6bab72" stroke-width="1" stroke-linecap="round"><path d="M78 76 V35 M82 76 V35 M66 58 V47 M94 51 V42"/></g><circle cx="80" cy="29.6" r="2" fill="#ffe3ef"/><circle cx="76.6" cy="30.6" r="1.6" fill="#ff9cc0"/><circle cx="83.4" cy="30.6" r="1.6" fill="#ff9cc0"/>
         <path d="M28 76 V60" stroke="#4a8a57" stroke-width="5" stroke-linecap="round"/>
         <ellipse cx="112" cy="81" rx="16" ry="4.5" fill="#b9825a"/><g fill="none" stroke="#5d7f3a" stroke-linecap="round"><path d="M100 76 Q92 78 93 72" stroke-width="2"/><path d="M100 75.6 Q108 71 117 74" stroke-width="5"/><path d="M103 77 L101 80 M113 76.5 L115 80" stroke-width="1.6"/></g><ellipse cx="121" cy="72.4" rx="4.6" ry="3" fill="#5d7f3a"/><circle cx="122.6" cy="71.4" r=".9" fill="#14210c"/>`
      + balloon(48, 18),
    // Las Vegas: a lit-up desert strip at dusk
    vef: sky("pkE", "#3b2f6b", "#f3a27a")
      + `<g fill="#fff"><circle cx="34" cy="10" r=".8"/><circle cx="70" cy="7" r=".7"/><circle cx="96" cy="16" r=".9"/><circle cx="146" cy="8" r=".8"/><circle cx="16" cy="22" r=".7"/></g>
         <path d="M0 62 L20 48 L38 56 L60 45 L84 57 L112 46 L136 56 L160 47 V74 H0 Z" fill="#7a4668"/>
         <rect x="30" y="42" width="12" height="32" fill="#4a3f78"/><rect x="132" y="40" width="13" height="34" fill="#4a3f78"/><rect x="88" y="34" width="13" height="40" rx="1" fill="#57488c"/><path d="M88 34 Q94.5 27 101 34 Z" fill="#ffcf5c"/>
         <g fill="#ffe08a">${[[32.5, 46], [37, 46], [32.5, 53], [37, 60], [32.5, 60], [135, 45], [140, 45], [135, 52], [140, 59], [90.5, 39], [96, 39], [90.5, 46], [96, 46], [90.5, 53], [96, 60], [90.5, 60]].map(([x, y]) => `<rect x="${x}" y="${y}" width="2.6" height="3.4"/>`).join("")}</g>
         <path d="M46 74 L66 46 L86 74 Z" fill="#2f2a55" stroke="#c9b8ff" stroke-width=".8"/><path d="M66 46 L73 74 H86 Z" fill="#453d78"/><circle cx="66" cy="45" r="2" fill="#fff3b8"/>
         <g transform="translate(117 54)" fill="none"><path d="M0 0 L-8 21 M0 0 L8 21" stroke="#e9e3ff" stroke-width="1.6"/><circle r="15" stroke="#ff7ab8" stroke-width="2.2"/><path d="M-15 0 H15 M0 -15 V15 M-10.6 -10.6 L10.6 10.6 M-10.6 10.6 L10.6 -10.6" stroke="#ffd3e8" stroke-width=".7"/><g fill="#7fe3ff">${[0, 45, 90, 135, 180, 225, 270, 315].map((a) => `<circle cx="${(15 * Math.cos(a * Math.PI / 180)).toFixed(1)}" cy="${(15 * Math.sin(a * Math.PI / 180)).toFixed(1)}" r="2.2"/>`).join("")}</g></g>
         <path d="M0 73 H160 V90 H0 Z" fill="#3a3050"/><path d="M50 90 L74 73 H88 L112 90 Z" fill="#241d38"/><path d="M81 75 V78 M81 81 V85" stroke="#ffd45c" stroke-width="1.4"/><g fill="#7a5a3a"><path d="M39 84 Q38 74 40 66 L42 66 Q41 75 42 84 Z"/></g><path d="M41 66 Q33 62 30 68 M41 66 Q49 62 52 68 M41 66 Q36 58 32 60 M41 66 Q46 58 50 60" fill="none" stroke="#4fa36a" stroke-width="2.2" stroke-linecap="round"/>`
      + balloon(58, 17),
  };
  const NAMES = [["nkx", "Miramar"], ["edw", "Edwards"], ["vbg", "Vandenberg"], ["yum", "Yuma"], ["vef", "Vegas"]];
  const cur = (location.search.match(/[?&]stn=(edw|vbg|yum|vef)\b/) || [])[1] || "nkx";
  const box = document.getElementById("stn");
  box.innerHTML = NAMES.map(([k, n]) => `<a href="sounding.html${k === "nkx" ? "" : "?stn=" + k}"${k === cur ? ' aria-current="page"' : ""}><svg viewBox="0 0 160 90" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${ART[k]}</svg><span><b>${n}</b><small id="fl-${k}">&nbsp;</small></span></a>`).join("");
  // each site's last flight: the hour when it flew today, else the date
  const MON = "JanFebMarAprMayJunJulAugSepOctNovDec", LA = { timeZone: "America/Los_Angeles" };
  NAMES.forEach(async ([k]) => {
    try {
      const j = await (await fetch(`data/sounding/${k}_latest.json?${Date.now()}`)).json();
      const m = /_(\d\d)00Z_(\d+)_(\w{3})_(\d{4})/.exec(j.title);
      const at = new Date(Date.UTC(+m[4], MON.indexOf(m[3]) / 3, +m[2], +m[1])), day = (d) => d.toLocaleDateString("en-US", LA);
      document.getElementById("fl-" + k).textContent = day(at) === day(new Date())
        ? "today " + at.toLocaleTimeString("en-US", { ...LA, hour: "numeric" }).toLowerCase().replace(/\s/, " ")
        : at.toLocaleDateString("en-US", { ...LA, month: "short", day: "numeric" });
    } catch (e) { /* no flight on file yet */ }
  });
})();
