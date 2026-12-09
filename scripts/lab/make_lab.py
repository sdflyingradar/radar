"""Build lab.html: a sandbox copy of index.html with the List / Grid switcher (and room for new experiments).
Run after changing index.html:  python3 scripts/lab/make_lab.py
The lab is not linked from anywhere and asks search engines not to index it."""
import pathlib
root = pathlib.Path(__file__).resolve().parents[2]
s = (root / "index.html").read_text()
lab_css = (root / "scripts/lab/lab.css").read_text()
lab_js = (root / "scripts/lab/lab.js").read_text()

def sub(a, b):
    global s
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)

sub("<title>SD Flying Radar</title>", '<title>SD Flying Radar · lab</title>\n<meta name="robots" content="noindex,nofollow">')
sub("</head>", "<style>\n" + lab_css + "\n</style>\n</head>")
# the lab's own scores (lab.yml writes data/lab/forecast.json when the 'lab' branch's rules differ); ?live shows live
sub("return fetch(`data/forecast.json?t=${Date.now()}`, { cache: \"no-store\" })",
    "return fetch(`data/lab/state.json?t=${Date.now()}`, { cache: \"no-store\" }).then((r) => (r.ok ? r.json() : {})).catch(() => ({})).then((st) => fetch(`data/${st.lab && !/[?&]live/.test(location.search) ? \"lab/\" : \"\"}forecast.json?t=${Date.now()}`, { cache: \"no-store\" }))")
# the live lapse-rate page (lapse.html), a third button next to Sounding and LAX-DAG
LAPSE_ICON = ('<svg viewBox="0 0 28 28" aria-hidden="true"><circle cx="14" cy="14" r="13.5" fill="#eef2f6"/>'
              '<path d="M9 22 L12 17" stroke="#d8402f" stroke-width="2.6" stroke-linecap="round"/>'
              '<path d="M12 17 L13.5 12" stroke="#e6cb2e" stroke-width="2.6" stroke-linecap="round"/>'
              '<path d="M13.5 12 L18.5 6" stroke="#2f7fcf" stroke-width="2.6" stroke-linecap="round"/>'
              '<g fill="#fff" stroke="#111827" stroke-width="1.2"><circle cx="9" cy="22" r="1.8"/><circle cx="12" cy="17" r="1.8"/>'
              '<circle cx="13.5" cy="12" r="1.8"/><circle cx="18.5" cy="6" r="1.8"/></g></svg>')
sub('''g != null ? `${g > 0 ? "+" : ""}${g.toFixed(1).replace("-", "−")} mb` : "gradient"}</small></span></a>`;''',
    '''g != null ? `${g > 0 ? "+" : ""}${g.toFixed(1).replace("-", "−")} mb` : "gradient"}</small></span></a>`
      + `<a class="asset" href="lapse.html" title="Live lapse rate from weather stations at different heights (lab)">''' + LAPSE_ICON + '''<span><b>Lapse</b><small>live</small></span></a>`;''')
# open site: every warning pill moves from the small card down to the big card (the good-news pills stay up top)
sub("""    ${(() => { const w = otherWarnings(c, s.id); return w ? `<div class="dsec"><span class="dh">Other warnings</span>""",
    """    ${(() => { const w = chipsOf(sitePills(c, true)).filter((x) => !x.classList.contains("ok") && !x.classList.contains("lnchip")).map((x) => x.outerHTML).join(""); return w ? `<div class="dsec"><span class="dh">Warnings</span>""")
sub("</body>", "<script>\n" + lab_js + "\n</script>\n</body>")
(root / "lab.html").write_text(s)
print("lab.html written")
