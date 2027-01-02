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
# lab only: the "Days like this" button at the end of every opened site-day
sub("    ${agreeF ? `<div class=\"dsec lg-agree\">", "    ${window.daysLikeButton ? window.daysLikeButton(d, s, { name: esc(siteName(s)), launch: c.launch_ft || 0, hours: (((REGIONS_D && REGIONS_D.regions || []).find((x) => x.id === SITE_REGION[s.id]) || {}).days || []).filter((x) => x.date === d.date).map((x) => x.hours)[0] }) : \"\"}\n    ${agreeF ? `<div class=\"dsec lg-agree\">")
sub('<script src="scripts/ui/sched.js', '<script src="scripts/ui/dayslike.js?v=202701020000"></script>\n<script src="scripts/ui/sched.js')
sub("</body>", "<script>\n" + lab_js + "\n</script>\n</body>")
(root / "lab.html").write_text(s)
print("lab.html written")
