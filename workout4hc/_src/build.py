"""Builds the two website apps from the original Claude-hosted files, with the smallest possible edits.

    python3 workout4hc/_src/build.py

Reads  workout4hc/_src/heather-app.html, edwin-app.html, settings.js, sw.template.js
Writes workout4hc/_app.html, workout4eg/_app.html, each folder's sw.js and manifest.webmanifest.

Every edit is an exact text replacement that must match once, so a changed original fails loudly instead of
building something half-patched. The plan code itself is not touched apart from three hooks that read
Heather's Settings (holds per slot, moves off, swaps).
"""
from pathlib import Path
import hashlib
import json

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent.parent
SETTINGS = (SRC / "settings.js").read_text()
SW = (SRC / "sw.template.js").read_text()

APPS = {
    "hc": {"src": "heather-app.html", "person": "H", "prefix": "he_", "name": "Heather trains", "short": "Heather", "color": "#8A2F62", "av": "avH"},
    "eg": {"src": "edwin-app.html", "person": "E", "prefix": "ed_", "name": "Edwin trains", "short": "Edwin", "color": "#3C6534", "av": "avE"},
}

SETTINGS_CSS = (
    ".wkset section{margin:22px 0 30px}.wkset h2{font-size:19px;margin:0 0 4px}.wkset .sg{font-size:15px;margin:16px 0 6px;color:var(--mute)}"
    ".srow{display:flex;align-items:center;gap:10px;padding:6px 0;border-bottom:1px solid var(--line)}.srow span{flex:1;font-size:15px;line-height:1.25}"
    ".srow small{display:block;color:var(--mute);font-size:12px}.srow input{width:64px;font-size:17px;padding:8px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:inherit;text-align:center}"
    ".stot{margin:14px 0 6px;font-size:16px}.sparts{display:flex;flex-wrap:wrap;gap:6px}.spart{font-size:13px;font-weight:600;padding:3px 8px;border-radius:999px;background:var(--track)}"
    ".spart.low{background:#FDE2E2;color:#8A1C1C}.swarn{margin:10px 0;padding:10px 12px;border-radius:10px;background:#FFF4D6;color:#5C4400;font-size:15px}"
    ".sack{display:flex;gap:8px;align-items:flex-start;margin-top:8px;font-weight:600}.sack input{width:22px;height:22px;flex:none}"
    ".sbar{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.sbtn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:8px 14px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:inherit;font:600 15px system-ui,sans-serif;cursor:pointer}"
    ".sbtn.main{background:var(--ink);color:var(--bg,#fff);border-color:var(--ink)}.sbtn.ghost{background:none}"
    ".slab{display:block;font-weight:600;margin:12px 0 4px}.slab select,.slab input{display:block;width:100%;margin-top:4px;font-size:16px;padding:10px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:inherit;box-sizing:border-box}"
    ".smove{margin-top:10px;padding:12px;border-radius:12px;background:var(--card);border:1px solid var(--line)}.smove .sbtn{margin-top:8px}"
    "@media(max-width:460px){.tabs a{font-size:12.5px;letter-spacing:-.02em;padding-left:1px;padding-right:1px}}"
    ".schg{display:flex;align-items:center;gap:8px;justify-content:space-between;margin:6px 0;font-size:15px}.sok{padding:10px 12px;border-radius:10px;background:var(--track);font-weight:600}"
)


def rep(s, old, new, label):
    n = s.count(old)
    assert n == 1, f"{label}: expected 1 match, found {n}"
    return s.replace(old, new)


def build(app, c):
    s = (SRC / c["src"]).read_text()
    head = ('<head>\n<meta name="robots" content="noindex, nofollow">\n<link rel="manifest" href="manifest.webmanifest">\n'
            f'<meta name="theme-color" content="{c["color"]}">\n<link rel="icon" href="icon-192.png">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
            f'<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="{c["short"]}">')
    s = rep(s, "<head>", head, "head")
    s = rep(s, "grid-template-columns:repeat(6,minmax(0,1fr))", "grid-template-columns:repeat(7,minmax(0,1fr))", "tab grid")
    s = rep(s, "</style></head>", SETTINGS_CSS + "</style></head>", "settings css")
    s = rep(s, '<a href="#puzzle" data-t="puzzle">Puzzle</a></nav>',
            '<a href="#puzzle" data-t="puzzle">Puzzle</a><a href="#settings" data-t="settings" aria-label="Settings">Settings</a></nav>', "settings tab")
    conf = json.dumps({"app": app, "person": c["person"], "api": f"/workout4{app}/api/"})
    s = rep(s, "<script>\n{", '<script>window.WK_CONF=' + conf + ';</script>\n<script src="/workout4hc/store.js"></script>\n<script>\n{', "store.js")
    # localStorage: the equipment switches and At work follow the person across phones (prefs document)
    p = c["prefix"]
    s = rep(s, f"set(k,v){{try{{localStorage.setItem('{p}'+k,JSON.stringify(v))}}catch(e){{}}}}}};",
            f"set(k,v){{try{{localStorage.setItem('{p}'+k,JSON.stringify(v))}}catch(e){{}};if(typeof prefLS==='function')prefLS(k,v)}}}};", "ls hook")
    # Settings hooks into the plan (the plan itself is unchanged)
    fx = "fixOf(ws)" if app == "hc" else "FIX"  # Heather's app: her side raise from Dec 28 (fixOf); Edwin's keeps FIX
    s = rep(s, "if(add)t={..." + fx + "};", "if(add)t={..." + fx + ",...PF.fix};", "fix hook")
    s = rep(s, "rot((ws>=BAR0&&d.l3)||(add&&d.l2)||d.l,ws).split(':')]", "swp(rot((ws>=BAR0&&d.l3)||(add&&d.l2)||d.l,ws)).split(':')]", "swap hook std")
    s = rep(s, "const [ev,from]=e.split('>');const [ex,v]=ev.split(':');", "const [ev,from]=e.split('>');const [ex,v]=swp(ev).split(':');", "swap hook band")
    s = rep(s, "const TABS={upper:'upper',lower:'lower',core:'core',splits:'splits',puzzle:'puzzle'};",
            "const TABS={upper:'upper',lower:'lower',core:'core',splits:'splits',puzzle:'puzzle',settings:'settings'};", "tabs")
    s = rep(s, "if(t==='puzzle'){el.style",
            "if(t==='settings'){el.style.setProperty('--tc','var(--all)');el.innerHTML='<span aria-hidden=\"true\">⚙</span><small>Settings</small>';return}if(t==='puzzle'){el.style", "settings tab label")
    s = rep(s, "tab==='puzzle'?puzzleView():weekView()", "tab==='puzzle'?puzzleView():tab==='settings'?settingsView():weekView()", "settings view")
    s = rep(s, "a.closest('.panel')&&a.tagName==='INPUT'", "a.closest('.panel,.wkset')&&/^(INPUT|SELECT)$/.test(a.tagName)", "keep typing")
    s = rep(s, "a.tagName==='INPUT'&&a.closest('.panel')))render()", "/^(INPUT|SELECT)$/.test(a.tagName)&&a.closest('.panel,.wkset')))render()", "keep typing 2")
    s = rep(s, "/* ---------- boot ---------- */", SETTINGS.replace("parseHash()!=='settings'", "!/settings$/.test(location.hash)") + "\n/* ---------- boot ---------- */", "settings code")
    # data: the exercise list from the site, pictures through the signed-in picture endpoint
    s = rep(s, "fetch('data/ex.json').then(r=>r.json());for(const e of ex)EXM[e.id]=e}",
            "fetch('/workout4hc/data/ex.json',{cache:'no-cache'}).then(r=>r.json());for(const e of ex){if(e.thumb)e.thumb='api/thumb.php?f='+encodeURIComponent(e.thumb.split('/').pop());EXM[e.id]=e}}", "ex.json")
    s = rep(s, "  flush();\n})();", "  db.doc('prefs/main').onSnapshot(d=>{pfApply(d.exists?d.data():{});render()},()=>{});\n  flush();\n})();", "prefs listen")
    out = ROOT / f"workout4{app}"
    (out / "_app.html").write_text(s)
    ver = hashlib.sha256((s + SW + (ROOT / "workout4hc/store.js").read_text() + (ROOT / "workout4hc/data/ex.json").read_text()).encode()).hexdigest()[:10]
    (out / "sw.js").write_text(SW.replace("__CACHE__", f"wk{app}-{ver}").replace("__APP__", f"wk{app}"))
    (out / "manifest.webmanifest").write_text(json.dumps({
        "name": c["name"], "short_name": c["short"], "start_url": f"/workout4{app}/", "scope": f"/workout4{app}/",
        "display": "standalone", "background_color": "#f6f4ef", "theme_color": c["color"],
        "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, indent=1) + "\n")
    print(f"built workout4{app}/_app.html ({len(s):,} bytes), sw cache wk{app}-{ver}")


if __name__ == "__main__":
    for app, c in APPS.items():
        build(app, c)
