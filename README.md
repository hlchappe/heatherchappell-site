# heatherchappell.com: how it runs

This GitHub repository is the live site. DreamHost pulls it every 10 minutes, so a change pushed here goes live on its own.

- **Deep Dives:** a twice-daily Claude scheduled task finds new briefings in the Drive archive, adds them and pushes (see `MAINTAIN.md`).
- **YouTube:** the "YouTube feed" GitHub workflow saves new SIDE EYE videos into `data/youtube/` every 6 hours; the same Claude task turns them into episode pages.
- **Anything else:** ask Claude to change it, or edit `config.json` / `copy.json`, run `python3 build.py`, and push.

## Launch day (10 minutes, optional but speeds things up)
1. **Drive sharing:** set the magazine PDF and the SIDE EYE sources doc to "Anyone with the link → Viewer".
2. **Google:** add heatherchappell.com in Google Search Console (search.google.com/search-console) and submit `https://heatherchappell.com/sitemap.xml`.
3. **Bing (also feeds ChatGPT and Copilot search):** in Bing Webmaster Tools, choose "Import from Google Search Console". Optional: run `seo/indexnow_ping.sh` after each update.
More detail in `seo/SEO_LAUNCH.md`. Off-site ideas (YouTube About text, Amazon author page, LinkedIn link) are in `seo/AI_RECOMMENDATION_PLAN.md` and `seo/ENTITY_FACTS.md`, for whenever.

## Updating by hand (edit config.json, run `python3 build.py`, then push)
- **New SIDE EYE issue:** add an entry to `issues` with `"status": "out"`, plus its `pdf`, `amazon` and `sources` links. Placeholders use `"status": "soon"`.
- **New issue reader:** export the issue's pages as images into a folder like `issue2/` (Claude can do this from the PDF) and add a `reader` entry to that issue.
- **New episode:** add `{ "id": "VIDEO_ID", "ep": "EP02", "title": "…", "runtime": "24:10" }` to `youtube.episodes`. The id is the part after `watch?v=`. Newest goes last.
- **New Deep Dive:** each briefing gets its own page on the site (heatherchappell.com/deep-dives/nvidia-sec-probe/, etc.). To add one, ask Claude: "add my latest deep dive to the site". It pulls the full text from your Drive archive, adds the page, and features it at the top of the Reading section.
- Or just ask Claude: "add my latest deep dive / new episode to the site."

## Contact form (already set up; for reference)
The form is built in and posts to **Web3Forms** (free: 250 messages/month), with hCaptcha + a hidden honeypot + a 4-second "too fast to be human" check.
1. Go to web3forms.com, enter funkorama@gmail.com, and click Create Access Key. The key arrives by email.
2. In your Web3Forms dashboard turn on hCaptcha under spam protection.
3. Paste the key into `"web3formsKey": ""` in the config block of index.html (or ask Claude to do it).
Every message arrives from Web3Forms with the subject `[heatherchappell.com] <topic> — <name>`, and hitting Reply goes straight to the sender.

## Adding to Work → "Ideas for people who lead people"
1. Put the article text in `content/work/<slug>.md` (Markdown; tables are fine).
2. Put any handout PDF and page images in `assets/work/`.
3. Add an entry to `config.json` → `work.content`: `slug, date, kind, title, dek, md, image`, and optionally `handout: {pdf, title, pages:[…]}`.
4. Run `python3 build.py` and push. The card appears under Work on the homepage and /work/, and the article gets its own page at /work/<slug>/.

## Edwin Galloway's games site: moved to https://edwingalloway.com (Dec 25, 2026)
His page and ten games live on their own site now, with its files in its own folder on DreamHost, not in this repo. The old addresses here (`/edwingalloway/`, `/innercave/` and the other nine) forward there through `.htaccess`, so don't add games here. The files below are kept as the old copy.

How the old copy was built:
1. Put the playable build at `<slug>/play/index.html` (one folder per game, e.g. `innercave/play/`).
2. Add a 1600×1056 screenshot at `edwingalloway/img/<slug>.jpg` (a `.webp` is made automatically).
3. Add an entry at the TOP of `seo/edwin_games.json` → `games` (copy an existing one: slug, title, category, card, how, how_short, description, intro, image, image_alt, question).
4. Run `python3 build.py` and push. The card, the game's own page at `/<slug>/`, search data and sitemap are all generated.
