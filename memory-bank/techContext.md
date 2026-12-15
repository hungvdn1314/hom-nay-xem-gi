# Tech Context — Film AI 3D Web App

## Technologies
- **HTML5:** Semantic markup, accessibility tags (`aria-*`, `role`), WCAG AA compliant.
- **CSS3:** Custom properties (design tokens), CSS Grid, Flexbox, backdrop-filter, smooth transitions.
- **JavaScript (ES6+):** Pure vanilla JS, debounced search, DOM manipulation, YouTube Embed API integration, LocalStorage for state persistence.
- **Assets:** YouTube CDN (`https://i.ytimg.com/vi/{id}/hqdefault.jpg`), Lucide SVG vector icons.
- **Testing:** Python `http.server`, Puppeteer MCP for visual regression and interaction verification.

## Channel Sources & Discovery (update)
- 46 YouTube channels are tracked (see `CHANNELS` in `scripts/update_youtube_feed.py`, mirrored in `api/live-feed.js`). Keep both lists identical.
- `python scripts/update_youtube_feed.py --discover-channels` searches YouTube for new 3D film channels, scores them with the 3D Quality Gate and writes `discovered_channels.json` (manual approval; add approved entries to both `CHANNELS` lists).
- Maintenance flags in `scripts/update_youtube_feed.py`: `--clean-3d` (re-apply 3D filter + 16 sub-genre classification), `--prune-dead` (check oEmbed for 401/403/404/410 dead videos), `--sync-groups` (studio clustering), `--backfill`, `--full-scan`, `--fast` (skip remote desc fetch on clean), `--repair-dates`.
- `YOUTUBE_API_KEY` (GitHub Secret) enables YouTube Data API v3 stats; zero-key Innertube (`browse VLUU...`, `next`, `search`) is the fallback.
- Local static test: `python -m http.server 18257 --bind 127.0.0.1` (serves static assets + `catalog.json`). Updating `.github/workflows/*` requires a GitHub token with `workflow` scope (PAT classic `workflow` or GitHub CLI `gh auth refresh -s workflow`).
- Production data source: Minified `catalog.json` hosted on orphan branch `data` (fetched via `raw.githubusercontent.com` / `cdn.jsdelivr.net`), excluded from Vercel builds via `.vercelignore` and `vercel.json` `git.deploymentEnabled.data = false`.
- Update script flags: `--catalog-json <path>` and `--catalog-only` write minified JSON directly without regenerating `data.js` or bumping `index.html`.
- New localStorage key: `homnayxemgi_progress` (continue watching).
