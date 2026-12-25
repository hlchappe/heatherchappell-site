"""The FBI Vault and Epstein Files: /fbi-vault-surprises/ (index: articles, Epstein episodes, then every brief) and /fbi-vault-surprises/<slug>/ (one page per brief).

Data: vault_briefs/_section.json (section copy + the order of subjects and briefs) and vault_briefs/<slug>.json.
To add a brief: drop its JSON in vault_briefs/, add its slug to a subject's "briefs" list in _section.json, run build.py.

Overview articles: vault_articles/<slug>.json, listed in _section.json "articles"; "[words](brief:<slug>)" in the text links a brief.
Epstein files: articles go in "epstein_articles" and their subjects carry "group": "epstein", so sources and labels say Justice Department, not FBI Vault.

load(site_dir)               -> section dict with "subjects": [{name, note, briefs: [brief, ...]}], "all": [brief, ...] and "arts": [article, ...]
frag_home(sec)               -> homepage article and Epstein cards (filled into #vaultcards)
render_index(sec)            -> inner HTML of #divepage for the index
render_brief(b, sec)         -> inner HTML of #divepage for one brief
render_article(a, sec)       -> inner HTML of #divepage for one overview article
ld_index(sec) / ld_brief(b) / ld_article(a) -> JSON-LD <script> strings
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
            b["_ep"] = s.get("group") == "epstein"
            out.append(b)
        s["briefs"] = out
        every += out
    sec["all"] = every
    ad = pathlib.Path(site_dir) / "vault_articles"
    sec["arts"] = [json.loads((ad / f"{s}.json").read_text(encoding="utf-8")) for s in (sec.get("articles") or []) + (sec.get("epstein_articles") or [])]
    by = {b["slug"]: b for b in every}
    for a in sec["arts"]:
        if a["slug"] in by:
            raise ValueError(f"vault article {a['slug']} has the same address as a brief")
        used = re.findall(r"\]\(brief:([a-z0-9-]+)\)", " ".join(p for s in a["sections"] for p in s["paras"]))
        a["_ep"] = a["slug"] in (sec.get("epstein_articles") or [])
        a["_briefs"] = [by[s] for s in dict.fromkeys(used)]  # KeyError here = a link to a brief that doesn't exist
    # Epstein group: every published SIDE EYE episode whose slug starts "epstein-" (config.json has the list, episodes/<slug>.json the page)
    eps = json.loads((pathlib.Path(site_dir) / "config.json").read_text(encoding="utf-8")).get("youtube", {}).get("episodes") or []
    live = {e.get("id") for e in eps}
    pages = [json.loads(f_.read_text(encoding="utf-8")) for f_ in sorted((pathlib.Path(site_dir) / "episodes").glob("epstein-*.json"))]
    sec["eps"] = sorted((e for e in pages if e.get("id") in live), key=lambda e: e.get("date") or "")
    return sec


def card(b, tag="h3"):
    return (f'<article class="wkd-c vlt-c"><div class="m"><b>{esc(b["_subject"])}</b><span>{esc(b["doc_date"])}</span></div>'
            f'<{tag}><a href="{path(b)}">{hl(b["headline"])}</a></{tag}><p class="bl">{esc(b["meta_description"])}</p>'
            f'<a class="go" href="{path(b)}" aria-label="Read the brief: {esc(b["headline"])}">Read the brief →</a></article>')


def art_card(a, tag="h3"):
    n = len(a["_briefs"])
    return (f'<article class="wkd-c vlt-c vlt-a"><div class="m"><b>{esc(a["subject"])}</b><span>{n} surprises linked</span></div>'
            f'<{tag}><a href="{path(a)}">{hl(a["title"])}</a></{tag}><p class="bl">{esc(a["dek"])}</p>'
            f'<a class="go" href="{path(a)}" aria-label="Read the article: {esc(a["title"])}">Read the article →</a></article>')


def ep_card(e, tag="h3"):
    u = f'/episodes/{e["slug"]}/'
    return (f'<article class="wkd-c vlt-c"><div class="m"><b>SIDE EYE {esc(e.get("ep") or "episode")}</b><span>{fmt(e["date"])}</span></div>'
            f'<{tag}><a href="{u}">{esc(e["title"])}</a></{tag}><p class="bl">{esc(e.get("summary"))}</p>'
            f'<a class="go" href="{u}" aria-label="Open the episode: {esc(e["title"])}">Open the episode →</a></article>')


def linked(p):
    """Article text: "[words](brief:slug)" becomes a link to that brief, "[words](https://...)" a link to that page."""
    t = re.sub(r"\[([^\]]+)\]\(brief:([a-z0-9-]+)\)", lambda m: f'<a href="{ROOT}{m.group(2)}/">{m.group(1)}</a>', esc(p))
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: f'<a href="{m.group(2)}" {EXT}>{m.group(1)}</a>', t)


def frag_home(sec):
    by = {a["slug"]: a for a in sec["arts"]}
    h = (f'<h3 class="vlt-gl">{esc(sec["articles_title"])}</h3><div class="wkd-g">'
         + "".join(art_card(by[s], "h4") for s in sec["featured_articles"] if s in by) + "</div>")
    ep_arts = [a for a in sec["arts"] if a["_ep"]]
    if ep_arts or sec["eps"]:
        h += (f'<h3 class="vlt-gl">{esc(sec["epstein_title"])}</h3><div class="wkd-g">{"".join(art_card(a, "h4") for a in ep_arts[:3])}'
              f'{"".join(ep_card(e, "h4") for e in sec["eps"][-3:])}</div>')
    return h


def _lede(sec):
    a, b = sec["intro"].split("{Claude}", 1)
    return esc(a) + f'<a href="https://claude.ai/" {EXT} style="color:inherit">Claude</a>' + esc(b)


def render_index(sec):
    n = len(sec["all"])
    arts = f'<span>{len(sec["arts"])} articles</span>' if sec["arts"] else ""
    chips = "".join(f'<a href="{ROOT}#{slugify(s["name"])}">{esc(s["name"])} <small>{len(s["briefs"])}</small></a>' for s in sec["subjects"])
    body = ""
    top = ""
    fbi, ep_arts = [a for a in sec["arts"] if not a["_ep"]], [a for a in sec["arts"] if a["_ep"]]
    if fbi:
        i = slugify(sec["articles_title"])
        k = len(fbi)
        top = f'<a href="{ROOT}#{i}">{esc(sec["articles_title"])} <small>{k}</small></a>'
        body = (f'<section class="wkd-wk" aria-labelledby="{i}"><h2 id="{i}">{esc(sec["articles_title"])}<small>{k} article{"" if k == 1 else "s"}</small></h2>'
                f'<p class="vlt-note">{esc(sec["articles_note"])}</p><div class="wkd-g">{"".join(art_card(a) for a in fbi)}</div></section>')
    if ep_arts or sec["eps"]:
        i = slugify(sec["epstein_title"])
        k, j = len(sec["eps"]), len(ep_arts)
        cnt = " · ".join(([f'{j} article{"" if j == 1 else "s"}'] if j else []) + ([f'{k} episode{"" if k == 1 else "s"}'] if k else []))
        top += f'<a href="{ROOT}#{i}">{esc(sec["epstein_title"])} <small>{j + k}</small></a>'
        body += (f'<section class="wkd-wk" aria-labelledby="{i}"><h2 id="{i}">{esc(sec["epstein_title"])}<small>{cnt}</small></h2>'
                 f'<p class="vlt-note">{esc(sec["epstein_note"])}</p><div class="wkd-g">{"".join(art_card(a) for a in ep_arts)}{"".join(ep_card(e) for e in sec["eps"])}</div></section>')
    i = slugify(sec["briefs_title"])
    top += f'<a href="{ROOT}#{i}">{esc(sec["briefs_title"])} <small>{n}</small></a>'
    body += (f'<section class="wkd-wk vlt-all" aria-labelledby="{i}"><h2 id="{i}">{esc(sec["briefs_title"])}<small>{n} briefs</small></h2>'
             f'<p class="vlt-note">{esc(sec["briefs_note"])}</p><nav class="ddf vlt-nav" aria-label="Surprises by subject">{chips}</nav></section>')
    for s in sec["subjects"]:
        i = slugify(s["name"])
        body += (f'<section class="wkd-wk" aria-labelledby="{i}"><h2 id="{i}">{esc(s["name"])}'
                 f'<small>{len(s["briefs"])} brief{"" if len(s["briefs"]) == 1 else "s"}</small></h2>'
                 + (f'<p class="vlt-note">{esc(s["note"])}</p>' if s.get("note") else "")
                 + f'<div class="wkd-g">{"".join(card(b) for b in s["briefs"])}</div></section>')
    return (f'<header class="dv-top"><div class="wrap"><a class="dv-back" href="/#vault">← Back to the site</a>'
            f'<div class="dv-meta"><b>AI articles by Claude</b>{arts}<span>{n} surprises</span><span>Updated {fmt(sec["updated"])}</span></div>'
            f'<h1>{esc(sec["title"])}</h1>'
            f'<p class="dv-from" style="text-transform:none;font:17px/1.55 var(--serif);color:#cfc6b8">{_lede(sec)}</p></div></header>'
            f'<div class="wrap wkd"><div class="dv-plain vlt-how"><strong>{esc(sec["how_title"])}</strong>{esc(sec["how"])} '
            f'<a href="#contact" data-topic="">{esc(sec["correct_cta"])}</a></div>'
            f'<nav class="ddf vlt-nav" aria-label="On this page">{top}</nav>{body}</div>')


def _pages(labels):
    """["74 of 409", "24 of 40 (also 20 and 25)"] -> "Pages 20, 24, 25 and 74 of 409". Stamped page labels are kept word for word."""
    if any("stamped" in x for x in labels):
        labels = sorted(labels, key=lambda x: int(re.search(r"\d+", x).group(0)))
        return "<br>".join(f'Page{"s" if re.search(r" (and|to) |, ", re.sub(r"[(][^)]*[)]", "", x) + " ") else ""} {esc(x)}' for x in labels)
    labels = [re.sub(r"(\d+) to (\d+)", r"\1–\2", x) for x in labels]
    total = next((m.group(1) for x in labels for m in [re.search(r"\bof (\d+)", x)] if m), "")
    nums = []
    for x in labels:
        nums += re.findall(r"\d+(?:[–-]\d+)?", re.sub(r"\bof \d+", "", x))
    nums = sorted(dict.fromkeys(nums), key=lambda n: int(re.match(r"\d+", n).group(0)))
    many = len(nums) > 1 or "–" in "".join(nums)
    txt = nums[0] if len(nums) == 1 else ", ".join(nums[:-1]) + " and " + nums[-1]
    return f'Page{"s" if many else ""} {txt}' + (f" of {total}" if total else "")


# The third is the House Oversight Committee's public release folder of Epstein estate records
SOURCE_SITES = ("https://vault.fbi.gov/", "https://www.justice.gov/epstein/", "https://www.dropbox.com/scl/fo/9bq6uj0pnycpa4gxqiuzs/")

FILE_NOTES = {"100-HQ-442529": "“Communist Influence in Racial Matters”",
              "FBI Vault file on a 1970s Chicago case": "The file is titled with one man’s name. Being named in a file is no sign of guilt."}


def _sources(b):
    files, seen, why = [], {}, {}
    for s in b["source"]:
        why[s["file"]] = s.get("note")  # a source we name but don't link says why here
        k = (s["file"], s.get("url") or "")
        if k not in seen:
            seen[k] = []
            files.append(k)
        if s["page"] not in seen[k]:
            seen[k].append(s["page"])
    out = ""
    for k in files:
        name = esc(k[0])
        link = f'<a href="{_html.escape(k[1], quote=True)}" {EXT}>{name}</a>' if k[1].startswith(SOURCE_SITES) else name
        note = next((f"<i>{v}</i>" for f_, v in FILE_NOTES.items() if k[0].startswith(f_)), "") or (f"<i>{esc(why[k[0]])}</i>" if why[k[0]] else "")
        out += f'<li><b>{link}{note}</b>{f"<span>{_pages(seen[k])}</span>" if any(seen[k]) else ""}</li>'
    return f'<ul class="vlt-src">{out}</ul>'


def _where(b):
    if not b["_ep"]:
        return "In the FBI Vault, the bureau’s public reading room:"
    doj = all("Justice Department" in s["file"] or not s.get("url") for s in b["source"])
    return "In the Justice Department’s public Epstein Library:" if doj else "In the publicly released Epstein files:"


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
         f'<h2 id="vb-src">Where it comes from</h2><p>{_where(b)}</p>{_sources(b)}'
         f'<div class="dv-ctx vlt-two"><div><b>How new is it?</b>{linked(b["newness"])}</div>'
         f'<div><b>What the page doesn’t show</b>{esc(b["limits"])}</div></div>')
    bg = [x for x in b.get("background") or [] if not x.get("url") or x["url"].startswith("http")]
    if bg:
        h += ('<details class="dv-src vlt-bg"><summary>Background sources · show list</summary><ol>'
              + "".join(f'<li>{esc(x["claim"])}' + (f' <a href="{_html.escape(x["url"], quote=True)}" {EXT}>{_html.escape(re.sub(r"^www[.]", "", x["url"].split("/")[2]))}</a>' if x.get("url") else "") + "</li>" for x in bg)
              + "</ol></details>")
    nav = ""
    if prev:
        nav += f'<a href="{path(prev)}"><span>← Previous</span><b>{hl(prev["headline"])}</b></a>'
    if nxt:
        nav += f'<a class="nx" href="{path(nxt)}"><span>Next →</span><b>{hl(nxt["headline"])}</b></a>'
    h += f'<nav class="dv-nav" aria-label="More briefs">{nav}</nav>'
    return (f'<header class="dv-top"><div class="wrap"><a class="dv-back" href="{ROOT}">← All the surprises</a>'
            f'<div class="dv-meta"><b>AI brief by Claude</b><a href="{ROOT}#{slugify(b["_subject"])}">{esc(b["_subject"])}</a>'
            f'<span>{"File" if b["_ep"] else "FBI page"}: {esc(b["doc_date"])}</span></div><h1 class="vlt-h">{hl(b["headline"])}</h1></div></header>'
            f'<div class="wrap dv-grid"><div class="dv-body">{h}</div><aside class="dv-toc"><b>In this brief</b>'
            + "".join(f'<a href="{path(b)}#{k}" data-jump="{k}">{l}</a>' for k, l in toc) + "</aside></div>")


def render_article(a, sec):
    every = sec["arts"]
    i = next(k for k, x in enumerate(every) if x["slug"] == a["slug"])
    prev, nxt = (every[i - 1] if i else None), (every[i + 1] if i < len(every) - 1 else None)
    h, toc = "", []
    for k, s in enumerate(a["sections"]):
        if s["h"]:
            toc.append((f"va-{k}", s["h"]))
            h += f'<h2 id="va-{k}">{esc(s["h"])}</h2>'
        h += "".join(f"<p>{linked(p)}</p>" for p in s["paras"])
    toc.append(("va-list", "The surprises in this story"))
    h += (f'<h2 id="va-list">The surprises in this story</h2><p>Each one opens a short brief with its {"source" if a["_ep"] else "FBI file and page"}.</p><ul class="vlt-src vlt-list">'
          + "".join(f'<li><a href="{path(b)}">{hl(b["headline"])}</a></li>' for b in a["_briefs"]) + "</ul>"
          f'<div class="dv-ctx vlt-one"><div><b>What these pages don’t show</b>{esc(a["limits"])}</div></div>')
    if a.get("background"):
        h += ('<details class="dv-src vlt-bg"><summary>' + ("Sources" if a["_ep"] else "Background sources") + ' · show list</summary><p>'
              + ("Every file and page this article cites:" if a["_ep"] else "The FBI pages are listed on each brief. The rest comes from:") + '</p><ol>'
              + "".join(f'<li>{esc(x["claim"])}' + (f' <a href="{_html.escape(x["url"], quote=True)}" {EXT}>{_html.escape(re.sub(r"^www[.]", "", x["url"].split("/")[2]))}</a>' if x.get("url") else "") + "</li>" for x in a["background"])
              + "</ol></details>")
    nav = ""
    if prev:
        nav += f'<a href="{path(prev)}"><span>← Previous</span><b>{hl(prev["title"])}</b></a>'
    if nxt:
        nav += f'<a class="nx" href="{path(nxt)}"><span>Next →</span><b>{hl(nxt["title"])}</b></a>'
    h += f'<nav class="dv-nav" aria-label="More articles">{nav}</nav>'
    return (f'<header class="dv-top"><div class="wrap"><a class="dv-back" href="{ROOT}">← All the surprises</a>'
            f'<div class="dv-meta"><b>AI article by Claude</b><a href="{ROOT}#{slugify(sec["epstein_title" if a["_ep"] else "articles_title"])}">{esc(sec["epstein_title" if a["_ep"] else "articles_title"])}</a>'
            f'<span>{len(a["_briefs"])} surprises linked</span></div><h1 class="vlt-h">{hl(a["title"])}</h1><p class="ia-dek">{esc(a["dek"])}</p></div></header>'
            f'<div class="wrap dv-grid"><div class="dv-body vlt-art">{h}</div><aside class="dv-toc"><b>In this article</b>'
            + "".join(f'<a href="{path(a)}#{k}" data-jump="{k}">{esc(l)}</a>' for k, l in toc) + "</aside></div>")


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
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(sec["arts"] + sec["all"]), "itemListElement": [
             {"@type": "ListItem", "position": i, "name": smart(b.get("title") or b["headline"]), "url": BASE + path(b)} for i, b in enumerate(sec["arts"] + sec["all"], 1)]}},
        _crumbs(("Home", BASE + "/"), (sec["title"], BASE + ROOT))]})


def ld_brief(b, sec):
    based = sorted({s["url"] for s in b["source"] if (s.get("url") or "").startswith("https://")})
    return _ld({"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": smart(b["headline"]), "description": smart(b["meta_description"]), "url": BASE + path(b),
         "datePublished": b["published"], "dateModified": b["published"], "articleSection": b["_subject"], "isBasedOn": based,
         "creditText": "Written by AI (Claude) for Heather Chappell", "author": AI, "publisher": PUB, "image": BASE + "/assets/share-card.jpg"},
        _crumbs(("Home", BASE + "/"), (sec["title"], BASE + ROOT), (b["headline"], BASE + path(b)))]})


def ld_article(a, sec):
    return _ld({"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": smart(a["title"]), "description": smart(a["meta_description"]), "url": BASE + path(a),
         "datePublished": a["published"], "dateModified": a["published"], "articleSection": a["subject"],
         "mentions": [{"@type": "Article", "headline": smart(b["headline"]), "url": BASE + path(b)} for b in a["_briefs"]],
         "creditText": "Written by AI (Claude) for Heather Chappell", "author": AI, "publisher": PUB, "image": BASE + "/assets/share-card.jpg"},
        _crumbs(("Home", BASE + "/"), (sec["title"], BASE + ROOT), (a["title"], BASE + path(a)))]})
