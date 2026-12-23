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
LIVE_ICON = ('<svg viewBox="0 0 28 28" aria-hidden="true"><circle cx="14" cy="14" r="13.5" fill="#e8f1f8"/>'
             '<path d="M7 22 L9.2 16.5" stroke="#d8402f" stroke-width="2.4" stroke-linecap="round"/><path d="M9.2 16.5 L10 11.5" stroke="#e6cb2e" stroke-width="2.4" stroke-linecap="round"/><path d="M10 11.5 L13.5 6" stroke="#2f7fcf" stroke-width="2.4" stroke-linecap="round"/>'
             '<path d="M0 6.5 L5 -5.5 L0 -2.6 L-5 -5.5 Z" transform="translate(18.6 16.4) rotate(-105)" fill="#2f9e58" stroke="#fff" stroke-width="1"/></svg>')
# the live page (lapse and wind), between Sounding and LAX-DAG
sub('''</small></span></a>`
      + `<a class="asset" href="lax-dag.html"''',
    '''</small></span></a>`
      + `<a class="asset" href="live.html" title="Live lapse rate and wind from stations (lab)">''' + LIVE_ICON + '''<span><b>Live</b><small>lapse, wind</small></span></a>`
      + `<a class="asset" href="lax-dag.html"''')
sub("</body>", "<script>\n" + lab_js + "\n</script>\n</body>")
(root / "lab.html").write_text(s)
print("lab.html written")
