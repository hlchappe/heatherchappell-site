"""FBI Vault Surprises: /fbi-vault-surprises/ (index) and /fbi-vault-surprises/<slug>/ (one page per brief).

Data: vault_briefs/_section.json (section copy + the order of subjects and briefs) and vault_briefs/<slug>.json.
To add a brief: drop its JSON in vault_briefs/, add its slug to a subject's "briefs" list in _section.json, run build.py.

load(site_dir)               -> section dict with "subjects": [{name, note, briefs: [brief, ...]}] and "all": [brief, ...]
frag_home(sec)               -> homepage cards (filled into #vaultcards)
render_index(sec)            -> inner HTML of #divepage for the index
render_brief(b, sec)         -> inner HTML of #divepage for one brief
ld_index(sec) / ld_brief(b)  -> JSON-LD <script> strings
"""
import datetime
import html as _html
import json
import pathlib
import re

BASE = "https://heatherchappell.com"
ROOT = "/fbi-vault-surprises/"
EXT = 'target="_blank" rel="noopener"'


def smart(s):
    """Straight quotes to curly ones, so every brief is set the same way."""
    s = str(s or "")
    s = re.sub(r"(?<![\w.,!?;:…’”'\")\]])\"(?=\S)", "“", s)
    s = s.replace('"', "”")
    s = re.sub(r"(?<![\w.,!?;:…”’)\]])'(?=\w)", "‘", s)
    return s.replace("'", "’")


def esc(s):
    return _html.escape(smart(s), quote=True)


def hl(s):
    """A headline: keeps words like "3-year-old" on one line."""
    return re.sub(r"\d+-year-old", lambda m: f'<span style="white-space:nowrap">{m.group(0)}</span>', esc(s))


def paras(p):
    return "".join(f"<p>{esc(x)}</p>" for x in ([p] if isinstance(p, str) else p or []))


def fmt(d):
    x = datetime.date.fromisoformat(d)
    return f"{x:%b} {x.day}, {x.year}"


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")


def path(b):
    return f"{ROOT}{b['slug']}/"


def load(site_dir):
    d = pathlib.Path(site_dir) / "vault_briefs"
    f = d / "_section.json"
    if not f.exists():
        return None
    sec = json.loads(f.read_text(encoding="utf-8"))
    every = []
    for s in sec["subjects"]:
        out = []
        for slug in s["briefs"]:
            b = json.loads((d / f"{slug}.json").read_text(encoding="utf-8"))
            b["_subject"] = s["name"]
            out.append(b)
        s["briefs"] = out
        every += out
    sec["all"] = every
    return sec


def card(b, tag="h3"):
    return (f'<article class="wkd-c vlt-c"><div class="m"><b>{esc(b["_subject"])}</b><span>{esc(b["doc_date"])}</span></div>'
            f'<{tag}><a href="{path(b)}">{hl(b["headline"])}</a></{tag}><p class="bl">{esc(b["meta_description"])}</p>'
            f'<a class="go" href="{path(b)}" aria-label="Read the brief: {esc(b["headline"])}">Read the brief →</a></article>')


def frag_home(sec):
    by = {b["slug"]: b for b in sec["all"]}
    return "".join(card(by[s]) for s in sec["featured"] if s in by)


def _lede(sec):
    a, b = sec["intro"].split("{Claude}", 1)
    return esc(a) + f'<a href="https://claude.ai/" {EXT} style="color:inherit">Claude</a>' + esc(b)


def render_index(sec):
    n = len(sec["all"])
    chips = "".join(f'<a href="{ROOT}#{slugify(s["name"])}">{esc(s["name"])} <small>{len(s["briefs"])}</small></a>' for s in sec["subjects"])
    body = ""
    for s in sec["subjects"]:
        i = slugify(s["name"])
        body += (f'<section class="wkd-wk" aria-labelledby="{i}"><h2 id="{i}">{esc(s["name"])}'
                 f'<small>{len(s["briefs"])} brief{"" if len(s["briefs"]) == 1 else "s"}</small></h2>'
                 + (f'<p class="vlt-note">{esc(s["note"])}</p>' if s.get("note") else "")
                 + f'<div class="wkd-g">{"".join(card(b) for b in s["briefs"])}</div></section>')
    return (f'<header class="dv-top"><div class="wrap"><a class="dv-back" href="/#vault">← Back to the site</a>'
            f'<div class="dv-meta"><b>AI briefs by Claude</b><span>{n} briefs</span><span>Updated {fmt(sec["updated"])}</span></div>'
            f'<h1>{esc(sec["title"])}</h1>'
            f'<p class="dv-from" style="text-transform:none;font:17px/1.55 var(--serif);color:#cfc6b8">{_lede(sec)}</p></div></header>'
            f'<div class="wrap wkd"><div class="dv-plain vlt-how"><strong>{esc(sec["how_title"])}</strong>{esc(sec["how"])} '
            f'<a href="#contact" data-topic="">{esc(sec["correct_cta"])}</a></div>'
            f'<nav class="ddf vlt-nav" aria-label="Briefs by subject">{chips}</nav>{body}</div>')


def _pages(labels):
    """["74 of 409", "24 of 40 (also 20 and 25)"] -> "Pages 20, 24, 25 and 74 of 409"."""
    total = next((m.group(1) for x in labels for m in [re.search(r"\bof (\d+)", x)] if m), "")
    nums = []
    for x in labels:
        nums += re.findall(r"\d+(?:[–-]\d+)?", re.sub(r"\bof \d+", "", x))
    nums = sorted(dict.fromkeys(nums), key=lambda n: int(re.match(r"\d+", n).group(0)))
    many = len(nums) > 1 or "–" in "".join(nums)
    txt = nums[0] if len(nums) == 1 else ", ".join(nums[:-1]) + " and " + nums[-1]
    return f'Page{"s" if many else ""} {txt}' + (f" of {total}" if total else "")


FILE_NOTES = {"100-HQ-442529": "“Communist Influence in Racial Matters”"}


def _sources(b):
    files, seen = [], {}
    for s in b["source"]:
        k = (s["file"], s.get("url") or "")
        if k not in seen:
            seen[k] = []
            files.append(k)
        if s["page"] not in seen[k]:
            seen[k].append(s["page"])
    out = ""
    for k in files:
        name = esc(k[0])
        link = f'<a href="{_html.escape(k[1], quote=True)}" {EXT}>{name}</a>' if k[1].startswith("https://vault.fbi.gov/") else name
        note = next((f"<i>{v}</i>" for f_, v in FILE_NOTES.items() if k[0].startswith(f_)), "")
        out += f'<li><b>{link}{note}</b><span>{_pages(seen[k])}</span></li>'
    if any(not k[1] for k in files):
        out += "<li><i>The file’s name and link are left out because its title names a private person.</i></li>"
    return f'<ul class="vlt-src">{out}</ul>'


def render_brief(b, sec):
    every = sec["all"]
    i = next(k for k, x in enumerate(every) if x["slug"] == b["slug"])
    prev, nxt = (every[i - 1] if i else None), (every[i + 1] if i < len(every) - 1 else None)
    toc = [("vb-fact", "The fact"), ("vb-why", "Why it’s surprising"), ("vb-story", "The story around it"),
           ("vb-big", "The big picture"), ("vb-src", "Where it comes from")]
    h = (f'<div class="dv-bl" id="vb-fact"><strong>The fact</strong>{paras(b["fact"])}</div>'
         f'<blockquote class="vlt-q"><p>“{esc(b["quote"]).strip("“”")}”</p><cite>{esc(b["quote_by"])}</cite></blockquote>'
         f'<h2 id="vb-why">Why it’s surprising</h2>{paras(b["surprising"])}'
         f'<h2 id="vb-story">The story around it</h2>{paras(b["context"])}'
         f'<h2 id="vb-big">The big picture</h2>{paras(b["big_picture"])}'
         f'<h2 id="vb-src">Where it comes from</h2><p>In the FBI Vault, the bureau’s public reading room:</p>{_sources(b)}'
         f'<div class="dv-ctx vlt-two"><div><b>How new is it?</b>{esc(b["newness"])}</div>'
         f'<div><b>What the page doesn’t show</b>{esc(b["limits"])}</div></div>')
    bg = [x for x in b.get("background") or [] if x.get("url", "").startswith("http")]
    if bg:
        h += ('<details class="dv-src vlt-bg"><summary>Background sources · show list</summary><ol>'
              + "".join(f'<li>{esc(x["claim"])} <a href="{_html.escape(x["url"], quote=True)}" {EXT}>{_html.escape(re.sub(r"^www[.]", "", x["url"].split("/")[2]))}</a></li>' for x in bg)
              + "</ol></details>")
    nav = ""
    if prev:
        nav += f'<a href="{path(prev)}"><span>← Previous</span><b>{hl(prev["headline"])}</b></a>'
    if nxt:
        nav += f'<a class="nx" href="{path(nxt)}"><span>Next →</span><b>{hl(nxt["headline"])}</b></a>'
    h += f'<nav class="dv-nav" aria-label="More briefs">{nav}</nav>'
    return (f'<header class="dv-top"><div class="wrap"><a class="dv-back" href="{ROOT}">← All FBI Vault Surprises</a>'
            f'<div class="dv-meta"><b>AI brief by Claude</b><a href="{ROOT}#{slugify(b["_subject"])}">{esc(b["_subject"])}</a>'
            f'<span>FBI page: {esc(b["doc_date"])}</span></div><h1 class="vlt-h">{hl(b["headline"])}</h1></div></header>'
            f'<div class="wrap dv-grid"><div class="dv-body">{h}</div><aside class="dv-toc"><b>In this brief</b>'
            + "".join(f'<a href="{path(b)}#{k}" data-jump="{k}">{l}</a>' for k, l in toc) + "</aside></div>")


def _ld(o):
    return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace("</", "<\\/") + "</script>"


PUB = {"@type": "Person", "@id": BASE + "/#person", "name": "Heather Chappell", "url": BASE + "/"}
AI = {"@type": "SoftwareApplication", "name": "Claude", "applicationCategory": "AI assistant", "url": "https://claude.ai/"}


def _crumbs(*items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": smart(n), "item": u} for i, (n, u) in enumerate(items, 1)]}


def ld_index(sec):
    return _ld({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": sec["title"], "url": BASE + ROOT, "description": smart(sec["meta_description"]),
         "dateModified": sec["updated"], "publisher": PUB,
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(sec["all"]), "itemListElement": [
             {"@type": "ListItem", "position": i, "name": smart(b["headline"]), "url": BASE + path(b)} for i, b in enumerate(sec["all"], 1)]}},
        _crumbs(("Home", BASE + "/"), (sec["title"], BASE + ROOT))]})


def ld_brief(b, sec):
    based = sorted({s["url"] for s in b["source"] if (s.get("url") or "").startswith("https://")})
    return _ld({"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": smart(b["headline"]), "description": smart(b["meta_description"]), "url": BASE + path(b),
         "datePublished": b["published"], "dateModified": b["published"], "articleSection": b["_subject"], "isBasedOn": based,
         "creditText": "Written by AI (Claude) for Heather Chappell", "author": AI, "publisher": PUB, "image": BASE + "/assets/share-card.jpg"},
        _crumbs(("Home", BASE + "/"), (sec["title"], BASE + ROOT), (b["headline"], BASE + path(b)))]})
