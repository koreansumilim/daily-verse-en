# Daily Grace Verse — Topic Verse Draw & Private Prayer Journal (`daily-verse-en`)

`https://koreansumilim.github.io/daily-verse-en/`

A quiet, free Christian devotional web tool. Pick a theme, draw one Scripture verse, sit with a one-line reflection and prayer prompt, save the verse as a square or story card (PNG), and keep a private gratitude & prayer journal that stays in your browser. Built and deployed 2026-12-24.

> **Copyright rule** — Every verse is quoted verbatim from the **World English Bible (WEB)**, a public-domain translation. Modern copyrighted translations (NIV, ESV, NLT, NKJV, etc.) are not used anywhere. Reflections and prayer prompts are original to this site.

## Files

| File | Purpose |
| --- | --- |
| `index.html` | Journal-spread layout: intro · theme tabs (6) · Scripture card · private journal panel · printable slots · FAQ (7) · JSON-LD (WebApplication, FAQPage) |
| `styles.css` | Blush ivory · dusty blue · soft linen pastel journal theme (system fonts only, zero external requests) |
| `app.js` | Verse draw · reflection/prayer · copy · Canvas Scripture card PNG (story/square) · localStorage journal |
| `verses.js` | **37 curated verses** (WEB, verified) + 6 topics + one-line reflection & prayer prompt |
| `config.js` | `siteUrl` · `storagePrefix` · overseas Christian printable slots (`prayerPlanner` **enabled:true** → KJI Studio Gumroad pack $4.90 · `scriptureCards` hidden, `showPlaceholder:false`) |
| `a2hs.js` | Shared "Add to Home Screen" module (byte-identical to `projects/shared/a2hs.js`, md5 `c6d26157…`) |
| `manifest.webmanifest` · `icons/` | PWA manifest + 192 / 512 / apple-touch icons |
| `favicon.svg` · `favicon.png` | Dusty-blue book + sparkle mark |
| `robots.txt` · `sitemap.xml` | Crawl + sitemap (lastmod 2026-12-24) |
| `previews/og.png` | 1200×630 Open Graph image |
| `tests/verify.py` · `tests/verse_sources.json` | Local Playwright verification + verbatim verse source snapshot |

## Features

- **Topic verse draw** — `Today's Grace` · `Peace` · `Strength` · `Gratitude` · `For Moms & Kids` · `Evening Rest`
  - On load, a **verse of the day** is selected deterministically from today's date (same verse on reload that day).
  - Pick a theme to draw one verse from it immediately; press `Draw a verse` to draw again (never repeats the verse on screen).
- **Warm one-line reflection + short prayer prompt** — individually written for all 37 verses.
- **Downloadable Scripture card** — drawn with the plain Canvas API.
  - Story card **1080×1920** (`daily-grace-verse-<id>-story.png`)
  - Square card **1080×1080** (`daily-grace-verse-<id>-square.png`)
  - Card shows the verse, `Psalm 23:1 · WEB`, reflection and prayer, with only a tiny brand line (minimal watermark).
  - On phones, uses the Web Share sheet for files when available, otherwise a normal download.
- **Copy** — verse + reference (WEB) + reflection + prayer in one tap.
- **Private Gratitude & Prayer Journal** — dated entries auto-saved after a 260 ms debounce (`localStorage` key `dailygrace.en.v1.journal`); saved-entry list with preview, load and delete; back-to-today. No server, no account.
- **Add to Home Screen** — one small button in the footer (`a2hs.js`).
- **Printable pack link (KJI Studio)** — the "For your quiet time" section links to the *Pastel Minimal Christian Printable Pack 2027* ($4.90 USD, Gumroad): 30-day prayer & gratitude planner (Letter/A4), 12 scripture cards and 6 phone wallpapers (KJV & WEB).
- **No ads** — no ad banners, no affiliate slots, no saju or quiz links anywhere.

## Scripture accuracy verification (2026-12-24)

- **Source**: World English Bible (WEB), public domain — retrieved verbatim through `bible-api.com` (`translation=web`) on 2026-12-24. Passage boundaries match the reference (e.g. Philippians 4:6-7 joined in order).
- **Snapshot check**: all 37 texts and references are stored in `tests/verse_sources.json`; `tests/verify.py` compares `verses.js` against them character-for-character on every run.
- Notation: the card kicker shows `WEB · Public Domain`, the reference reads `Psalm 23:1` on screen with `· WEB` on the Canvas card and `(WEB)` in copied text, plus a translation/disclaimer line in the footer.
- The verifier also fails if any forbidden modern translation label (NIV, ESV, NLT, NKJV, NASB) appears in verse text.

| Theme | Verses | Examples |
| --- | ---: | --- |
| Peace | 8 | Psalm 23:1, John 14:27, Philippians 4:6-7, Matthew 11:28 |
| Strength | 7 | Isaiah 41:10, Joshua 1:9, Philippians 4:13, Proverbs 3:5-6 |
| Gratitude | 7 | 1 Thessalonians 5:18, Psalm 100:4, Psalm 118:24 |
| For Moms & Kids | 8 | Psalm 127:3, Proverbs 22:6, Isaiah 54:13, Mark 10:14 |
| Evening Rest | 7 | Psalm 4:8, Psalm 121:3-4, Psalm 91:1-2, Psalm 131:2 |
| **Total** | **37** | |

## Printable slots — `config.js` `guide.slots` (prayerPlanner ON · scriptureCards hidden)

| Slot | Status | Product | Price | Link |
| --- | --- | --- | --- | --- |
| `prayerPlanner` | `enabled: true` · `showPlaceholder: false` | Pastel Minimal Christian Printable Pack 2027 (KJI Studio) | $4.90 | https://standby76.gumroad.com/l/pastel-minimal-christian-printable-pack-2027 |
| `scriptureCards` | `enabled: false` · `showPlaceholder: false` (hidden) | — | — | — |

- The link card opens in a new tab with `rel="noopener noreferrer"` and CTA 「View on Gumroad →」.
- Turn another slot on by putting its URL in `url` and setting `enabled: true`; `showPlaceholder: true` shows a non-clickable "Coming soon" card while off. No affiliate or ad slots exist.

## Verification

```bash
python3 tests/verify.py   # → tests/report.json (exit 0 when everything passes)
```

Covers static checks (files, SEO, JSON-LD FAQ parity, verbatim verse source match, printable slot state — prayerPlanner ON / scriptureCards hidden, no ads, zero external resources) + Playwright flows (theme tabs, draw, copy, both PNG card sizes and real dimensions, journal save/restore/delete, printable link card, a2hs, FAQ) + responsive layouts (1280 / 390 / 320). 2026-12-25 기준 **108/108 통과**.

## Run locally

```bash
python3 -m http.server 8000   # from this folder → http://localhost:8000/
```

No external requests, no external fonts, no build step.

## Deployment notes

- Repo: `koreansumilim/daily-verse-en` (public) — GitHub Pages `main / root`
- Root portal (`koreansumilim/koreansumilim.github.io`) card + `sitemap.xml` entry for `https://koreansumilim.github.io/daily-verse-en/`
- GSC URL-prefix property (HTML tag auto-verify) + submit `sitemap.xml`
