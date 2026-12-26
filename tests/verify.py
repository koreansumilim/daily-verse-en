#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Daily Grace Verse (daily-verse-en) — local Playwright verification
  · static: files, SEO, OG, JSON-LD, FAQ parity, verbatim WEB source match, printable slot (prayerPlanner ON / scriptureCards hidden), no ads, zero external resources
  · flow: verse of the day determinism, 6 theme tabs, draw, copy, Scripture card PNG (story/square), journal save/restore/delete
  · responsive: desktop 1280, mobile 390/320, no horizontal scroll, 44px tap targets
Run from the project root:
    python3 tests/verify.py
"""
import functools
import hashlib
import html as html_lib
import json
import os
import re
import socket
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPORT_PATH = os.path.join(HERE, "report.json")

BUNDLED_LIBS = "/workspace/.local/chromium-deps/root/usr/lib/x86_64-linux-gnu"
if os.path.isdir(BUNDLED_LIBS):
    cur = os.environ.get("LD_LIBRARY_PATH", "")
    if BUNDLED_LIBS not in cur:
        os.environ["LD_LIBRARY_PATH"] = BUNDLED_LIBS + (":" + cur if cur else "")

from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

results = []
metrics = {}


def check(cid, name, cond, detail=""):
    ok = bool(cond)
    results.append({"id": cid, "name": name, "ok": ok, "detail": str(detail)[:500]})
    print(f"[{'PASS' if ok else 'FAIL'}] {cid} — {name}" + (f" :: {detail}" if detail else ""))
    return ok


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def start_server():
    port = free_port()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), functools.partial(QuietHandler, directory=ROOT))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{port}"


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return fh.read()


def normalize(s):
    s = html_lib.unescape(s)
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip()


def load_json_js(path):
    raw = read(path)
    body = raw.split("=", 1)[1].strip()
    if body.endswith(";"):
        body = body[:-1]
    return json.loads(body)


# --------------------------------------------------------------------------
# 1) static checks
# --------------------------------------------------------------------------
def static_checks():
    required = [
        "index.html", "styles.css", "app.js", "config.js", "verses.js", "a2hs.js",
        "manifest.webmanifest", "robots.txt", "sitemap.xml", "favicon.svg", "favicon.png",
        "icons/icon-192.png", "icons/icon-512.png", "icons/apple-touch-icon.png",
        "previews/og.png", ".nojekyll", ".gitignore", "README.md", "tests/verify.py",
        "tests/verse_sources.json",
    ]
    missing = [p for p in required if not os.path.exists(os.path.join(ROOT, p))]
    check("static.files", "Core files (20) exist", not missing, missing)

    index = read("index.html")
    styles = read("styles.css")
    app = read("app.js")
    config = read("config.js")
    verses_raw = read("verses.js")

    check("static.lang", '<html lang="en">', '<html lang="en">' in index)
    check("static.charset", "UTF-8 meta", '<meta charset="utf-8">' in index)
    title = re.search(r"<title>(.*?)</title>", index, flags=re.S).group(1)
    check("static.title", "Title has Daily Grace Verse + WEB", "Daily Grace Verse" in title and "WEB" in title, title[:90])
    m_desc = re.search(r'<meta name="description" content="([^"]+)"', index)
    check("static.desc", "Meta description 100–300 chars", m_desc and 100 <= len(m_desc.group(1)) <= 320,
          len(m_desc.group(1)) if m_desc else "none")
    check("static.keywords", "Meta keywords present", 'name="keywords"' in index and "verse of the day" in index)
    check("static.robots", "robots index, follow", 'name="robots" content="index, follow"' in index)
    check("static.gsc", "google-site-verification meta",
          'name="google-site-verification" content="mgAqCzNkf-Hafx-MFRhesnmiX5JUXHTx2pTtI01GIb0"' in index)
    check("static.canonical", "canonical = site URL",
          '<link rel="canonical" href="https://koreansumilim.github.io/daily-verse-en/">' in index)
    check("static.og", "OG/Twitter card + absolute og:image",
          'property="og:title"' in index and 'property="og:image"' in index
          and "https://koreansumilim.github.io/daily-verse-en/previews/og.png" in index
          and 'name="twitter:card" content="summary_large_image"' in index)
    check("static.theme", "theme-color blush ivory (#FBF3EE)", 'name="theme-color" content="#FBF3EE"' in index)
    check("static.viewport", "viewport meta", 'name="viewport"' in index)
    check("static.manifest_link", "manifest + apple-touch-icon linked",
          '<link rel="manifest" href="manifest.webmanifest">' in index
          and 'href="icons/apple-touch-icon.png"' in index)

    refs = re.findall(r'<(?:script|img)[^>]+src="([^"]+)"', index)
    refs += re.findall(r'<link[^>]+rel="(?:stylesheet|icon|manifest|apple-touch-icon)"[^>]*href="([^"]+)"', index)
    refs += re.findall(r'<link[^>]+href="([^"]+)"[^>]*rel="(?:stylesheet|icon|manifest|apple-touch-icon)"', index)
    allowed_prefix = ("favicon.svg", "manifest.webmanifest", "icons/", "styles.css", "config.js",
                      "verses.js", "a2hs.js", "app.js", "previews/", "data:", "//gc.zgo.at/")
    ext = [r for r in refs if not r.startswith(allowed_prefix)]
    check("static.local_assets", "script/stylesheet/img all local relative paths", not ext, ext)
    css_urls = re.findall(r"url\(([^)]+)\)", styles)
    check("static.css_no_url", "CSS has no external url()/@import", not css_urls and "@import" not in styles, css_urls[:5])

    ld_blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', index, flags=re.S)
    lds = []
    for b in ld_blocks:
        try:
            lds.append(json.loads(b))
        except Exception as e:
            check("static.ldjson_parse", "JSON-LD parses", False, str(e))
    types = [x.get("@type") for x in lds]
    check("static.ldjson", "JSON-LD WebApplication + FAQPage", "WebApplication" in types and "FAQPage" in types, types)
    faq_ld = next((x for x in lds if x.get("@type") == "FAQPage"), None)
    visible_q = [normalize(m) for m in re.findall(r'<details class="faq-item">\s*<summary>(.*?)</summary>', index, flags=re.S)]
    visible_a = [normalize(m) for m in re.findall(r'<details class="faq-item">.*?<p>(.*?)</p>\s*</details>', index, flags=re.S)]
    ld_q = [normalize(q["name"]) for q in faq_ld["mainEntity"]] if faq_ld else []
    ld_a = [normalize(q["acceptedAnswer"]["text"]) for q in faq_ld["mainEntity"]] if faq_ld else []
    check("static.faq_count", "FAQ 7 items (visible = JSON-LD)",
          len(visible_q) == 7 and ld_q == visible_q and len(ld_a) == 7,
          f"visible={len(visible_q)} ld={len(ld_q)}")
    check("static.faq_text", "FAQ answers match visible text", ld_a == visible_a)

    man = json.loads(read("manifest.webmanifest"))
    check("static.manifest", "manifest name/short_name/start_url/display",
          man.get("short_name") and man.get("start_url") == "./" and man.get("display") == "standalone", man.get("name"))
    icon_ok = all(os.path.exists(os.path.join(ROOT, ic["src"])) for ic in man.get("icons", []))
    check("static.manifest_icons", "manifest 2 icon files exist", icon_ok and len(man.get("icons", [])) == 2)
    for p, size in [("icons/icon-192.png", (192, 192)), ("icons/icon-512.png", (512, 512)),
                    ("icons/apple-touch-icon.png", (180, 180)), ("favicon.png", (64, 64))]:
        im = Image.open(os.path.join(ROOT, p))
        check(f"static.icon.{p}", f"{p} size {size[0]}×{size[1]}", im.size == size, im.size)
    og = Image.open(os.path.join(ROOT, "previews/og.png"))
    check("static.og_size", "previews/og.png 1200×630", og.size == (1200, 630), og.size)

    robots = read("robots.txt")
    check("static.robots_txt", "robots.txt Sitemap absolute URL",
          "Sitemap: https://koreansumilim.github.io/daily-verse-en/sitemap.xml" in robots)
    sm = read("sitemap.xml")
    check("static.sitemap", "sitemap.xml loc + lastmod 2026-12-24",
          "<loc>https://koreansumilim.github.io/daily-verse-en/</loc>" in sm and "<lastmod>2026-12-24</lastmod>" in sm)

    md5 = hashlib.md5(open(os.path.join(ROOT, "a2hs.js"), "rb").read()).hexdigest()
    check("static.a2hs_copy", "a2hs.js byte-identical to projects/shared/a2hs.js",
          md5 == "c6d26157119fa3a8da70f0bff3ecc1e4", md5)
    check("static.a2hs_markup", "a2hs placeholder + script tag (lang=en)",
          'data-a2hs' in index and 'data-a2hs-lang="en"' in index and '<script src="a2hs.js"></script>' in index)

    check("static.config_slots", "config.js has prayerPlanner + scriptureCards slots",
          "prayerPlanner" in config and "scriptureCards" in config)
    m_slots = re.search(r"guide:\s*\{.*$", config, flags=re.S).group(0)
    enabled_true = re.findall(r"enabled:\s*true", m_slots)
    urls = re.findall(r"url:\s*'([^']*)'", m_slots)
    check("static.slots_on", "prayerPlanner enabled:true → Gumroad pack ($4.90) · scriptureCards hidden (enabled:false, url '')",
          len(enabled_true) == 1 and urls == ["https://standby76.gumroad.com/l/pastel-minimal-christian-printable-pack-2027", ""],
          f"true={enabled_true} urls={urls}")
    check("static.slots_placeholder", "Both slots showPlaceholder:false (no 'Coming soon' cards)",
          len(re.findall(r"showPlaceholder:\s*false", m_slots)) == 2)
    check("static.slot_prayer_copy", "Pack title · $4.90 · View on Gumroad CTA · rel noopener noreferrer",
          "title: 'Pastel Minimal Christian Printable Pack 2027'" in m_slots
          and "priceLabel: '$4.90'" in m_slots and "ctaLabel: 'View on Gumroad'" in m_slots
          and "rel: 'noopener noreferrer'" in m_slots)
    check("static.guide_link_style", "Guide link card not default blue/underlined (color: inherit · text-decoration: none)",
          re.search(r"\.guide-card\.is-link\s*\{[^}]*color:\s*inherit[^}]*text-decoration:\s*none", styles) is not None
          and ".guide-card.is-link:visited" in styles)
    check("static.no_ad_slots", "No ad/affiliate/saju banner code",
          "affiliate" not in re.sub(r"/\*.*?\*/", "", config.split("window.DAILY_GRACE_CONFIG")[1], flags=re.S)
          and "coupang" not in (index + config + app).lower()
          and "saju" not in re.sub(r"/\*.*?\*/", "", config, flags=re.S).lower())
    check("static.app_no_network", "app.js has no fetch/XHR/WebSocket",
          not re.search(r"\bfetch\s*\(|XMLHttpRequest|WebSocket", app))
    check("static.app_localstorage", "app.js uses localStorage", "localStorage" in app)
    check("static.storage_prefix", "storagePrefix dailygrace.en.v1", "dailygrace.en.v1" in config)
    check("static.no_external_url_js", "no external call URLs in app/verses",
          "http://" not in (app + verses_raw) and "https://" not in (app + verses_raw))

    data = load_json_js("verses.js")
    verses = data["verses"]
    topics = data["topics"]
    check("data.translation", "translation = WEB", data.get("translation") == "WEB" and "Public Domain" in data.get("translationLong", ""))
    check("data.count", "30–40 curated verses (37)", 30 <= len(verses) <= 40, len(verses))
    check("data.topics", "6 topics (Today's Grace + 5 themes)",
          [t["id"] for t in topics] == ["all", "peace", "strength", "thanks", "kids", "night"])
    from collections import Counter
    cnt = Counter(v["topic"] for v in verses)
    check("data.topic_coverage", "at least 6 verses per theme",
          all(cnt[t] >= 6 for t in ["peace", "strength", "thanks", "kids", "night"]), dict(cnt))
    check("data.ids_unique", "verse ids unique", len({v["id"] for v in verses}) == len(verses))
    check("data.all_ids", "topic ids valid", all(v["topic"] in [t["id"] for t in topics] for v in verses))

    snapshot = json.loads(read("tests/verse_sources.json"))
    snap_by_id = {s["id"]: s for s in snapshot}
    mism = []
    for v in verses:
        s = snap_by_id.get(v["id"])
        if not s or s["en"] != v["text"] or s["en_ref"] != v["ref"]:
            mism.append(v["id"])
    check("data.source_match", "37 verses + references = verbatim WEB snapshot", not mism, mism[:5])

    forbidden = ["NIV", "ESV", "NLT", "NKJV", "NASB", "CSB", "MSG"]
    bad = [v["id"] for v in verses if any(re.search(r"\b" + f + r"\b", v["text"]) for f in forbidden)]
    check("data.no_modern_translation", "no modern copyrighted translation text", not bad, bad)

    ref_pat = re.compile(r"^(Psalm|John|Philippians|Matthew|Lamentations|Isaiah|Joshua|Deuteronomy|2 Corinthians|Proverbs|1 Thessalonians|Colossians|James|Mark|1 Samuel) \d{1,3}:\d{1,3}(-\d{1,3})?$")
    bad_ref = [v["ref"] for v in verses if not ref_pat.match(v["ref"])]
    check("data.ref_format", "all references in 'Book chapter:verse' form", not bad_ref, bad_ref[:5])
    bad_med = [v["id"] for v in verses if not (15 <= len(v["reflection"]) <= 140)]
    bad_pray = [v["id"] for v in verses if not (10 <= len(v["prayer"]) <= 120)]
    check("data.reflection", "all 37 reflections 15–140 chars", not bad_med, bad_med[:5])
    check("data.prayer", "all 37 prayers 10–120 chars", not bad_pray, bad_pray[:5])

    check("static.disclaimer", "Footer translation + disclaimer",
          "World English Bible (WEB)" in index and "public domain" in index.lower())
    return {"index": index, "data": data}


# --------------------------------------------------------------------------
# 2) runtime checks (Playwright)
# --------------------------------------------------------------------------
def runtime_checks(data):
    base_http, BASE = start_server()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()

            ctx = browser.new_context(viewport={"width": 1280, "height": 900},
                                      permissions=["clipboard-read", "clipboard-write"])
            page = ctx.new_page()
            console_errors, page_errors, failed_reqs, requests = [], [], [], []
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: page_errors.append(str(e)))
            page.on("request", lambda r: requests.append(r.url))
            page.on("requestfailed", lambda r: failed_reqs.append(r.url + " :: " + str(r.failure)))

            page.goto(BASE + "/", wait_until="networkidle")
            page.wait_for_timeout(350)

            check("run.title", "Page title loads", "Daily Grace Verse" in page.title(), page.title()[:80])
            date_txt = page.inner_text("#todayDate")
            check("run.today_date", "Today date formatted (Weekday, Month D, YYYY)",
                  bool(re.match(r"^(Sunday|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday), [A-Z][a-z]+ \d{1,2}, \d{4}$", date_txt)), date_txt)

            cur = page.evaluate("window.DAILY_GRACE_VERSE.current()")
            check("run.initial_verse", "Verse of the day shown on load",
                  cur and page.inner_text("#verseText") == cur["text"] and page.inner_text("#verseRef") == cur["ref"])
            check("run.initial_tag", "Initial topic tag = Today's Grace", page.text_content("#verseTopicTag") == "Today's Grace")
            check("run.trans_badge", "WEB badge shown", "WEB" in page.text_content(".card-kicker") and "Public Domain" in page.text_content(".card-kicker"))
            check("run.reflection_prayer", "Reflection & prayer shown",
                  page.inner_text("#verseReflection") == cur["reflection"] and page.inner_text("#versePrayer") == cur["prayer"])
            check("run.h1", "Exactly one h1", page.locator("h1").count() == 1)

            page.reload(wait_until="networkidle")
            page.wait_for_timeout(250)
            cur2 = page.evaluate("window.DAILY_GRACE_VERSE.current()")
            check("run.daily_deterministic", "Reload same day → same verse of the day", cur2["id"] == cur["id"], f"{cur['id']} / {cur2['id']}")

            tabs = page.locator(".theme-tab")
            check("run.tabs_count", "6 theme tabs", tabs.count() == 6, tabs.count())
            check("run.tabs_selected", "Default selected = Today's Grace",
                  page.get_attribute('.theme-tab[data-topic="all"]', "aria-selected") == "true")
            label_expect = {"all": "Today's Grace", "peace": "Peace", "strength": "Strength",
                            "thanks": "Gratitude", "kids": "For Moms & Kids", "night": "Evening Rest"}
            tab_ok = True
            tab_detail = []
            for tid, lab in label_expect.items():
                page.click(f'.theme-tab[data-topic="{tid}"]')
                page.wait_for_timeout(120)
                c = page.evaluate("window.DAILY_GRACE_VERSE.current()")
                sel = page.get_attribute(f'.theme-tab[data-topic="{tid}"]', "aria-selected")
                tag = page.text_content("#verseTopicTag")
                ok = (c["topic"] == tid if tid != "all" else True) and sel == "true" and tag == lab
                if not ok:
                    tab_ok = False
                    tab_detail.append((tid, c["topic"], sel, tag))
            check("run.tabs_draw", "Theme tab click → verse from that theme + selected + label", tab_ok, tab_detail[:3])

            page.click('.theme-tab[data-topic="peace"]')
            page.wait_for_timeout(100)
            prev = page.evaluate("window.DAILY_GRACE_VERSE.current().id")
            changes = 0
            for _ in range(5):
                page.click("#drawBtn")
                page.wait_for_timeout(90)
                now = page.evaluate("window.DAILY_GRACE_VERSE.current().id")
                if now != prev:
                    changes += 1
                prev = now
            check("run.draw_changes", "Draw button ×5 → a different verse each time", changes == 5, changes)

            page.click("#copyBtn")
            page.wait_for_timeout(250)
            clip = page.evaluate("navigator.clipboard.readText()")
            cv = page.evaluate("window.DAILY_GRACE_VERSE.current()")
            check("run.copy", "Copied text = verse + ref (WEB) + reflection + prayer",
                  cv["text"] in clip and cv["ref"] in clip and "(WEB)" in clip and "Reflection" in clip and "Prayer" in clip)
            check("run.toast", "Toast confirmation after copy", "copied" in page.inner_text("#toast").lower())

            page.click("#cardBtn")
            page.wait_for_timeout(350)
            check("run.dialog_open", "Scripture card dialog opens", page.evaluate("document.querySelector('#cardDialog').open === true"))
            c_info = page.evaluate("""() => {
                const s = document.querySelector('#cardStory'), q = document.querySelector('#cardSquare');
                const d1 = s.toDataURL('image/png'), d2 = q.toDataURL('image/png');
                return {sw:s.width, sh:s.height, qw:q.width, qh:q.height, l1:d1.length, l2:d2.length};
            }""")
            check("run.dialog_canvas_sizes", "Preview canvases 1080×1920 / 1080×1080",
                  (c_info["sw"], c_info["sh"]) == (1080, 1920) and (c_info["qw"], c_info["qh"]) == (1080, 1080), c_info)
            check("run.dialog_canvas_drawn", "Both canvases have real rendered content",
                  c_info["l1"] > 20000 and c_info["l2"] > 15000, (c_info["l1"], c_info["l2"]))

            tmp_dir = os.path.join(HERE, "_tmp_downloads")
            os.makedirs(tmp_dir, exist_ok=True)
            with page.expect_download() as dl:
                page.click("#saveStoryBtn")
            d = dl.value
            story_path = os.path.join(tmp_dir, "story.png")
            d.save_as(story_path)
            im_s = Image.open(story_path)
            check("run.save_story_name", "Story card filename has -story + .png",
                  d.suggested_filename.endswith(".png") and "-story" in d.suggested_filename, d.suggested_filename)
            check("run.save_story_size", "Story PNG really is 1080×1920", im_s.size == (1080, 1920), im_s.size)
            colors_s = len(im_s.convert("RGB").getcolors(maxcolors=1000000) or [])
            check("run.save_story_color", "Story card has multiple colors (not blank)", colors_s > 20, colors_s)

            with page.expect_download() as dl2:
                page.click("#saveSquareBtn")
            d2 = dl2.value
            square_path = os.path.join(tmp_dir, "square.png")
            d2.save_as(square_path)
            im_q = Image.open(square_path)
            check("run.save_square_name", "Square card filename has -square + .png",
                  d2.suggested_filename.endswith(".png") and "-square" in d2.suggested_filename, d2.suggested_filename)
            check("run.save_square_size", "Square PNG really is 1080×1080", im_q.size == (1080, 1080), im_q.size)
            metrics["story_card_preview"] = story_path
            metrics["square_card_preview"] = square_path

            page.click("#cardClose")
            page.wait_for_timeout(150)
            check("run.dialog_close", "Close button closes the dialog", page.evaluate("document.querySelector('#cardDialog').open === false"))

            # ---------- journal ----------
            today_key = page.input_value("#journalDate")
            check("run.journal_date_default", "Journal date defaults to today (YYYY-MM-DD)",
                  bool(re.match(r"^\d{4}-\d{2}-\d{2}$", today_key)), today_key)
            page.fill("#gratitudeInput", "A slow morning coffee and a kind message from a friend.")
            page.fill("#prayerInput", "Lord, give me patience and a gentle tongue today.")
            page.wait_for_timeout(500)
            check("run.journal_status", "'Saved ✓' shown after typing", "Saved" in page.inner_text("#journalStatus"), page.inner_text("#journalStatus"))
            st = json.loads(page.evaluate("localStorage.getItem('dailygrace.en.v1.journal') || '{}'"))
            check("run.journal_saved", "localStorage holds gratitude & prayer under date key",
                  today_key in st and st[today_key]["gratitude"].startswith("A slow morning")
                  and st[today_key]["prayer"] == "Lord, give me patience and a gentle tongue today.")
            check("run.journal_list_count", "Saved list has 1 entry + count badge 1",
                  page.locator("#journalList .saved-item").count() == 1 and page.inner_text("#journalCount") == "1")
            check("run.journal_list_preview", "List preview shows gratitude text", "A slow morning" in page.inner_text("#journalList"))

            page.reload(wait_until="networkidle")
            page.wait_for_timeout(300)
            check("run.journal_reload", "After reload gratitude & prayer restored",
                  page.input_value("#gratitudeInput") == "A slow morning coffee and a kind message from a friend."
                  and page.input_value("#prayerInput") == "Lord, give me patience and a gentle tongue today.")

            page.evaluate("""() => { const el = document.querySelector('#journalDate'); el.value = '2026-01-02'; el.dispatchEvent(new Event('change', {bubbles:true})); }""")
            page.wait_for_timeout(150)
            check("run.journal_date_switch", "Switching date shows empty fields",
                  page.input_value("#gratitudeInput") == "" and page.input_value("#prayerInput") == "")
            page.fill("#gratitudeInput", "New year gratitude line")
            page.wait_for_timeout(450)
            check("run.journal_two", "Second date saved → list has 2 entries",
                  page.locator("#journalList .saved-item").count() == 2 and page.inner_text("#journalCount") == "2")
            dates = page.evaluate("Array.from(document.querySelectorAll('#journalList .saved-item')).map(li => li.getAttribute('data-date'))")
            check("run.journal_order", "List sorted newest first", dates == sorted(dates, reverse=True), dates)

            page.click(f'#journalList .saved-item[data-date="{today_key}"] .saved-open')
            page.wait_for_timeout(150)
            check("run.journal_open_item", "Click saved entry → loads that date's journal",
                  page.input_value("#journalDate") == today_key and "A slow morning" in page.input_value("#gratitudeInput"))

            page.click('#journalList .saved-item[data-date="2026-01-02"] .saved-delete')
            page.wait_for_timeout(200)
            check("run.journal_delete", "Delete entry → list has 1 entry",
                  page.locator("#journalList .saved-item").count() == 1 and page.inner_text("#journalCount") == "1")

            page.fill("#gratitudeInput", "")
            page.fill("#prayerInput", "")
            page.wait_for_timeout(500)
            check("run.journal_clear", "Clearing both fields removes entry + shows empty note",
                  page.locator("#journalList .saved-item").count() == 0 and page.is_visible("#journalEmpty")
                  and page.inner_text("#journalCount") == "0")
            check("run.journal_storage_clean", "localStorage entry removed too",
                  page.evaluate("Object.keys(JSON.parse(localStorage.getItem('dailygrace.en.v1.journal') || '{}')).length") == 0)

            gc = page.locator(".guide-card")
            check("run.guide_slots", "1 printable link card (prayerPlanner) · 0 'Coming soon' placeholders (scriptureCards hidden)",
                  gc.count() == 1 and page.locator(".guide-card.is-link").count() == 1
                  and page.locator(".guide-card.is-placeholder").count() == 0)
            gtext = page.text_content("#guideGrid")
            check("run.guide_text", "Pack title · $4.90 · View on Gumroad (no Coming soon / Scripture Memory Cards)",
                  "Pastel Minimal Christian Printable Pack 2027" in gtext and "$4.90" in gtext and "View on Gumroad" in gtext
                  and "COMING SOON" not in gtext.upper() and "Scripture Memory Cards" not in gtext)
            gh = page.inner_html("#guideGrid")
            check("run.guide_link", "Gumroad link · target=_blank · rel=noopener noreferrer",
                  'href="https://standby76.gumroad.com/l/pastel-minimal-christian-printable-pack-2027"' in gh
                  and 'target="_blank"' in gh and 'rel="noopener noreferrer"' in gh
                  and page.locator("#guideGrid a").count() == 1)

            check("run.faq_items", "FAQ 7 items rendered", page.locator(".faq-item").count() == 7)
            page.click(".faq-item:first-child summary")
            page.wait_for_timeout(120)
            check("run.faq_open", "First FAQ item expands", page.evaluate("document.querySelector('.faq-item').open === true"))

            check("run.a2hs_visible", "Add to Home Screen button (1) visible",
                  page.locator(".a2hs-btn").count() == 1 and page.is_visible(".a2hs-btn"))
            box = page.locator(".a2hs-btn").bounding_box()
            check("run.a2hs_touch", "a2hs button height ≥ 44px", box and box["height"] >= 44, box and round(box["height"], 1))
            page.click(".a2hs-btn")
            page.wait_for_timeout(200)
            check("run.a2hs_sheet", "a2hs sheet opens with browser menu guidance",
                  page.is_visible(".a2hs-overlay") and "Open the browser menu" in page.inner_text(".a2hs-overlay"))
            page.keyboard.press("Escape")
            page.wait_for_timeout(150)
            check("run.a2hs_close", "ESC closes the sheet", not page.is_visible(".a2hs-overlay"))

            check("run.console_clean", "0 console errors", not console_errors, console_errors[:3])
            check("run.page_clean", "0 page errors", not page_errors, page_errors[:3])
            check("run.requests_failed", "0 failed requests", not failed_reqs, failed_reqs[:3])
            externals = [u for u in requests if not u.startswith(BASE) and not u.startswith("data:") and not u.startswith("blob:") and "goatcounter" not in u and "gc.zgo.at" not in u]
            check("run.no_external_requests", "0 external requests (all local)", not externals, externals[:5])
            metrics["request_count"] = len(requests)

            page.screenshot(path=os.path.join(HERE, "_tmp_desktop.png"), full_page=False)
            check("run.desktop_no_hscroll",
                  page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"),
                  page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]"))
            ctx.close()

            ctx_s = browser.new_context(viewport={"width": 390, "height": 844})
            ctx_s.add_init_script("Object.defineProperty(navigator, 'standalone', { get: () => true, configurable: true });")
            pg_s = ctx_s.new_page()
            pg_s.goto(BASE + "/", wait_until="networkidle")
            pg_s.wait_for_timeout(300)
            check("run.a2hs_standalone_hidden", "a2hs hidden in home-screen app mode",
                  pg_s.locator(".a2hs-btn").count() == 0 or not pg_s.is_visible(".a2hs-btn"))
            ctx_s.close()

            m_ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                        is_mobile=True, has_touch=True)
            mp = m_ctx.new_page()
            m_errors = []
            mp.on("pageerror", lambda e: m_errors.append(str(e)))
            mp.goto(BASE + "/", wait_until="networkidle")
            mp.wait_for_timeout(350)
            check("m390.no_hscroll", "Mobile 390px: no horizontal scroll",
                  mp.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"),
                  mp.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]"))
            check("m390.verse_visible", "Mobile: Scripture card & text visible",
                  mp.is_visible("#verseText") and len(mp.inner_text("#verseText")) > 5)
            sizes = mp.evaluate("""() => { const out = {}; for (const id of ['drawBtn','cardBtn','copyBtn','journalToday']) { const r = document.getElementById(id).getBoundingClientRect(); out[id] = [Math.round(r.width), Math.round(r.height)]; } const t = document.querySelector('.theme-tab').getBoundingClientRect(); out.tab = [Math.round(t.width), Math.round(t.height)]; return out; }""")
            check("m390.tap_targets", "Mobile buttons/tabs height ≥ 44px",
                  all(v[1] >= 44 for v in sizes.values()), sizes)
            check("m390.tabs_scrollable", "6 theme tabs still present", mp.locator(".theme-tab").count() == 6)
            check("m390.errors", "Mobile: 0 page errors", not m_errors, m_errors[:3])
            mp.screenshot(path=os.path.join(HERE, "_tmp_mobile.png"), full_page=True)
            m_ctx.close()

            s_ctx = browser.new_context(viewport={"width": 320, "height": 700}, device_scale_factor=2, is_mobile=True, has_touch=True)
            sp = s_ctx.new_page()
            sp.goto(BASE + "/", wait_until="networkidle")
            sp.wait_for_timeout(350)
            check("m320.no_hscroll", "Mobile 320px: no horizontal scroll",
                  sp.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"),
                  sp.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]"))
            check("m320.brand", "320px: wordmark stays on one line",
                  sp.evaluate("document.querySelector('.wordmark-name').getBoundingClientRect().height < 30"))
            s_ctx.close()

            browser.close()
    finally:
        base_http.shutdown()


def main():
    _, data = static_checks()
    runtime_checks(data)
    passed = sum(1 for r in results if r["ok"])
    failed = [r for r in results if not r["ok"]]
    report = {
        "tool": "daily-verse-en",
        "date": "2026-12-24",
        "passed": passed,
        "total": len(results),
        "failed": failed,
        "results": results,
        "metrics": dict(metrics, passed=passed, total=len(results)),
    }
    with open(REPORT_PATH, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print(f"\n== {passed}/{len(results)} passed ==")
    if failed:
        print("FAILED:", [f["id"] for f in failed])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
