# -*- coding: utf-8 -*-
"""Збирає статичний сайт у ../site. Запуск: python3 build.py
Домен змінюється в content.py (DOMAIN) — усі canonical/hreflang/sitemap/OG оновляться автоматично."""
import json, os, shutil, html, subprocess, sys, hashlib, base64
from pathlib import Path
from PIL import Image
from content import *

ROOT = Path(__file__).resolve().parent
SITE = ROOT.parent / "site"
SRC = ROOT / "source-images"
TODAY = "2026-11-05"
e = html.escape

# ---------- Google Tag Manager (аналітика) ----------
# Змінити контейнер: лише GTM_ID. Хеш для CSP (_headers) рахується автоматично.
GTM_ID = "GTM-5RLM4C67"
GTM_JS = ("(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
          "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
          "j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})"
          "(window,document,'script','dataLayer','%s');" % GTM_ID)
GTM_HEAD = "<!-- Google Tag Manager -->\n<script>" + GTM_JS + "</script>\n<!-- End Google Tag Manager -->"
GTM_BODY = ('<!-- Google Tag Manager (noscript) -->\n<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=%s" '
            'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>\n<!-- End Google Tag Manager (noscript) -->' % GTM_ID)
GTM_HASH = "sha256-" + base64.b64encode(hashlib.sha256(GTM_JS.encode()).digest()).decode()
SIZES = {}

# ---------- зображення ----------
def webp(src, dst, width=None, q=80):
    im = Image.open(SRC / src).convert("RGB")
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(SITE / "img" / dst, "WEBP", quality=q, method=6)
    return im.size

def build_images():
    (SITE / "img").mkdir(parents=True, exist_ok=True)
    webp("bg.jpg", "bg-sage-leaves.webp", q=70)
    webp("hero.jpg", "online-english-romanian-tutor-desk.webp", 1100, 80)
    webp("hero.jpg", "online-english-romanian-tutor-desk-640.webp", 640, 78)
    webp("portrait.jpg", "kateryna-parkhomenko-english-romanian-tutor.webp", 840, 70)
    webp("portrait.jpg", "kateryna-parkhomenko-english-romanian-tutor-640.webp", 600, 70)
    for f, n in (("sl1.jpg", "english-for-everyone-coursebooks-tulips.webp"), ("sl2.jpg", "open-book-and-cup-morning-sun.webp"), ("sl3.jpg", "open-book-flower-bouquet-city-view.webp")):
        SIZES[n] = webp(f, n, 720, 78)
    shutil.copy(SRC / "cursor.png", SITE / "img" / "cursor.png")
    # 1200x630 для соцмереж (кадр із головного зображення)
    im = Image.open(SRC / "hero.jpg").convert("RGB")
    h = round(im.width * 630 / 1200)
    top = 330
    im.crop((0, top, im.width, top + h)).resize((1200, 630), Image.LANCZOS).save(SITE / "img" / "og-image.jpg", "JPEG", quality=84, optimize=True, progressive=True)

# ---------- іконки ----------
FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#5d7a5a"/>'
           '<text x="32" y="45" text-anchor="middle" font-family="Georgia,\'Times New Roman\',serif" font-size="38" font-weight="700" fill="#f4ecd3">K</text></svg>')

def build_icons():
    (SITE / "favicon.svg").write_text(FAVICON, encoding="utf8")
    page = ROOT / "_icon.html"
    for size, name in ((180, "apple-touch-icon.png"), (192, "icon-192.png"), (512, "icon-512.png")):
        page.write_text(f'<body style="margin:0">{FAVICON.replace("viewBox", f"width=%d height=%d viewBox" % (size, size))}</body>', encoding="utf8")
        subprocess.run([sys.executable, "-c",
            "from playwright.sync_api import sync_playwright as p\n"
            "with p() as x:\n b=x.chromium.launch();pg=b.new_page(viewport={'width':%d,'height':%d});pg.goto('file://%s');pg.screenshot(path='%s');b.close()" % (size, size, page, SITE / name)], check=True)
    page.unlink()

# ---------- спільні шматки ----------
def url(lang=None):
    return f"{DOMAIN}/{lang}/" if lang else f"{DOMAIN}/"

def hreflangs():
    out = [f'<link rel="alternate" hreflang="{l}" href="{url(l)}">' for l in LANG_ORDER]
    out.append(f'<link rel="alternate" hreflang="x-default" href="{url()}">')
    return "\n".join(out)

def head_common(title, desc, canonical, locale, alts, og_alt):
    return f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{GTM_HEAD}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#f4ecd3">
<link rel="canonical" href="{canonical}">
{hreflangs()}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kateryna Parkhomenko">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{locale}">
{alts}
<meta property="og:image" content="{DOMAIN}/img/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(og_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{DOMAIN}/img/og-image.jpg">
<meta name="twitter:image:alt" content="{e(og_alt)}">
<link rel="stylesheet" href="/assets/style.css">'''

def og_alternates(cur):
    return "\n".join(f'<meta property="og:locale:alternate" content="{C[l]["og"]}">' for l in LANG_ORDER if l != cur)

SVG = dict(
 phone='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.6 10.8a15 15 0 006.6 6.6l2.2-2.2a1 1 0 011-.25 11 11 0 003.5.56 1 1 0 011 1V20a1 1 0 01-1 1A17 17 0 013 4a1 1 0 011-1h3.5a1 1 0 011 1c0 1.2.2 2.4.56 3.5a1 1 0 01-.25 1z"/></svg>',
 tg='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.5 4.5L2.9 11.7c-.9.4-.9 1 0 1.3l4.7 1.5 1.8 5.6c.2.6.4.8.9.8s.7-.2 1-.5l2.4-2.3 4.8 3.5c.9.5 1.5.2 1.7-.8L22.9 5.9c.3-1.3-.5-1.9-1.4-1.4zM8.6 13.8l9.3-5.9c.4-.3.8-.1.5.2l-7.7 7-.3 3.3-1.8-4.6z"/></svg>',
 ig='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1" fill="currentColor" stroke="none"/></svg>',
 mail='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M4 7.5l8 6 8-6"/></svg>',
)

def lang_switch(cur):
    items = ""
    for l in LANG_ORDER:
        c = C[l]
        ac = ' aria-current="true"' if l == cur else ""
        items += f'<li><a href="/{l}/" hreflang="{l}" lang="{l}"{ac}>{c["code"]} · {c["label"]}</a></li>'
    c = C[cur]
    return (f'<details class="lang" id="lang"><summary aria-label="{e(c["switch"])}: {c["label"]}">{c["code"]} ▾</summary>'
            f'<ul class="lmenu">{items}</ul></details>')

def schema(cur):
    c = C[cur]; s = c["schema"]; u = url(cur)
    person = {
        "@context": "https://schema.org", "@type": "Person", "@id": f"{DOMAIN}/#kateryna",
        "name": c["name"],
        "alternateName": ["Катерина Пархоменко", "Пархоменко Катерина", "Kateryna Parkhomenko", "Kateryna Parhomenko", "Ekaterina Parhomenko", "Ecaterina Parhomenko"],
        "jobTitle": s["job"], "description": c["desc"], "url": u,
        "image": f"{DOMAIN}/img/kateryna-parkhomenko-english-romanian-tutor.webp",
        "telephone": PHONE_TEL, "email": EMAIL,
        "knowsLanguage": ["uk", "ru", "ro", "en"], "knowsAbout": s["about"],
        "sameAs": [TELEGRAM, INSTAGRAM],
    }
    service = {
        "@context": "https://schema.org", "@type": "Service", "name": s["service"], "serviceType": s["stype"],
        "description": c["desc"], "inLanguage": cur, "provider": {"@id": f"{DOMAIN}/#kateryna"},
        "availableChannel": {"@type": "ServiceChannel", "serviceUrl": u},
        "offers": [
            {"@type": "Offer", "name": c["prices"]["trial_name"], "price": "0", "priceCurrency": c["prices"]["cur_code"]},
            {"@type": "Offer", "name": c["prices"]["reg_name"], "price": c["prices"]["reg_amt"], "priceCurrency": c["prices"]["cur_code"]},
        ],
    }
    return "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, separators=(",", ":"))}</script>' for x in (person, service))

def contact_cards(c):
    k = c["contacts"]
    return f'''<a class="ct" href="tel:{PHONE_TEL}"><span class="ic">{SVG["phone"]}</span><span><small>{e(k["phone"])}</small>{PHONE_VIEW}</span></a>
  <a class="ct" href="{TELEGRAM}" target="_blank" rel="noopener noreferrer"><span class="ic">{SVG["tg"]}</span><span><small>Telegram</small>@ParhomenkoKate</span></a>
  <a class="ct" href="{INSTAGRAM}" target="_blank" rel="noopener noreferrer"><span class="ic">{SVG["ig"]}</span><span><small>Instagram</small>@parhomenkokateryna</span></a>
  <a class="ct" href="mailto:{EMAIL}"><span class="ic">{SVG["mail"]}</span><span><small>{e(k["email"])}</small>{EMAIL}</span></a>'''

def footer(c):
    a = c["aria"]
    return f'''<footer><div class="wrap ft"><div><b>{e(c["brand"])}</b><a class="fm" href="mailto:{EMAIL}">{EMAIL}</a><small>{e(c["footer"])}</small><small class="made"><a href="https://t.me/SiteSwSi" target="_blank" rel="noopener noreferrer">Made by SiteSwSi</a></small></div>
<div class="soc"><a class="ic" href="tel:{PHONE_TEL}" aria-label="{e(a["phone"])}">{SVG["phone"]}</a><a class="ic" href="{TELEGRAM}" target="_blank" rel="noopener noreferrer" aria-label="{a["telegram"]}">{SVG["tg"]}</a><a class="ic" href="{INSTAGRAM}" target="_blank" rel="noopener noreferrer" aria-label="{a["instagram"]}">{SVG["ig"]}</a><a class="ic" href="mailto:{EMAIL}" aria-label="{e(a["email"])}">{SVG["mail"]}</a></div></div></footer>'''

# ---------- сторінка мови ----------
def page(cur):
    c = C[cur]; a = c["aria"]; ab = c["about"]; pr = c["prices"]; fw = c["forwho"]; g = c["get"]; rv = c["reviews"]; m = c["modal"]
    ids = ["about", "prices", "for", "reviews", "contacts"]
    nav = "".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in zip(ids, c["nav"]))
    drawer = "".join(f'<a href="#{i}">{e(t)}</a>' for i, t in zip(ids, c["nav"]))
    ticks = "".join(f"<li>{e(t)}</li>" for t in c["ticks"])
    dots = "".join(f"<li>{e(t)}</li>" for t in ab["dots"])
    def price(card, big, pid="", btn_extra=""):
        checks = "".join(f"<li>{e(t)}</li>" for t in card["checks"])
        return (f'<div class="pc"{pid}><h3>{e(card["h3"])}</h3><div class="pr">{big} <small>{pr["cur"]}</small></div><p>{e(card["p"])}</p>'
                f'<ul class="checks">{checks}</ul><a class="btn book" href="{TELEGRAM}" target="_blank" rel="noopener noreferrer">{e(card["btn"])}</a></div>')
    cards = "".join(f'<div><b aria-hidden="true">{l}</b><h3>{e(h)}</h3><p>{e(p)}</p></div>' for l, h, p in fw["cards"])
    gets = "".join(f"<li>{e(t)}</li>" for t in g["items"])
    revs = "".join(f'<div class="rev"><q>{e(q)}</q><cite><b>{e(n)}</b> <span class="svc">· {e(s)}</span></cite></div>' for q, n, s in rv["items"])
    note = f'<p class="rvnote">{e(rv["note"])}</p>' if rv["note"] else ""
    sl = [("english-for-everyone-coursebooks-tulips.webp", " on"), ("open-book-and-cup-morning-sun.webp", ""), ("open-book-flower-bouquet-city-view.webp", "")]
    slides = "".join(f'<img class="s{on}" src="/img/{f}" alt="{e(alt)}" width="{SIZES[f][0]}" height="{SIZES[f][1]}" loading="lazy" decoding="async">'
                     for (f, on), alt in zip(sl, g["alts"]))
    mail_subj = __import__("urllib.parse", fromlist=["quote"]).quote(m["subject"])
    return f'''<!doctype html>
<html lang="{c["html"]}">
<head>
{head_common(c["title"], c["desc"], url(cur), c["og"], og_alternates(cur), c["og_alt"])}
{schema(cur)}
</head>
<body>
{GTM_BODY}
<div id="bg" aria-hidden="true"></div>
<a class="skip" href="#top">{e(c["skip"])}</a>
<header><div class="wrap">
 <div class="brandbox"><a class="logo" href="/{cur}/">{e(c["brand"])}</a><small class="role">{e(c["role"])}</small><small class="slogan">{e(c["slogan"])}</small></div>
 <nav aria-label="{e(c["nav_label"])}"><ul>{nav}</ul></nav>
 <div class="hd-r">{lang_switch(cur)}
 <button class="burger" id="b" type="button" aria-label="{e(a["burger"])}" aria-expanded="false" aria-controls="d"><i></i><i></i></button></div>
</div></header>
<div class="drawer" id="d">{drawer}</div>
<main id="top">
<section class="hero"><div class="wrap"><div class="panel">
 <div>
  <span class="tag">{e(c["tag"])}</span>
  <h1>{e(c["h1"])}</h1>
  <p class="sub">{e(c["sub"])}</p>
  <ul class="ticks">{ticks}</ul>
  <div class="row"><a class="btn" href="#trial">{e(c["cta1"])}</a><a class="btn line" href="{TELEGRAM}" target="_blank" rel="noopener noreferrer">{e(c["cta2"])}</a></div>
 </div>
 <img class="ph" src="/img/online-english-romanian-tutor-desk.webp" srcset="/img/online-english-romanian-tutor-desk-640.webp 640w, /img/online-english-romanian-tutor-desk.webp 1100w" sizes="(max-width:900px) 90vw, 480px" alt="{e(c["hero_alt"])}" width="1100" height="1068" fetchpriority="high" decoding="async">
</div></div></section>

<section id="about"><div class="wrap"><div class="panel about">
 <div class="ph phbox"><img src="/img/kateryna-parkhomenko-english-romanian-tutor.webp" srcset="/img/kateryna-parkhomenko-english-romanian-tutor-640.webp 600w, /img/kateryna-parkhomenko-english-romanian-tutor.webp 840w" sizes="(max-width:900px) 90vw, 420px" alt="{e(ab["alt"])}" width="840" height="1120" loading="lazy" decoding="async"><span class="badge">{e(ab["badge"])}</span></div>
 <div>
  <span class="tag">{e(ab["tag"])}</span>
  <h2>{e(ab["h2"])}</h2>
  <p>{e(ab["p1"])}</p>
  <p>{e(ab["p2"])}</p>
  <ul class="dots">{dots}</ul>
 </div>
</div></div></section>

<section id="prices" class="sec"><div class="wrap"><div class="panel">
 <div class="secthead"><span class="tag">{e(pr["tag"])}</span><h2>{e(pr["h2"])}</h2>
 <p>{e(pr["p1"])}</p>
 <p class="note">{e(pr["note"])}</p></div>
 <div class="prices">
  {price(pr["trial"], "0", ' id="trial"')}
  {price(pr["reg"], pr["reg_amt"])}
 </div>
</div></div></section>

<section id="for" class="sec"><div class="wrap"><div class="panel">
 <div class="secthead"><span class="tag">{e(fw["tag"])}</span><h2>{e(fw["h2"])}</h2></div>
 <div class="abc">{cards}</div>
</div></div></section>

<section class="sec"><div class="wrap"><div class="panel get">
 <div><span class="tag">{e(g["tag"])}</span><h2>{e(g["h2"])}</h2>
  <p class="lead">{e(g["lead"])}</p>
  <ul class="gold">{gets}</ul></div>
 <div class="slides" id="sl">{slides}<div class="sd" aria-hidden="true"><i class="on"></i><i></i><i></i></div></div>
</div></div></section>

<section id="reviews" class="sec"><div class="wrap"><div class="panel">
 <div class="secthead"><span class="tag">{e(rv["tag"])}</span><h2>{e(rv["h2"])}</h2></div>
 <div class="revs">{revs}</div>
 {note}
</div></div></section>

<section id="contacts" class="sec"><div class="wrap"><div class="panel">
 <span class="tag">{e(c["contacts"]["tag"])}</span><h2>{e(c["contacts"]["h2"])}</h2>
 <p class="lead">{e(c["contacts"]["lead"])}</p>
 <div class="cts">
  {contact_cards(c)}
 </div>
</div></div></section>
</main>
{footer(c)}
<div class="modal" id="mod" role="dialog" aria-modal="true" aria-labelledby="mt"><div class="mbox"><button class="mx" id="mx" type="button" aria-label="{e(a["close"])}">×</button><h3 id="mt">{e(m["h3"])}</h3><a class="btn" href="{TELEGRAM}" target="_blank" rel="noopener noreferrer">Telegram</a><a class="btn alt" href="mailto:{EMAIL}?subject={mail_subj}">{e(m["email"])}</a></div></div>
<script src="/assets/main.js" defer></script>
</body>
</html>
'''

# ---------- корінь (вибір мови) і 404 ----------
def chooser():
    cards = "".join(f'<a class="ct" href="/{l}/" hreflang="{l}" lang="{l}">{n}<span class="d">{e(d)}</span></a>' for l, n, d in CHOOSER["cards"])
    alts = "\n".join(f'<meta property="og:locale:alternate" content="{C[l]["og"]}">' for l in LANG_ORDER)
    c = C["uk"]
    return f'''<!doctype html>
<html lang="uk">
<head>
{head_common(CHOOSER["title"], CHOOSER["desc"], url(), "uk_UA", alts, "Online English and Romanian tutor")}
{schema("uk").split(chr(10))[0]}
</head>
<body>
{GTM_BODY}
<div id="bg" aria-hidden="true"></div>
<main id="top"><section class="hero"><div class="wrap"><div class="panel choose">
 <span class="tag">Online · English · Română · Українська</span>
 <h1>Катерина Пархоменко</h1>
 <p class="sub">Репетитор з англійської та румунської мови · English and Romanian tutor · Tutor de engleză și română</p>
 <div class="cts">{cards}</div>
</div></div></section></main>
{footer(c)}
</body>
</html>
'''

def not_found():
    links = "".join(f'<a class="ct" href="/{l}/" hreflang="{l}" lang="{l}">{n}</a>' for l, n, d in CHOOSER["cards"])
    return f'''<!doctype html>
<html lang="uk">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
{GTM_HEAD}
<title>404 — Kateryna Parkhomenko</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
</head>
<body>
{GTM_BODY}
<div id="bg" aria-hidden="true"></div>
<main><section class="hero"><div class="wrap"><div class="panel choose">
 <span class="tag">404</span>
 <h1>Сторінку не знайдено</h1>
 <p class="sub">Page not found · Pagina nu a fost găsită</p>
 <div class="cts">{links}</div>
</div></div></section></main>
</body>
</html>
'''

def write(path, text):
    p = SITE / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf8")

def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    (SITE / "assets").mkdir()
    shutil.copy(ROOT / "static" / "style.css", SITE / "assets" / "style.css")
    shutil.copy(ROOT / "static" / "main.js", SITE / "assets" / "main.js")
    build_images()
    build_icons()
    for l in LANG_ORDER:
        write(f"{l}/index.html", page(l))
    write("index.html", chooser())
    write("404.html", not_found())
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
    urls = [None] + LANG_ORDER
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for u in urls:
        sm.append(f"<url><loc>{url(u)}</loc><lastmod>{TODAY}</lastmod>")
        for l in LANG_ORDER:
            sm.append(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(l)}"/>')
        sm.append(f'<xhtml:link rel="alternate" hreflang="x-default" href="{url()}"/></url>')
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm) + "\n")
    write("_redirects", "# Автовибір мови за налаштуваннями браузера лише для відвідувачів кореня сайту (боти без Accept-Language бачать сторінку вибору мови).\n"
          "/  /uk/  302!  Language=uk\n/  /ro/  302!  Language=ro\n/  /ru/  302!  Language=ru\n/  /en/  302!  Language=en\n")
    write("_headers", f"""/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Content-Security-Policy: default-src 'self'; img-src 'self' data: https://www.googletagmanager.com https://*.google-analytics.com https://*.googletagmanager.com https://*.g.doubleclick.net https://*.google.com; style-src 'self'; script-src 'self' '{GTM_HASH}' https://www.googletagmanager.com https://*.googletagmanager.com; connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com https://*.g.doubleclick.net https://*.google.com; frame-src https://www.googletagmanager.com; base-uri 'self'; form-action 'self'; frame-ancestors 'none'
/img/*
  Cache-Control: public, max-age=2592000
/assets/*
  Cache-Control: public, max-age=3600, must-revalidate
""")
    print("OK")

if __name__ == "__main__":
    main()
