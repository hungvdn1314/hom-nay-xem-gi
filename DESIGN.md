# Brand & Design System: Hôm Nay Xem Gì (Ambient Cinema · PA 1 Clean Gallery)

> Version: 5.4.0 (Competitor-Benchmarked UX Release)  
> Aesthetic Persona: Ambient Cinema (Editorial Dark Obsidian + Calm Command Dock + 4-Tab Popover Filter Drawer + Full-Width 3-Column Gallery)  
> Brand Mark: Custom Clapperboard 3D · Play-AI Emblem (`logo.svg` + `icons/`)

---

## 1. Executive Summary & Design Read
- **Product Kind**: Curated 3D donghua, anime, and animated series cinema archive (`9,615` pure 3D films across `46` vetted YouTube channels / `38` unified studio entries, organized into 10 canonical genres and 16 searchable sub-genre niches).
- **Design Read**: `Reading this as: High-contrast dark-room cinema library ("Hôm Nay Xem Gì") for Vietnamese 3D donghua enthusiasts, pairing full-bleed Ambilight editorial spotlighting with a frictionless dual-axis Command Dock + Sticky Sidebar catalog.`
- **Logo Identity (`logo.svg` & `icons/`)**:
  - Audited `100/100` (`svg_audit.py`) flat architectural 256×256 vector mark (`fill-rule="evenodd"`, zero gradients, `#FFFFFF` primary on dark / `#09090B` primary on light + `#F43F5E` Brand Crimson accent).
  - Combines a `-15°` hinged cinema clapperboard (`75°` cutout bars), a `45°`-beveled 3D crimson side depth plate, and a central `30°` negative-space Play cutout centered around a 4-point AI Spark core.
  - Exported full responsive & PWA icon suite in `icons/` (`favicon.svg` with light/dark `prefers-color-scheme` CSS, obsidian-tiled `favicon.ico`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `maskable-512.png`, `site.webmanifest`, and mono/light/dark SVGs).
- **Anti-Patterns Avoided**: No AI-purple cyan glows, no UI emojis, no redundant discovery carousel bloat between Hero and Catalog, and zero layout jump when filtering.

---

## 2. The 8 Core Design Dimensions
1. **Color Palette**:
   - `--bg-canvas: #060608` (Obsidian Void)
   - `--bg-surface: #111116` (Elevated Obsidian)
   - `--bg-elevated: #1A1A22` (Control Surface)
   - `--text-primary: #F8FAFC` / `--text-secondary: #C4C7D0` / `--text-muted: #848894`
   - `--border-hairline: rgba(255, 255, 255, 0.1)` / `--border-strong: rgba(255, 255, 255, 0.25)`
2. **Accent (< 10% surface)**: `--accent: #F43F5E` (Cinema Crimson), `--cta-bg: #FFFFFF` / `--cta-fg: #060608`. Gradients use progressive `@supports` `--in-oklab` (`in oklab` with empty fallback preamble).
3. **Typography**: Body `'Be Vietnam Pro'` (`1.55` line-height), Mono telemetry `'JetBrains Mono'`.
4. **Display Font**: `'Space Grotesk'` (`-0.03em` tight editorial display tracking).
5. **Layout Model**:
   - **Full-Screen `100dvh` MUBI Minimalist Cinema Hero (`#spotlightHeroShell`)**: Dual-layer cross-fading full-bleed artwork + `18s` Ken Burns drift, unboxed top-left Clapperboard 3D brand signature (`.hero-brand-mark`), lower-left editorial column (kicker + 2-line title + 4–5 line extracted `extractCleanPlotSummary` plot synopsis + solo `[ ▶ Xem Ngay ]` CTA), MUBI 6-title hairline rail (`#spotlightTitleRail`) with `7s` crimson tick progress & accessible pause control (`#btnSpotlightPause`), and bare bottom scroll cue (`Cuộn xuống để xem thêm nội dung ↓`).
   - **2-Zone Compositor Scroll & Scroll-Revealed Header**: `#siteHeader` & `.mobile-bottom-bar` stay hidden (`is-hero-hidden` + `inert`) while viewing Hero (`scrollY < 0.52 * H`) and slide cleanly into view upon scrolling down into `#browseWorkspace` (`#continueShelf` + `#catalogSection`). Decisive `scrollToCinemaZone` snaps Hero ↔ Browse without getting stuck midway while keeping catalog scrolling 100% free.
   - **Catalog Workspace (`#catalogSection`)**:
     - **Calm Horizontal Sticky Command Dock (`#commandDock`)**: 4 core modes (`Tất Cả`, `Mới 24h`, `Bảng XH`, `Tủ Phim`) + live result count + single `XẾP` select + primary `Bộ Lọc` trigger (`popovertarget="mobileFilterDrawer"`) with active condition count pill (`#filterActiveCount`).
     - **Unified 4-Tab Native Popover Filter Drawer (`#mobileFilterDrawer`)**: Replaces both the static left sidebar and separate studio drawer with one clean 4-tab drawer (`Thể Loại` | `Ngách` | `Thời Lượng` | `Kênh`). Only one panel is visible at a time (`[hidden]`-switched), keeping 10-genre multi-select (`Bất kỳ`/`Tất cả`), searchable 16-niche `CHỦ ĐỀ CHI TIẾT`, Duration/Format/Timeframe chips, and 46-channel studio directory organized cleanly. Context triggers (`#btnChannelsDrawer`, `#btnLbChannels`, `#mobileBottomBar` `46 Kênh`) open the drawer directly on the matching tab via `data-open-filter-tab`.
     - **Full-Width 3-Column Cinema Gallery (`#cardsWidescreenGrid`)**: Full-container-width 3-column grid on desktop (2-col tablet, 1-col mobile) with clean framed `#111116` cards: zero overlaid badges/buttons on the 16:9 poster (`card-thumbnail-box` contains only crisp `<img>` + fallback + slim `3px` progress track if watching), dedicated `.card-top-meta` bar above titles (`MỚI`/rank/time left, duration + `Chi Tiết` info + `Lưu` bookmark right), **100% unclipped full `.card-title`**, and quiet channel/views/parts footer. Continue Watching cards (`.continue-card`), Leaderboard chart rows (`.chart-row-card` with segmented crimson controls, Top 1/2/3 Gold/Silver/Bronze ranks, zero-overlay thumbnails, unclipped titles, and inline Info/Save buttons), `#randomModal` (`random` / `detail` modes), `#theaterModal` (pinned header, 2-group toolbar, inline telemetry/tags/inset synopsis, Obsidian episode capsules, zero-overlay related cards), `#notificationPopover`, `#qrModal`, empty states, and `.mobile-bottom-bar` all strictly share the same `#060608`/`#111116`/`#F43F5E` tokens and clean poster-first anatomy.
6. **Component Style**: `--radius-card: 12px`, `--radius-btn: 8px`, `--radius-modal: 16px`, `>= 44px` hero/modal CTAs, native `popover="auto"` Unified 4-Tab Filter Drawer.
7. **Mood & Vibe**: Obsidian Cinema Screening Room (Apple TV+ / Criterion / MUBI restraint).
8. **Density**: 3 / 10 (Uncluttered 3-column 16:9 gallery frames, zero poster overlays, progressive tabbed filtering).
