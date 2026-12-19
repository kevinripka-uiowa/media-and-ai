# Media and AI

Two reference pages on AI for people who make media, published with GitHub Pages:

- **AI timeline** (`docs/timeline.html`, "AI Inflection Points in Media Creation"): AI models as the root, branching into research, computer use, writing, voice, images, design, video, code, and XR.
- **AI tools and models** (`docs/guide.html`): the tools people use to make media with AI (desktop apps, notebooks, AI inside creative software, and aggregators), and the models underneath (text, images, video, audio, 3D), with what each is good for and what each new release solved.

Live site: https://kevinripka-uiowa.github.io/media-and-ai/

Both pages wear the header and style of https://kevinripka.com. The website itself is not in this repo.

## How it's built

- `ai-timeline.html` is generated. `python3 ai-build/build.py` copies the design of `media-timeline.html` (a design source only; it isn't published), takes its AI rows, and adds the rows in `ai-build/out_*.json` and `extra.json`. `fixes.json`, `manual_lanes.json`, and `drop.json` adjust them. Edit those files rather than the generated page.
- **On the horizon**: after the last point, scrolling on or clicking "On the horizon" zooms out to a 2027 outlook. Its content lives in `ai-build/horizon.json`. Each item names the timeline titles that lead to it (`from`), which become clickable chips.
- The guide's content lives in `guide/guide.json`. `guide/render.py` turns it into the page; its docstring lists the fields.
- `python3 make_site.py` writes `docs/`: `timeline.html` and `guide.html`, each with the website's header (these two pages last in the menu) and Swiss style, plus `index.html`, which forwards to the timeline.

On the timeline the 2022–now stretch scales with its event count (`PX_PER_EVENT` in `build.py`), and the lane lines and both "Now" markers sit just after the latest event, so new rows lengthen the timeline.

After changing either page, run `python3 make_site.py` and commit `docs/`.

Preview locally: `python3 -m http.server 8418 --directory docs`, then open http://localhost:8418/timeline.html.

## Keeping it current

The Monday "Weekly media digest" task flags news that might belong on the timeline. It writes proposed rows to `timeline-candidates/YYYY-MM-DD.json` (kept out of git). Each entry says whether it's a new row or an update to an existing one, and why, plus a full row in the format below. New rows go in `ai-build/extra.json` (or a new `out_*.json` added to `build.py`). Then rebuild, run `make_site.py`, check, and push.

Timeline row format: `[lane, year, date label, title, note, professionals, public, flags (k = key, c = contested), sources, kind (tool/practice/fix)]`.

For the guide, update `guide/guide.json` when a model or tool gets a major release: the new version, what it solved, and a source. Change `updated` to the month you checked.
