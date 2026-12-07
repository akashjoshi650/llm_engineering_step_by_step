# LLM Engineering, Station by Station

**Open the notes:** https://akashjoshi650.github.io/llm_engineering_step_by_step/

Beginner-friendly notes that grow as I learn, following Ed Donner's *LLM Engineering* course. Each chapter is a "station" on a metro map. Week 1, Week 2 and six extra stations (things the course skips) are written; later weeks show as "coming soon".

It's a Progressive Web App: it can be installed on a phone or computer and works offline.

## Read it on your own computer

Double-click `index.html`. To install it as an app, serve it instead:

```bash
python -m http.server 5192
```

Then open http://localhost:5192.

## Add a station

1. Find the station's `id` in `route.json`.
2. Write `content/<id>.md`. The extra syntax is listed at the top of `build.py`.
3. Run `python build.py` (needs `pip install -r requirements.txt`).

## Code

`code/` holds the full solutions shown in the notes. They were tested against a pretend LLM server, not the paid APIs. `[[code:file.py]]` in a chapter shows that file, so notes and code always match.

Model names and prices were checked on 7 December 2026.

## How it's published

Every push to `main` runs `.github/workflows/deploy.yml`, which builds the site and deploys it to GitHub Pages. One-time setup: **Settings → Pages → Source: GitHub Actions**.
