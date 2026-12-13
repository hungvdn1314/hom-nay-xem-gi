# System Patterns — Hôm Nay Xem Gì (24h Live Feed & Notification Engine Edition)

## Architecture
- **Design Philosophy**: Ambient Cinema (`#060608` Obsidian Cinema + Full-Width 3-Column Clean Gallery + Calm 4-Tab Command Dock + Unified 4-Tab Native Popover Filter Drawer) with bespoke `logo.svg` Clapperboard 3D emblem.
- **Core Design Tokens**:
  - Background Canvas: Obsidian `#060608` (`--bg-surface: #111116`, `--bg-elevated: #1A1A22`)
  - Primary Accent: Cinema Crimson `#F43F5E`, High-Contrast CTA `#FFFFFF` on `#060608`
  - Progressive Gradient Mixing: `@supports` `--in-oklab: in oklab` with empty fallback preamble
  - Typography: `Space Grotesk` (display headings), `Be Vietnam Pro` (body), `JetBrains Mono` (metadata & tabular counts)
- **Catalog Filtering & Zero-Jump Architecture**:
  - `#spotlightHeroShell` remains mounted permanently (never toggled off on filter clicks).
  - Horizontal `#commandDock` holds 4 core mode tabs (`all`, `recent24h`, `leaderboard`, `favorites`), live count, Sort select (`#sortBySelect`), and unified `Bộ Lọc` trigger (`#btnMobileFilterDrawer` opening `#mobileFilterDrawer`).
  - Unified `#mobileFilterDrawer` (`popover="auto"`) organizes all filters into **4 exclusive tabs** (`#filterDrawerTabs`: `genres`, `subgenres`, `format`, `channels` via `setFilterDrawerTab`) with `[data-open-filter-tab]` deep tab routing from header `46 Kênh`, Leaderboard buttons, and `#mobileBottomBar`.
  - **Uniform Component System (`v5.3.0`)**: `--radius-card: 12px`, `--radius-btn: 8px`, `--radius-modal: 16px`. Continue Watching `.continue-card`, Leaderboard `.chart-row-card` (segmented crimson controls, Gold/Silver/Bronze rank accents, zero-overlay thumbnails, full titles, stacked mobile cards), `#randomModal` (`random`/`detail`), `#theaterModal` (pinned header, `.cinema-dialog-scroll`, 2-group toolbar), `#qrModal` (`z-index: 992`), `#notificationPopover`, and `.empty-state-box` all share Obsidian surfaces and native thumbnail fallbacks (`__hmxgThumbLoad`/`__hmxgThumbError`).

## New Feature Subsystems (Full-Screen Cinema Hero + Scroll-Revealed Navigation)
- **Full-Screen `100dvh` MUBI Spotlight Hero (`#spotlightHeroShell`, `.cinema-stage`)**: Dual-layer `#spotlightBgA` / `#spotlightBgB` cross-fade backdrop (`contain: layout paint style`), `18s` Ken Burns drift (auto-paused during scrolling via `body.is-scroll-gliding` and when `body.is-hero-paused`), unboxed `.hero-brand-mark` top-left logo fading out smoothly on browse scroll, clean story synopsis extracted via `extractCleanPlotSummary` (prioritizing rich-story films in `getSpotlightCandidates`), single `Xem Ngay` CTA (`data-spotlight-watch`), MUBI 6-title hairline rail (`#spotlightTitleRail`), `#btnSpotlightPause` (WCAG 2.2.2), and `#btnHeroExplore` (`Cuộn xuống để xem thêm nội dung`).
- **2-Zone Compositor Scroll & Scroll-Revealed Chrome**: `ResizeObserver`-cached hero boundary prevents layout reads inside scroll/wheel handlers; `#siteHeader` & `#mobileBottomBar` stay `is-hero-hidden` + `inert` at Hero and reveal at `scrollY >= 0.52 * H`; native compositor `scrollToCinemaZone` snaps Hero (`0`) ↔ `#browseWorkspace` (`H`) across wheel, touch swipe, `/` shortcut (focusing `#searchInput` on `scrollend`), `#brandHomeBtn`, and `scrollend` mid-seam auto-settle without constraining free scrolling inside the catalog below.

## Subsystems Overview
1. **24-Hour Live Update Newfeed Engine**:
   - Tab: `[⚡ Mới Cập Nhật 24h]` in the master category tabs with dynamic count badge (`#tabRecentBadge`).
   - Dynamic delta timestamps: "15 phút trước", "35 phút trước", "1 giờ trước", etc.
   - Real-time update pill on film cards (`.card-update-pill`): `⚡ [Thời gian]`.
   - Chronological sorting by update timestamp descending.

2. **Follow & Notification Subsystem**:
   - Header Notification Bell (`#btnNotifOpen`): Features unread counter badge (`#notifCountBadge`) with pulsating beacon animation when unread updates exist.
   - Notification Popover Drawer (`#notificationPopover`): Frosted glass panel listing recent episodes of films followed by the user.
   - Quick Episode Play: Clicking any notification marks it as read, closes the popover, and instantly launches the Cinema Theater Modal directly at the updated episode.
   - Visual Indicators:
     - Card bookmark button (`.card-fav-btn`) acts as follow/unfollow toggle with instant toast confirmation.
     - Updated episode button in Theater Modal matrix features a glowing `.is-new` border and `[MỚI]` tag.
     - "Đã đọc hết" button to clear notification count.
   - LocalStorage synchronization (`homnayxemgi_favs`, `homnayxemgi_notifs`).

3. **Core Streaming Features**:
   - 16:9 Widescreen Film Cards with high-contrast frosted capsules ("Trọn bộ 1 tập" / "N phần") and pure SVG icons.
   - 64px Floating Frosted Glass Header (Brand title "HÔM NAY XEM GÌ", Randomizer on desktop, Notification Bell, Watchlist Bookmark) + Mobile Bottom Dock.
   - Two-Column Workspace (Sidebar: 11 weighted 3D Genres sorted by prevalence + 8 YouTube Channels | Main Feed: 16:9 Cards & Chart Mode).
   - Cinema Theater Modal with YouTube player, film engagement totals, and per-episode duration + view/like stats.
   - **Spotlight Randomizer Modal (`#randomModal`)**: Displays 16:9 poster, parts/duration/freshness badges, channel & multi-genre pills, 4 Bento stat boxes (Duration, Parts, Views, Likes), cleaned plot synopsis, and Watch / Roll / Bookmark actions.
   - **Weighted 3D Genre Classifier & Strict 3D Filter**: `GENRE_RULES` scores world-setting tiers higher than trope modifiers (`clean_plot_summary` removes bank/donate boilerplate); `is_valid_3d_film_video` / `isValid3dFilmClient` exclude 2D Manhua Audio series (`Tập 7xx`, `NGỰ THÚ SƯ MẠNH NHẤT`), 2025 `chiuchiusubtv` 2D uploads, and `<20m` clips.

4. **Dual Real-Time & Scheduled YouTube Synchronization Engine**:
   - **Live Serverless Edge API (`api/live-feed.js`)**: Runs on Vercel Node.js Serverless runtime with 5-minute Edge CDN caching (`s-maxage=300, stale-while-revalidate=600`). Uses YouTube RSS feeds concurrently with Innertube `/youtubei/v1/browse` (`VLUU...`, acting as both duration map and RSS-outage fallback), and enriches `views`, `likes`, and `publishedAt` via `YOUTUBE_API_KEY` (`videos.list?part=statistics,contentDetails,snippet`) or `/youtubei/v1/next`.
   - **Local Dev Mirror (`scripts/dev_server.py`)**: Serves static assets and mirrors `GET /api/live-feed` locally (`run_web.bat`).
   - **Persistent Catalog Updater (`scripts/update_youtube_feed.py`) & GitHub Actions**: Processes RSS feeds / Innertube browse fallback chronologically (oldest -> newest), collects views/likes/publish dates via `YOUTUBE_API_KEY` or Innertube `/next` (`--backfill-stats`), parses full merged ranges (`1+2`, `1-3`, `793+794`), assigns unique monotonic `index` (`1..N`), recalculates totals (`totalDurationSec`, `totalViews`, `totalLikes`), and bumps cache-busting query versions in `index.html`.
   - **Strict 24h Window & Exact Episode Playback**: `Mới Cập Nhật 24h` strictly shows updates within 24h; `openPlayer` and `#modalEpMatrix` resolve episodes by exact `videoId` and array index (`data-ep-pos`, fallback `partNumber`).

5. **Bento Card Stats, High-Density Chart Leaderboard & Inline Scope Filters**:
   - **Bento Dual-Pill Cards (`.card-bento-stats`)**: Standard 16:9 film cards display compact `tabular-nums` Views & Likes Bento pills cleanly below channel/genre metadata.
   - **Chart Leaderboard (`#leaderboardPanel`, `.chart-table-head`, `.chart-row-card`) & Period Engagement Scoring (`getFilmPeriodMetrics`)**: Ranks films in high-density chart rows by `views` or `likes` summed within `day` (24h), `week` (7d), `month` (30d), `year` (365d), or `all` across all or scoped Channels × Genres (synced two-way with Sidebar & Mobile Chips).
   - **Inline Channel/Category Toolbar (`#inlineFilterBar`)**: Lets users sort any Channel or Genre view by `Mới cập nhật`, `Xem nhiều nhất`, `Yêu thích nhất`, or `Cày đêm (Dài nhất)` within any timeframe window.

6. **Channel Registry & 3-Layer 3D Quality Gate**:
   - **Channel registry**: `CHANNELS` in `scripts/update_youtube_feed.py` (mirrored in `api/live-feed.js`) holds **46 vetted 3D Donghua & 3D AI channels** (latest additions: `MQV Vietsub`, `Bốn Lù Vietsub`, `Cosii Sub`, `Best Sub`, `Coi TV`, `TusVietsub`, `Tiểu Hồ Tu Tiên`, `Kon Review`, `Thỏ Sub – Phim AI Vietsub`, `KaoKao VIETSUB`, `Master Review`). Non-3D channels (`thongocstudio`, `gavangtutien`, `thaolac`, `tydemuoi`, `besuastudio`, `muoimuoilamphim`, `thietreview`) are permanently blacklisted via `BANNED_CHANNEL_IDS` / `BANNED_CHANNELS_CLIENT`.
- **Auto Linked-Channel Grouping (`_fetch_channel_home_signals`, `_extract_ownership_signatures`, `scan_channel_ownership_signatures`, `detect_linked_channel_groups`, `merge_linked_group_films`)**: Scans channel Home pages (`WEB_PAGE_TYPE_CHANNEL` Collaborator/Featured links), sister-channel bio phrases (`kênh phụ ... <name>`), and channel/video descriptions for symmetric hashed ownership signatures (bank account numbers, emails, social/YT links), groups linked channels via Union-Find (`channelGroups`, currently merging 3 clusters into 38 studio entries: 6-in-1 `Hệ Thống Mộng Ảnh Studio`, 3-in-1 `Hệ Thống MyCherrySub`, & 2-in-1 `Hệ Thống Trùm Phim Sinh Tồn New`), and merges cross-channel series into unified films.
- **Multi-Select 2-Tier Scope Filtering (`genres` + `subGenres`)**: `state.selectedChannels`, `state.selectedGenres`, and `state.selectedSubGenres` (backed by 16 niche themes in `SUB_GENRE_RULES` such as `Sinh tồn xa lộ / Xe cộ`, `Đô thị âm nhạc / Showbiz`, `Kỷ băng hà / Thiên tai`, etc.) use `Set` collections (with `genreMatchMode` `or` / `and`), synchronized across Sidebar `#genreNavList` & searchable/expandable `CHỦ ĐỀ CHI TIẾT` chips (`[data-subgenre-list]`, parent-matching float `.is-parent-match`), `#channelDrawer` Studio Picker (`state.channelEntries`), `#mobileFilterDrawer`, Leaderboard scope buttons (`#btnLbChannels`, `#btnLbGenres`), `#activeScopeBadges` per-chip removal, Theater/Randomizer clickable tags, mobile dock `#mobileDockChannelLabel`, and multi-value URL params (`?channels=...&genres=...&subgenres=...&gmode=and`, keeping legacy `?channel=` / `?genre=` mapping via `resolveChannelSelectionId`).
   - **3-Layer Non-3D & Dead-Video Quality Filter**: `VI_DIACRITIC_RE` + `NON_3D_TITLE_REGEX` + `is_generic_title_segment` + `duration > 0` checks (Python `is_valid_3d_film_video`, Serverless `isValid3dFilmVideo`, Client `isValid3dFilmClient`) block foreign/non-Vietnamese titles, 2D comic reviews, audio novels, `< 20m` clips, live streams (`\blive\s+stream\b`), teasers, and empty/generic titles; `--prune-dead` verifies suspect items via YouTube oEmbed (`401`/`403`/`404`/`410`).
   - `sync_channel_meta` keeps `data.channels` (id, name, url, filmCount) and `stats.totalChannels` synchronized on every save (counting multi-channel `channelIds`). `fetch_channel_browse_data` follows `continuationCommand` pagination with no video limit (`fetch_all_pages=True`), and `series_grouping_key` / `seriesGroupingKeyClient` unify same-name series within and across related channels.
   - **Discovery (`--discover-channels`)**: `search_candidate_channels` (Innertube `/youtubei/v1/search`, `params: EgIYAg==` for >20 min) -> `score_channel` (3D Quality Gate: >= 80% of latest 20 uploads >= 40 min and passing `is_valid_3d_film_video`) -> staged in `discovered_channels.json` for manual approval; never auto-merged.
   - **Continue Watching**: `state.progress` (`homnayxemgi_progress`: filmId -> videoId, pos, label, total, ts; max 30) saved in `openPlayer` via `saveProgress`; `#continueShelf` rendered by `renderContinueShelf`; card click resumes the saved episode.
   - **Theater modal**: `renderPlayerExtras` (tags that apply channel/genre filters, synopsis, related films by genre then channel), `stepEpisode` (prev/next), share (clipboard / Web Share), open on YouTube.
   - **URL deep-linking**: `syncUrl` / `syncScopeToUrl` / `applyDeepLinkFromUrl` keep `?film=&ep=&tab=&channel=&genre=&metric=&range=` in sync (guarded by `state.urlReady` so the initial render does not wipe incoming params).
   - **Filters/cards**: `#durationSelect` buckets (short <1.5h, medium 1.5-3h, long 3-6h, marathon >6h); cards show 2 genre chips and a `.card-info-btn` that opens the spotlight modal via `openRandomizer(film)`.

7. **Reliable Background Auto-Update & Dispatch Architecture**:
   - **Client Sync vs Background Sync**: `/api/live-feed` (Serverless Edge) runs on user visit to immediately reflect uploads in DOM without waiting for GitHub commit. Background sync (`scripts/update_youtube_feed.py`) runs in GitHub Actions to permanently commit to `data.js`.
   - **Cron Trigger Endpoint (`/api/cron-update`)**: Exposes an endpoint callable by external free crons (like `cron-job.org`) to send `workflow_dispatch` requests directly to GitHub API (`POST /repos/:owner/:repo/actions/workflows/auto_update_youtube.yml/dispatches`), bypassing GitHub schedule queue delays.
   - **Cache Policy**: `data.js` and `youtube_films_catalog.json` use `Cache-Control: no-cache, no-store, must-revalidate` in `vercel.json` to prevent browsers or edge nodes from holding outdated catalogs.

8. **Cinematic Hero, Progress Badges, Playback Resume, Smart QR & Theater Enhancements (2026-11-17)**:
   - **Spotlight Hero v2 (`#spotlightHeroShell`, `.spotlight-hero`)**: Rendered at top of default browse feed (`tab=all`, page 1) as an Asymmetric Nordic Split Cinema Stage (`1.85fr` stage + `0.95fr` Frosted Glass Up-Next Rail on desktop; 16:9 stacked stage + horizontal scroll rail on tablet/mobile). `getSpotlightCandidates()` selects Top 6 channel-diversified films ranked by recency, views/likes engagement, series depth, and clean plot availability. `formatSpotlightEditorial()` splits Display Title + Hook + clean Synopsis (also powering `#randomModal` & `#theaterModal`), `getHiResPosterUrls()` serves `maxresdefault.jpg` (`1280×720`) with `120×90` placeholder fallback, and `updateSpotlightSlide()` crossfades slides non-destructively with a 7s progress bar, keyboard arrows, and touch swipe.
   - **Card Continue Watching Progress Bar (`.card-progress-bar-wrap`)**: Placed at bottom edge of thumbnail on film cards present in `state.progress`, showing a Glacier Ice Blue progress track, percentage, and episode label. Badge layout coordinates with `.film-card.has-progress .card-duration-badge` (`bottom: 1.85rem`) to guarantee zero badge collision.
   - **Playback Timestamp Resume & YouTube Integration**: `state.progress` persists elapsed `timeSec`. When reopening a video with `timeSec > 15`, YouTube player appends `&start=${Math.floor(timeSec)}`. Listens to YouTube iframe postMessage `infoDelivery` (`currentTime`) to continually update progress in local storage.
   - **Auto-Play Next Episode Engine (`#btnToggleAutoNext`, `#autoNextOverlay`)**: Toggleable in player toolbar. Listens to `YT.PlayerState.ENDED` (`playerState === 0`) to trigger a 5-second countdown banner with "Hủy" and "Xem Ngay", seamlessly transitioning to the next episode.
   - **Theater Wide Mode (`#btnTheaterWide`, `.cinema-dialog-shell.is-wide`)**: Expands modal width from standard container to `96vw` with increased viewport height for immersive cinema viewing.
   - **Ambient Dim Mode (`#btnAmbientDim`, `.cinema-dialog-shell.is-dimmed`)**: Dims surrounding header, episodes matrix, and ambient lights to 0.08 opacity, keeping only the 16:9 cinema viewport illuminated with floating `#btnAmbientUndim`.
   - **Standalone Pure Client-Side QR Generator (`#qrModal`, `generateQrSvg`)**: Pure JavaScript QR matrix generator (Type 1-10, Level L ECC) that outputs crisp SVG markup without external dependencies or CDNs, allowing instant handover of current film & episode deep link to mobile phones or Smart TVs.
