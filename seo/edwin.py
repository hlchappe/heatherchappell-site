"""Builds Edwin Galloway's games site from seo/edwin_games.json.

Writes the game cards, workshop questions and JSON-LD into edwingalloway/index.html (between <!--GAMES-->,
<!--QUESTIONS--> and <!--LD--> markers) and one landing page per game at /<slug>/index.html, which frames the
game itself from /<slug>/play/index.html.

To add a game: put the playable build at <slug>/play/index.html, a 1600x1056 screenshot at
edwingalloway/img/<slug>.jpg, add an entry to seo/edwin_games.json (newest first), then run python3 build.py.
"""
import html, json, pathlib, re

BASE = "https://heatherchappell.com"
E = lambda s: html.escape(str(s or ""), quote=True)
ACCENTS = ["amber", "violet", "mint"]


def _card(g, i):
    acc = g.get("accent") or ACCENTS[i % len(ACCENTS)]
    img = g["image"]
    webp = img.rsplit(".", 1)[0] + ".webp"
    how = "".join(f"<li>{E(x)}</li>" for x in g.get("how") or [])
    return f'''<article class="game g-{acc}">
  <a class="shot" href="/{g['slug']}/" aria-label="Play {E(g['title'])}">
   <picture><source srcset="/{E(webp)}" type="image/webp"><img src="/{E(img)}" width="1600" height="1056" alt="{E(g.get('image_alt') or g['title'])}"{' loading="lazy"' if i else ''}></picture>
   <span class="pl">▶ Play</span>
  </a>
  <div class="gtx">
   <p class="q">{E(g.get('category'))}</p>
   <h2>{E(g['title'])}</h2>
   <p>{E(g.get('card'))}</p>
   <ul class="how">{how}</ul>
   <div class="acts"><a class="btn solid" href="/{g['slug']}/">Play</a><a class="btn ghost" href="/{g['slug']}/play/">Full screen</a></div>
  </div>
 </article>
'''


def _page(g, nxt):
    h1 = E(g.get("title_main") or g["title"]) + (f' <span>{E(g["title_sub"])}</span>' if g.get("title_sub") else "")
    intro = "".join(f"<p>{E(x)}</p>" for x in g.get("intro") or [])
    t, d, slug = E(g["title"]), E(g.get("description")), g["slug"]
    nav = f'<a href="/{nxt["slug"]}/" style="text-align:right">Next game<b>{E(nxt["title"])} →</b></a>' if nxt else ""
    ld = json.dumps({"@context": "https://schema.org", "@type": "VideoGame", "name": g["title"], "url": f"{BASE}/{slug}/",
                     "description": g.get("description"), "image": f"{BASE}/{g['image']}", "gamePlatform": "Web browser",
                     "playMode": "SinglePlayer", "isAccessibleForFree": True,
                     "author": {"@type": "Person", "name": "Edwin Galloway", "url": f"{BASE}/edwingalloway/"}}, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t}: a game by Edwin Galloway</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{BASE}/{slug}/">
<meta property="og:title" content="{t}: a game by Edwin Galloway">
<meta property="og:description" content="{d}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}/{slug}/">
<meta property="og:image" content="{BASE}/{E(g['image'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="author" content="Edwin Galloway">
<meta name="theme-color" content="#0e0d12">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500&family=Space+Grotesk:wght@500;600&display=swap" rel="stylesheet">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230e0d12'/%3E%3Ccircle cx='32' cy='32' r='13' fill='none' stroke='%23e9b44c' stroke-width='5'/%3E%3C/svg%3E">
<link rel="stylesheet" href="/edwingalloway/site.css">
<script type="application/ld+json">{ld.replace("</", "<\\/")}</script>
</head>
<body>
<header class="top"><div class="wrap">
 <a class="mark" href="/edwingalloway/"><i aria-hidden="true"></i>Edwin Galloway</a>
 <nav aria-label="Sections"><a href="/edwingalloway/#games">Games</a><a href="/edwingalloway/#approach">Approach</a><a href="/edwingalloway/#about">About</a></nav>
</div></header>
<main class="wrap">
<header class="gp-head">
<p class="eyebrow">{E(g.get('category'))}</p>
<h1>{h1}</h1>
<div class="poem">{intro}</div>
</header>
<section aria-label="Play {t}">
<div class="frame"><iframe src="/{slug}/play/" title="{t}, a game by Edwin Galloway" allow="fullscreen" loading="eager"></iframe></div>
<div class="under"><p>{E(g.get('how_short'))}</p><a class="btn solid" href="/{slug}/play/">Play full screen</a></div>
</section>
<nav class="next" aria-label="More games"><a href="/edwingalloway/">← All games</a>{nav}</nav>
</main>
<footer><div class="wrap"><span>A game by Edwin Galloway · free to play</span><a href="/edwingalloway/">More games</a></div></footer>
</body>
</html>
'''


def build(site_dir):
    D = pathlib.Path(site_dir)
    data = json.loads((D / "seo" / "edwin_games.json").read_text())
    games = data["games"]
    idx = (D / "edwingalloway" / "index.html").read_text()
    cards = "".join(_card(g, i) for i, g in enumerate(games))
    # 3+ games: newest stays a big feature card, the rest sit in a two-column grid
    idx = re.sub(r'<section class="wrap games[^"]*"', '<section class="wrap games%s"' % (" many" if len(games) > 2 else ""), idx, count=1)
    qs = "".join(f'   <p>{E(g["question"])}<small>Became {E(g["title"])}</small></p>\n' for g in games if g.get("question"))
    qs += "".join(f"   <p>{E(q)}<small>In the workshop</small></p>\n" for q in data.get("workshop") or [])
    idx = re.sub(r'<p class="lede">.*?</p>', '<p class="lede">Each one starts from a single question about play, then gets played, watched and rebuilt until the answer feels good in your hands. No accounts, no ads, nothing to install.</p>', idx, count=1)
    person = {"@type": "Person", "@id": f"{BASE}/edwingalloway/#edwin", "name": "Edwin Galloway", "jobTitle": "UX and product designer",
              "url": f"{BASE}/edwingalloway/", "image": f"{BASE}/edwingalloway/img/edwin.jpg"}
    vg = [{"@type": "VideoGame", "name": g["title"], "url": f"{BASE}/{g['slug']}/", "author": {"@id": person["@id"]},
           "gamePlatform": "Web browser", "playMode": "SinglePlayer", "isAccessibleForFree": True, "image": f"{BASE}/{g['image']}"} for g in games]
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [person] + vg}, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    for tag, val in (("GAMES", cards), ("QUESTIONS", qs), ("LD", ld)):
        idx = re.sub(rf"<!--{tag}-->.*?<!--/{tag}-->", lambda m: f"<!--{tag}-->\n{val}<!--/{tag}-->", idx, count=1, flags=re.S)
    (D / "edwingalloway" / "index.html").write_text(idx)
    for i, g in enumerate(games):
        nxt = games[(i + 1) % len(games)] if len(games) > 1 else None
        (D / g["slug"]).mkdir(exist_ok=True)
        (D / g["slug"] / "index.html").write_text(_page(g, nxt))
    return ["/edwingalloway/"] + [f"/{g['slug']}/" for g in games]
