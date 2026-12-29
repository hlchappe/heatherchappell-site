"""The FBI Vault: /fbi-vault-surprises/ (opening page: one block per topic from vault_briefs/_front.json, with a case summary, 3 to 5 facts and the deep dives)
and /fbi-vault-surprises/topic-<name>/ (every article and brief on that topic). The Epstein Files: /epstein-files/ (index: the texts by date, then topics).
Every brief and article of both sections lives at /fbi-vault-surprises/<slug>/, so addresses that were already shared keep working.

Data: vault_briefs/_section.json (section copy + the order of subjects and briefs) and vault_briefs/<slug>.json.
To add a brief: drop its JSON in vault_briefs/, add its slug to a subject's "briefs" list in _section.json, run build.py.
To add an FBI article: also list its slug in its topic's "articles" and give it a short name in "article_labels", both in _front.json.

Overview articles: vault_articles/<slug>.json, listed in _section.json "articles"; "[words](brief:<slug>)" in the text links a brief.
Epstein files: articles go in "epstein_articles" and in the "articles" list of their topic. Topics are the subjects with "group": "epstein"; section copy is under "epstein".
An article can also have "summary" (the short version), "people" [{name, who}], "timeline" [{date, event}], "source" {file, url, note} (one file or a list) and "related_briefs"; paragraphs that start "- " become a list.
A source with "page_url" links its page number straight to that page of the PDF.
The texts: each published episode named epstein-texts-<n> becomes a part by itself; its "related_briefs" names the article, and the dates come from its summary ("from ... , shown").

load(site_dir)               -> section dict with "subjects": [{name, note, briefs: [brief, ...]}], "all": [brief, ...] and "arts": [article, ...]
frag_home(sec)               -> homepage topic links (filled into #vaultcards)
render_index(sec)            -> inner HTML of #divepage for the FBI Vault opening page
render_topic(t, sec)         -> the same for one topic page, ld_topic(t, sec) its JSON-LD
frag_epstein(sec), render_epstein(sec), ld_epstein(sec) -> the same three for The Epstein Files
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
EROOT = "/epstein-files/"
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


def bold(s):
    """Escaped text with **bold** parts."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(s))


def paras(p):
    return "".join(f"<p>{esc(x)}</p>" for x in ([p] if isinstance(p, str) else p or []))


def fmt(d):
    x = datetime.date.fromisoformat(d)
    return f"{x:%b} {x.day}, {x.year}"


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")


def path(b):
    return f"{ROOT}{b['slug']}/"


def root(x):
    return EROOT if x["_ep"] else ROOT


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
        a["_briefs"] = [by[s] for s in dict.fromkeys(used + (a.get("related_briefs") or []))]  # KeyError here = a link to a brief that doesn't exist
    # Epstein group: every published SIDE EYE episode whose slug starts "epstein-" (config.json has the list, episodes/<slug>.json the page)
    eps = json.loads((pathlib.Path(site_dir) / "config.json").read_text(encoding="utf-8")).get("youtube", {}).get("episodes") or []
    live = {e.get("id"): e for e in eps}
    pages = [json.loads(f_.read_text(encoding="utf-8")) for f_ in sorted((pathlib.Path(site_dir) / "episodes").glob("epstein-*.json"))]
    sec["eps"] = sorted((e for e in pages if e.get("id") in live), key=lambda e: e.get("date") or "")
    for e in sec["eps"]:
        e.setdefault("thumb", live[e["id"]].get("thumb"))
    arts = {a["slug"]: a for a in sec["arts"]}
    sec["topics"] = [s for s in sec["subjects"] if s.get("group") == "epstein"]
    for s in sec["topics"]:
        s["arts"] = [arts[x] for x in s.get("articles") or []]
        for a in s["arts"]:
            a["_topic"] = s["name"]
    sec["parts"] = []
    for e in sec["eps"]:
        m = re.fullmatch(r"epstein-texts-(\d+)", e["slug"])
        if m:
            c = re.search(r".* from (.+?), shown", e.get("summary") or "")
            art = next((arts[x] for x in e.get("related_briefs") or [] if x in arts), None)
            if art:
                art["_topic"] = sec["epstein"]["texts_title"]
            sec["parts"].append({"n": int(m.group(1)), "covers": c.group(1) if c else "", "ep": e, "art": art})
    sec["parts"].sort(key=lambda x: x["n"])
    for a in sec["arts"]:
        if a["_ep"] and not a.get("_topic"):
            raise ValueError(f"Epstein article {a['slug']} is in no topic and on no episode")
    # FBI topics: _front.json holds the case summaries and the picked facts; the briefs come from the subject of the same name
    front = json.loads((d / "_front.json").read_text(encoding="utf-8"))
    subs = {s["name"]: s for s in sec["subjects"] if s.get("group") != "epstein"}
    sec["front"] = front["groups"]
    sec["labels"] = front["article_labels"]
    sec["ftopics"] = []
    for g in sec["front"]:
        for t in g["topics"]:
            s = subs.pop(t["subject"])
            t["id"] = slugify(t["subject"])  # also the old jump address on the index
            t["path"] = f"{ROOT}topic-{t['id']}/"
            t["note"] = s.get("note")
            t["briefs"] = s["briefs"]
            t["arts"] = [arts[x] for x in t["articles"]]
            for b in t["briefs"]:
                b["_t"] = t
            for a in t["arts"]:
                a.setdefault("_t", t)
            for x, _ in t["bullets"]:
                if by[x] not in t["briefs"]:
                    raise ValueError(f"_front.json: {x} is not a brief on {t['subject']}")
            sec["ftopics"].append(t)
    lost = list(subs) + [a["slug"] for a in sec["arts"] if not a["_ep"] and ("_t" not in a or a["slug"] not in sec["labels"])]
    if lost:
        raise ValueError(f"_front.json is missing: {lost}")
    return sec


def count(n, word="surprise"):
    return f"{n} {word}{'' if n == 1 else 's'}"


def card(b, tag="h3"):
    return (f'<article class="wkd-c vlt-c"><div class="m"><b>{esc(b["_subject"])}</b><span>{esc(b["doc_date"])}</span></div>'
            f'<{tag}><a href="{path(b)}">{hl(b["headline"])}</a></{tag}><p class="bl">{esc(b["meta_description"])}</p>'
            f'<a class="go" href="{path(b)}" aria-label="Read the brief: {esc(b["headline"])}">Read the brief →</a></article>')


def art_card(a, tag="h3"):
    n = len(a["_briefs"])
    return (f'<article class="wkd-c vlt-c vlt-a"><div class="m"><b>{esc(a["subject"])}</b><span>{esc(a["covers"]) if a["_ep"] and a.get("covers") else f"{count(n)} linked"}</span></div>'
            f'<{tag}><a href="{path(a)}">{hl(a["title"])}</a></{tag}><p class="bl">{esc(a["dek"])}</p>'
            f'<a class="go" href="{path(a)}" aria-label="Read the article: {esc(a["title"])}">Read the article →</a></article>')


def linked(p):
    """Article text: "[words](brief:slug)" becomes a link to that brief, "[words](https://...)" a link to that page."""
    t = re.sub(r"\[([^\]]+)\]\(brief:([a-z0-9-]+)\)", lambda m: f'<a href="{ROOT}{m.group(2)}/">{m.group(1)}</a>', esc(p))
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: f'<a href="{m.group(2)}" {EXT}>{m.group(1)}</a>', t)


def rich(p):
    """Article text with links and **bold**."""
    t = re.sub(r"(\[(?:[^\]]*, )?p\.) (\d+\])", "\\1 \\2", p)  # "p. 225" stays on one line
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", linked(t))


def _list(items):
    return '<ul class="vlt-ul">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def _text(ps):
    """Paragraphs of an article section; a run of "- " paragraphs is one list."""
    out, run = "", []
    for p in ps + [""]:
        if p.startswith("- "):
            run.append(rich(p[2:]))
            continue
        out += _list(run) if run else ""
        run = []
        out += f"<p>{rich(p)}</p>" if p else ""
    return out


def frag_home(sec):
    """Homepage: one link per topic, no headlines."""
    return "".join(f'<h3 class="vlt-sub">{esc(g["name"])}</h3><div class="ddf vlt-nav vlt-hn">'
                   + "".join(f'<a href="{ROOT}#{t["id"]}">{esc(t["nav"])}</a>' for t in g["topics"]) + "</div>" for g in sec["front"])


def part_card(x, tag="h3"):
    """One part of the texts: article link first, then the video link. A part without an article shows its video alone."""
    a, e = x["art"], x["ep"]
    u = f'/episodes/{e["slug"]}/'
    h = f'<article class="wkd-c vlt-c vlt-p"><div class="m"><b>Part {x["n"]}</b><span>{esc(x["covers"])}</span></div>'
    if a:
        h += (f'<{tag}><a href="{path(a)}">{hl(a["title"])}</a></{tag}><p class="bl{" sum" if a.get("short_summary") else ""}">{bold(a.get("short_summary") or a["dek"])}</p>'
              f'<a class="go" href="{path(a)}" aria-label="Read the article: {esc(a["title"])}">Read the article →</a>'
              f'<div class="vlt-vid"><b>Video</b><a href="{u}">{esc(e["title"])}</a>')
    else:
        h += f'<{tag}><a href="{u}">{esc(e["title"])}</a></{tag}><p class="bl">{esc(e.get("summary"))}</p><div class="vlt-vid"><b>Video</b>'
    return h + f'<a class="go" href="{u}" aria-label="Watch the video: {esc(e["title"])}">Watch the video →</a></div></article>'


def frag_epstein(sec):
    """Homepage: each part of the texts as its article link and then its video link, then one line per topic article."""
    li = ""
    for x in sec["parts"]:
        a, e = x["art"], x["ep"]
        u = f'/episodes/{e["slug"]}/'
        v = re.sub(r"^.*?Pt \d+ of \d+: ", "", e["title"])
        img = esc("/" + e["thumb"].lstrip("/")) if e.get("thumb") else f'https://i.ytimg.com/vi/{esc(e["id"])}/hqdefault.jpg'
        li += (f'<li><a class="im" href="{u}" tabindex="-1" aria-hidden="true"><img src="{img}" alt="" width="160" height="90" loading="lazy" decoding="async"></a>'
               f'<div><b>Part {x["n"]} · {esc(x["covers"])}</b>'
               + (f'<a href="{path(a)}"><i>Article</i>{hl(a["title"])}</a>' if a else "")
               + (f'<p class="sum">{bold(a["short_summary"])}</p>' if a and a.get("short_summary") else "")
               + f'<a href="{u}"><i>Video</i>{esc(v)}</a></div></li>')
    arts = [a for s in sec["topics"] for a in s["arts"]]
    return (f'<ul class="vlt-hp">{li}</ul><h3 class="vlt-sub">More articles</h3><ul class="vlt-src vlt-list vlt-ha">'
            + "".join(f'<li><a href="{path(a)}">{hl(a["title"])}</a></li>' for a in arts) + "</ul>")


def render_epstein(sec):
    c = sec["epstein"]
    briefs = [b for b in sec["all"] if b["_ep"]]
    arts = [a for a in sec["arts"] if a["_ep"]]
    i = slugify(c["texts_title"])
    j = slugify(c["topics_title"])
    nav = f'<a href="{EROOT}#{i}">{esc(c["texts_title"])} <small>{len(sec["parts"])}</small></a>' + "".join(
        f'<a href="{EROOT}#{slugify(s["name"])}">{esc(s["name"])} <small>{len(s["arts"]) + len(s["briefs"])}</small></a>' for s in sec["topics"])
    body = (f'<section class="wkd-wk" aria-labelledby="{i}"><h2 id="{i}">{esc(c["texts_title"])}<small>{len(sec["parts"])} parts so far</small></h2>'
            f'<p class="vlt-note">{esc(c["texts_note"])}</p><div class="wkd-g">{"".join(part_card(x) for x in sec["parts"])}</div></section>'
            f'<section class="wkd-wk vlt-all" aria-labelledby="{j}"><h2 id="{j}">{esc(c["topics_title"])}<small>{len(sec["topics"])} topics</small></h2>'
            f'<p class="vlt-note">{esc(c["topics_note"])}</p></section>')
    for s in sec["topics"]:
        k = slugify(s["name"])
        n, m = len(s["arts"]), len(s["briefs"])
        cnt = ([f'{n} article{"" if n == 1 else "s"}'] if n else []) + [f'{m} surprise{"" if m == 1 else "s"}']
        body += (f'<section class="wkd-wk" aria-labelledby="{k}"><h2 id="{k}">{esc(s["name"])}<small>{" · ".join(cnt)}</small></h2>'
                 f'<p class="vlt-note">{esc(s["note"])}</p>'
                 + (f'<h3 class="vlt-sub">{"Article" if n == 1 else "Articles"}</h3><div class="wkd-g">{"".join(art_card(a, "h4") for a in s["arts"])}</div>' if n else "")
                 + f'<h3 class="vlt-sub">Surprises</h3><div class="wkd-g">{"".join(card(b, "h4") for b in s["briefs"])}</div>'
                 f'<p class="vlt-up"><a href="{EROOT}#on-this-page">↑ Back to the topics</a></p></section>')
    return (f'<header class="dv-top"><div class="wrap"><a class="dv-back" href="/#epstein-files">← Back to the site</a>'
            f'<div class="dv-meta"><b>AI articles by Claude</b><span>{len(arts)} articles</span><span>{len(sec["parts"])} videos</span><span>{len(briefs)} surprises</span><span>Updated {fmt(sec["updated"])}</span></div>'
            f'<h1>{esc(c["title"])}</h1>'
            f'<p class="dv-from" style="text-transform:none;font:17px/1.55 var(--serif);color:#cfc6b8">{_lede(c)}</p></div></header>'
            f'<div class="wrap wkd"><nav class="ddf vlt-nav" id="on-this-page" aria-label="On this page">{nav}</nav>'
            f'<div class="dv-plain vlt-how" style="margin-top:26px"><strong>{esc(sec["how_title"])}</strong>{esc(c["how"])} '
            f'<a href="#contact" data-topic="">{esc(sec["correct_cta"])}</a></div>{body}'
            f'<p class="vlt-note" style="margin-top:44px">Looking for the FBI files? <a href="{ROOT}">The FBI Vault has its own page.</a></p></div>')


def _lede(sec):
    a, b = sec["intro"].split("{Claude}", 1)
    return esc(a) + f'<a href="https://claude.ai/" {EXT} style="color:inherit">Claude</a>' + esc(b)


def _dives(t, sec):
    return "".join(f'<a href="{path(a)}">Deep dive: {esc(sec["labels"][a["slug"]])} →</a>' for a in t["arts"])


def _topic_nav(sec):
    return "".join(f'<div><b>{esc(g["name"])}</b>' + "".join(f'<a href="{ROOT}#{t["id"]}">{esc(t["nav"])}</a>' for t in g["topics"]) + "</div>" for g in sec["front"])


def render_index(sec):
    n = sum(len(t["briefs"]) for t in sec["ftopics"])
    k = sum(not a["_ep"] for a in sec["arts"])
    body = ""
    for g in sec["front"]:
        body += f'<p class="vt-g">{esc(g["name"])}</p>'
        for t in g["topics"]:
            m = len(t["briefs"])
            more = (f'<a class="all" href="{path(t["briefs"][0])}">Read the full surprise →</a>' if m == 1 else
                    f'<a class="all" href="{t["path"]}">See all {count(m)} →</a>')
            body += (f'<details class="vt"><summary><h2 id="{t["id"]}">{esc(t["name"])}</h2><span class="vt-k">{esc(t["kicker"])}</span></summary><div class="vt-b">'
                     f'<div class="vt-2"><div class="vt-s"><h3>What happened</h3>{paras(t["summary"])}</div>'
                     f'<div class="vt-f"><h3>{"Little-known fact" if len(t["bullets"]) == 1 else "Little-known facts"} from the files</h3><ul>'
                     + "".join(f'<li><a href="{ROOT}{s}/">{esc(x)}</a></li>' for s, x in t["bullets"])
                     + f'</ul></div></div><div class="vt-go">{_dives(t, sec)}{more}</div>'
                     f'<p class="vlt-up"><a href="{ROOT}#topics">↑ All topics</a></p></div></details>')
    every = "".join(f'<li><a href="{t["path"]}">{esc(t["name"])}</a><span>{count(len(t["briefs"]))}</span></li>' for t in sec["ftopics"])
    return (f'<header class="dv-top"><div class="wrap"><a class="dv-back" href="/#vault">← Back to the site</a>'
            f'<div class="dv-meta"><b>AI articles by Claude</b><span>{k} articles</span><span>{n} surprises</span><span>Updated {fmt(sec["updated"])}</span></div>'
            f'<h1>{esc(sec["title"])}</h1>'
            f'<p class="dv-from" style="text-transform:none;font:17px/1.55 var(--serif);color:#cfc6b8">{_lede(sec)}</p></div></header>'
            f'<div class="wrap wkd"><span id="the-articles"></span><span id="from-the-fbi-vault"></span><nav class="vt-nav" id="topics" aria-label="Topics">{_topic_nav(sec)}</nav>{body}'
            f'<section class="wkd-wk vlt-all" aria-labelledby="all-the-surprises"><h2 id="all-the-surprises">Every surprise, by topic<small>{n} surprises</small></h2>'
            f'<ul class="vlt-src vlt-list vt-all">{every}</ul></section>'
            f'<div class="dv-plain vlt-how"><strong>{esc(sec["how_title"])}</strong>{esc(sec["how"])} '
            f'<a href="#contact" data-topic="">{esc(sec["correct_cta"])}</a></div>'
            f'<section class="wkd-wk"><h2 id="{sec["old_anchors"][0]}">The Epstein Files</h2>{"".join(f"<span id={chr(34)}{x}{chr(34)}></span>" for x in sec["old_anchors"][1:])}'
            f'<p class="vlt-note">Jeffrey Epstein’s texts, articles and surprises have their own page. <a href="{EROOT}">Open The Epstein Files →</a></p></section></div>')


def render_topic(t, sec):
    """One topic: the case summary, its articles, then every brief as a plain list, grouped by the article that uses it."""
    groups, left = [], list(t["briefs"])
    for a in t["arts"]:
        got = [b for b in a["_briefs"] if b in left]
        left = [b for b in left if b not in got]
        if got:
            groups.append((a, got))
    if left:
        groups.append((None, left))
    m = len(t["briefs"])
    lst = lambda L: '<ul class="vlt-src vlt-list">' + "".join(f'<li><a href="{path(b)}">{hl(b["headline"])}</a></li>' for b in L) + "</ul>"
    if len(groups) == 1:
        body = lst(groups[0][1])
    else:
        lab = lambda a: sec["labels"][a["slug"]] if a else "More surprises"
        body = ('<nav class="ddf vlt-nav" aria-label="Surprises by story">' + "".join(f'<a href="{t["path"]}#{slugify(lab(a))}">{esc(lab(a))} <small>{len(L)}</small></a>' for a, L in groups) + "</nav>"
                + "".join(f'<h3 class="vlt-gl" id="{slugify(lab(a))}">{esc(lab(a))}</h3>{lst(L)}' for a, L in groups))
    arts = (f'<section class="wkd-wk" aria-labelledby="deep-dives"><h2 id="deep-dives">{"Deep dive" if len(t["arts"]) == 1 else "Deep dives"}<small>{count(len(t["arts"]), "article")}</small></h2>'
            f'<div class="wkd-g">{"".join(art_card(a) for a in t["arts"])}</div></section>') if t["arts"] else ""
    na = f'<span>{count(len(t["arts"]), "article")}</span>' if t["arts"] else ""
    return (f'<header class="dv-top"><div class="wrap"><a class="dv-back" href="{ROOT}#{t["id"]}">← The FBI Vault</a>'
            f'<div class="dv-meta"><b>AI articles by Claude</b>{na}<span>{count(m)}</span></div>'
            f'<h1>{esc(t["name"])}</h1><p class="ia-dek">{esc(t["kicker"])}</p></div></header>'
            f'<div class="wrap wkd"><div class="vt-s vt-lead"><h2>What happened</h2>{paras(t["summary"])}</div>'
            + (f'<p class="vlt-note" style="margin-top:18px">{esc(t["note"])}</p>' if t.get("note") and t["id"] not in ("civil-rights-files", "1996-olympics-bombing", "organized-crime-united-states", "organized-crime-international", "1970s-abuse-rings") else "")
            + arts + f'<section class="wkd-wk" aria-labelledby="surprises"><h2 id="surprises">The surprises<small>{count(m)}</small></h2>{body}</section>'
            f'<p class="vlt-up"><a href="{ROOT}#topics">← All topics</a></p></div>')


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


# The third is the House Oversight Committee's public release folder of Epstein estate records, the fourth has the FBI review of Crossfire Hurricane
SOURCE_SITES = ("https://vault.fbi.gov/", "https://www.justice.gov/epstein/", "https://www.dropbox.com/scl/fo/9bq6uj0pnycpa4gxqiuzs/",
                "https://www.whitehouse.gov/", "https://archive.org/details/Watergate")

FILE_NOTES = {"100-HQ-442529": "“Communist Influence in Racial Matters”",
              "FBI Vault file on a 1970s Chicago case": "The file is titled with one man’s name. Being named in a file is no sign of guilt."}


def _left_out(note, shown):
    """"Page numbers left out because ..." above a list of page numbers reads as if it meant those; say "other"."""
    if not shown or "left out" not in note or "ther page number" in note:
        return note
    note = re.sub(r"^A page number is", "Another page number is", note)
    note = re.sub(r"^(One|Two|Some) page number", r"\1 other page number", note)
    note = re.sub(r"^Page number left out because the page", "Another page number is left out because that page", note)
    note = re.sub(r"^Page numbers (are )?left out because the pages", "Other page numbers are left out because those pages", note)
    return re.sub(r"^Page numbers (are )?left out", "Other page numbers are left out", note)


def _sources(b):
    files, seen, why = [], {}, {}
    direct = {}  # page number -> address of that page, for a PDF that can be opened at a page
    for s in b["source"]:
        if s.get("page_url"):
            direct.setdefault((s["file"], s["url"]), {})[int(s["page"])] = s["page_url"]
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
        note = next((f"<i>{v}</i>" for f_, v in FILE_NOTES.items() if k[0].startswith(f_)), "") or (f"<i>{esc(_left_out(why[k[0]], any(seen[k])))}</i>" if why[k[0]] else "")
        if k in direct:
            pg = [f'<a href="{_html.escape(u, quote=True)}" {EXT}>{n}</a>' for n, u in sorted(direct[k].items())]
            out += (f'<li><b>{link}<i>Page numbers are the ones printed on the page. The PDF count is one higher.</i></b>'
                    f'<span class="pg">Page{"s" if len(pg) > 1 else ""} {" and ".join([", ".join(pg[:-1]), pg[-1]] if len(pg) > 1 else pg)}</span></li>')
            continue
        out += f'<li><b>{link}{note}</b>{f"<span>{_pages(seen[k])}</span>" if any(seen[k]) else ""}</li>'
    return f'<ul class="vlt-src">{out}</ul>'


def _where(b):
    if any(s.get("url", "").startswith("https://www.whitehouse.gov/") for s in b["source"]):
        return "In the FBI’s own review of the case, released by the White House:"
    if not b["_ep"]:
        if any("//archive.org/" in s.get("url", "") for s in b["source"]):
            return "In the FBI Vault, the bureau’s public reading room, and on the Internet Archive:"
        return "In the FBI Vault, the bureau’s public reading room:"
    doj = all("Justice Department" in s["file"] or not s.get("url") for s in b["source"])
    return "In the Justice Department’s public Epstein Library:" if doj else "In the publicly released Epstein files:"


def render_brief(b, sec):
    every = [x for x in sec["all"] if x["_ep"] == b["_ep"]]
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
    return (f'<header class="dv-top"><div class="wrap"><a class="dv-back" href="{EROOT if b["_ep"] else ROOT + "#" + b["_t"]["id"]}">← {"The Epstein Files" if b["_ep"] else "The FBI Vault"}</a>'
            f'<div class="dv-meta"><b>AI brief by Claude</b><a href="{EROOT + "#" + slugify(b["_subject"]) if b["_ep"] else b["_t"]["path"]}">{esc(b["_subject"] if b["_ep"] else b["_t"]["name"])}</a>'
            f'<span>{"File" if b["_ep"] else "FBI page"}: {esc(b["doc_date"])}</span></div><h1 class="vlt-h">{hl(b["headline"])}</h1></div></header>'
            f'<div class="wrap dv-grid"><div class="dv-body">{h}</div><aside class="dv-toc"><b>In this brief</b>'
            + "".join(f'<a href="{path(b)}#{k}" data-jump="{k}">{l}</a>' for k, l in toc) + "</aside></div>")


def render_article(a, sec):
    every = [x for x in sec["arts"] if x["_ep"] == a["_ep"]]
    here = EROOT + "#" + slugify(a["_topic"]) if a["_ep"] else a["_t"]["path"]
    i = next(k for k, x in enumerate(every) if x["slug"] == a["slug"])
    prev, nxt = (every[i - 1] if i else None), (every[i + 1] if i < len(every) - 1 else None)
    h, toc = "", []
    if a.get("summary"):
        toc.append(("va-short", "The short version"))
        h += f'<div class="dv-bl" id="va-short"><strong>The short version</strong>{_text(a["summary"])}</div>'
    if a.get("people"):
        toc.append(("va-who", "Who’s who"))
        h += '<h2 id="va-who">Who’s who</h2>' + _list(f'<strong>{esc(x["name"])}:</strong> {esc(x["who"])}' for x in a["people"])
        if a["sections"] and not a["sections"][0]["h"]:
            h += '<hr class="vlt-hr">'
    for k, s in enumerate(a["sections"]):
        if s["h"]:
            toc.append((f"va-{k}", s["h"]))
            h += f'<h2 id="va-{k}">{esc(s["h"])}</h2>'
        h += _text(s["paras"])
    if a.get("timeline"):
        toc.append(("va-time", "Timeline"))
        h += '<h2 id="va-time">Timeline</h2><dl class="vlt-time">' + "".join(f'<div><dt>{esc(x["date"])}</dt><dd>{esc(x["event"])}</dd></div>' for x in a["timeline"]) + "</dl>"
    toc.append(("va-list", "The surprises in this story"))
    h += (f'<h2 id="va-list">The surprises in this story</h2><p>Each one opens a short brief with its {"source" if a["_ep"] else "FBI file and page"}.</p><ul class="vlt-src vlt-list">'
          + "".join(f'<li><a href="{path(b)}">{hl(b["headline"])}</a></li>' for b in a["_briefs"]) + "</ul>"
          f'<div class="dv-ctx vlt-one"><div><b>What these pages don’t show</b>{esc(a["limits"])}</div></div>')
    if a.get("source"):
        files = a["source"] if isinstance(a["source"], list) else [a["source"]]
        toc.append(("va-src", "Sources"))
        h += (f'<h2 id="va-src">Sources</h2><ul class="vlt-src">' + "".join(f'<li><b><a href="{_html.escape(x["url"], quote=True)}" {EXT}>{esc(x["file"])}</a><i>{esc(x["note"])}</i></b></li>' for x in files) + "</ul>"
              '<details class="dv-src vlt-bg"><summary>Other sources · show list</summary><ol>'
              + "".join((f'<li><a href="{_html.escape(y["url"], quote=True)}" {EXT}>{esc(y["label"])}</a>. {esc(y["claim"])}</li>' if y.get("url") else f'<li>{esc(y["claim"])}</li>') for y in a["background"]) + "</ol></details>")
    elif a.get("background"):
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
    return (f'<header class="dv-top"><div class="wrap"><a class="dv-back" href="{EROOT if a["_ep"] else ROOT + "#" + a["_t"]["id"]}">← {"The Epstein Files" if a["_ep"] else "The FBI Vault"}</a>'
            f'<div class="dv-meta"><b>AI article by Claude</b><a href="{here}">{esc(a["_topic"] if a["_ep"] else a["subject"])}</a>'
            f'<span>{count(len(a["_briefs"]))} linked</span></div><h1 class="vlt-h">{hl(a["title"])}</h1><p class="ia-dek">{esc(a["dek"])}</p></div></header>'
            f'<div class="wrap dv-grid"><div class="dv-body vlt-art">{h}</div><aside class="dv-toc"><b>In this article</b>'
            + "".join(f'<a href="{path(a)}#{k}" data-jump="{k}">{esc(l)}</a>' for k, l in toc) + "</aside></div>")


def _ld(o):
    return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace("</", "<\\/") + "</script>"


PUB = {"@type": "Person", "@id": BASE + "/#person", "name": "Heather Chappell", "url": BASE + "/"}
AI = {"@type": "SoftwareApplication", "name": "Claude", "applicationCategory": "AI assistant", "url": "https://claude.ai/"}


def _crumbs(*items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": smart(n), "item": u} for i, (n, u) in enumerate(items, 1)]}


def _home(x, sec):
    return (sec["epstein"]["title"], BASE + EROOT) if x["_ep"] else (sec["title"], BASE + ROOT)


def ld_epstein(sec):
    return ld_index(sec, True)


def ld_index(sec, ep=False):
    c, r = (sec["epstein"], EROOT) if ep else (sec, ROOT)
    items = [x for x in sec["arts"] + sec["all"] if x["_ep"] == ep]
    return _ld({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": c["title"], "url": BASE + r, "description": smart(c["meta_description"]),
         "dateModified": sec["updated"], "publisher": PUB,
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [
             {"@type": "ListItem", "position": i, "name": smart(b.get("title") or b["headline"]), "url": BASE + path(b)} for i, b in enumerate(items, 1)]}},
        _crumbs(("Home", BASE + "/"), (c["title"], BASE + r))]})


def ld_topic(t, sec):
    items = t["arts"] + t["briefs"]
    return _ld({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": f'{t["name"]}: {sec["title"]}', "url": BASE + t["path"], "description": topic_desc(t),
         "dateModified": sec["updated"], "publisher": PUB,
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [
             {"@type": "ListItem", "position": i, "name": smart(b.get("title") or b["headline"]), "url": BASE + path(b)} for i, b in enumerate(items, 1)]}},
        _crumbs(("Home", BASE + "/"), (sec["title"], BASE + ROOT), (t["name"], BASE + t["path"]))]})


def topic_desc(t):
    return smart(f'{t["kicker"]}. What happened, in plain words, and {count(len(t["briefs"]), "little-reported fact")} from the FBI’s public files.')


def ld_brief(b, sec):
    based = sorted({s["url"] for s in b["source"] if (s.get("url") or "").startswith("https://")})
    return _ld({"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": smart(b["headline"]), "description": smart(b["meta_description"]), "url": BASE + path(b),
         "datePublished": b["published"], "dateModified": b["published"], "articleSection": b["_subject"], "isBasedOn": based,
         "creditText": "Written by AI (Claude) for Heather Chappell", "author": AI, "publisher": PUB, "image": BASE + "/assets/share-card.jpg"},
        _crumbs(("Home", BASE + "/"), _home(b, sec), (b["headline"], BASE + path(b)))]})


def ld_article(a, sec):
    return _ld({"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": smart(a["title"]), "description": smart(a["meta_description"]), "url": BASE + path(a),
         "datePublished": a["published"], "dateModified": a["published"], "articleSection": a["subject"],
         "mentions": [{"@type": "Article", "headline": smart(b["headline"]), "url": BASE + path(b)} for b in a["_briefs"]],
         "creditText": "Written by AI (Claude) for Heather Chappell", "author": AI, "publisher": PUB, "image": BASE + "/assets/share-card.jpg"},
        _crumbs(("Home", BASE + "/"), _home(a, sec), (a["title"], BASE + path(a)))]})
