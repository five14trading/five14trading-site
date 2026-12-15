#!/usr/bin/env python3
"""Builds the site's generated parts from data/products.json.

    python3 scripts/build.py

Writes:
  marketplace/index.html          the full collection with category filters
  marketplace/<id>/index.html     one page per product
  sitemap.xml
and fills the <!-- gen:NAME --> ... <!-- /gen:NAME --> markers in the hand-written pages:
  header / footer                 on every page, so the menu is the same everywhere
  featured / stores / sample      on the home page

Everything stays plain static HTML in folders, so /marketplace/ and /marketplace/<id>/ work on any host
(Vercel, GitHub Pages, or `python3 -m http.server`) with no build step there.
"""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "products.json").read_text())
SITE = "https://five14trading.co.uk"
SHOP = "marketplace"  # folder and address of the collection
CUR = DATA.get("currency", "£")
STORES = {s["id"]: s for s in DATA["stores"]}
PRODUCTS = DATA["products"]
SAMPLE = bool(DATA.get("sample"))
e = html.escape

# Hand-written pages that share the header and footer: path -> (prefix to the site root, current menu item)
PAGES = {
    "index.html": ("./", None),
    "labs/stewardbooks/index.html": ("../../", "labs"),
    "privacy/index.html": ("../", None),
    "terms/index.html": ("../", None),
    "cookies/index.html": ("../", None),
    "404.html": ("/", None),
}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def images(p):
    return p["image"] if isinstance(p["image"], list) else [p["image"]]


def alts(p):
    a = p.get("alt", "")
    imgs = images(p)
    a = a if isinstance(a, list) else [a] + [f"{p['name']}, photo {i + 2}" for i in range(len(imgs) - 1)]
    return (a + [p["name"]] * len(imgs))[: len(imgs)]


def img(url, w, h, prefix=""):
    if "images.unsplash.com" in url:
        return f"{url}?w={w}&h={h}&fit=crop&crop=entropy&auto=format&q=72"
    if url.startswith("./"):
        return prefix + url[2:]
    return url


def price(p):
    return f"{CUR}{p['price']}" if p.get("price") is not None else ""


def kicker(p):
    """Small line above a product name: its brand (when it has one) and category."""
    return f"{e(p['brand'])}, {e(p['category'])}" if p.get("brand") else e(p["category"])


# ---------- shared header and footer ----------

def header(P, current=None):
    home = "./" if P == "./" else P
    on = lambda key: ' aria-current="page"' if current == key else ""
    market = "#marketplace" if P == "./" else f"{P}{SHOP}/"
    return f"""<header class="site-head">
  <a class="brand" href="{home}#top" aria-label="Five14 Trading home"><img src="{P}assets/emblem.svg" alt="" width="36" height="36"><span>five14trading</span></a>
  <button type="button" class="menu-btn" aria-expanded="false" aria-controls="site-nav">Menu</button>
  <nav class="nav" id="site-nav" aria-label="Main">
    <a href="{home}#top">Home</a>
    <a href="{home}#labs"{on('labs')}>Five14 Labs</a>
    <a href="{market if P == './' else P + SHOP + '/'}"{on('marketplace')}>Marketplace</a>
    <a href="{home}#about">About us</a>
    <a class="nav-contact" href="{home}#contact">Contact</a>
  </nav>
  <a class="btn btn-dark btn-small" href="{home}#contact">Contact</a>
</header>"""


def footer(P):
    home = "./" if P == "./" else P
    buy = "".join(f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["name"])}</a></li>'
                  for s in DATA["stores"])
    return f"""<footer class="site-foot">
  <div class="foot-cols">
    <div><p class="foot-h">Five14 Trading</p><ul class="foot-links"><li><a href="{home}#labs">Five14 Labs</a></li><li><a href="{P}labs/stewardbooks/">StewardBooks</a></li><li><a href="{P}{SHOP}/">Marketplace</a></li><li><a href="{home}#about">About us</a></li><li><a href="{home}#contact">Contact</a></li></ul></div>
    <div><p class="foot-h">Where to buy</p><ul class="foot-links">{buy}</ul></div>
    <div><p class="foot-h">Legal</p><ul class="foot-links"><li><a href="{P}privacy/">Privacy</a></li><li><a href="{P}terms/">Terms</a></li><li><a href="{P}cookies/">Cookies</a></li></ul></div>
  </div>
  <p>© <span data-year>2026</span> Five14 Trading Ltd. Registered in England and Wales, company number 17547336. Registered office: 94 Angus Street, Cardiff, CF24 3LX.</p>
</footer>"""


def head(P, title, desc, path, extra=""):
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta name="theme-color" content="#111312">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Five14 Trading">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
{extra}<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{P}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{P}favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="{P}apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://images.unsplash.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Inter:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{P}assets/site.css">
<script>document.documentElement.classList.add('js')</script>
</head>"""


def page(P, title, desc, path, body, extra_head=""):
    return (head(P, title, desc, path, extra_head) + '\n<body class="page shop-page">\n'
            + '<a class="skip" href="#main">Skip to content</a>\n\n'
            + "<!-- gen:header -->" + header(P, "marketplace") + "<!-- /gen:header -->\n\n"
            + '<main id="main">\n<section class="slide slide-last"><div class="panel panel-ivory">\n'
            + body + "\n<!-- gen:footer -->" + footer(P) + "<!-- /gen:footer -->\n</div></section>\n</main>\n"
            + f'<script src="{P}assets/site.js" defer></script>\n</body>\n</html>\n')


def og_image(url):
    return (f'<meta property="og:image" content="{e(url)}">\n'
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n')


# ---------- pieces ----------

def buy_buttons(p):
    return "".join(
        f'<a class="buy-btn" href="{e(url)}" target="_blank" rel="noopener" '
        f'aria-label="Buy {e(p["name"])} on {e(STORES[sid]["name"])} (opens in a new tab)">{e(STORES[sid]["name"])}</a>'
        for sid, url in p["links"].items() if sid in STORES
    )


def card(p, P):
    """P is the path prefix from the page holding the card to the site root."""
    first = images(p)[0]
    href = f"{P}{SHOP}/{p['id']}/"
    pr = f'<p class="item-price">{price(p)}</p>' if price(p) else ""
    return (
        f'<li class="item" data-cat="{slug(p["category"])}">'
        f'<a class="item-img" href="{href}" tabindex="-1" aria-hidden="true"><img src="{e(img(first, 600, 720, P))}" '
        f'srcset="{e(img(first, 400, 480, P))} 400w, {e(img(first, 800, 960, P))} 800w" '
        f'sizes="(max-width:640px) 50vw, 320px" width="600" height="720" loading="lazy" alt="{e(alts(p)[0])}"></a>'
        f'<div class="item-body"><p class="item-cat">{kicker(p)}</p>'
        f'<h3><a class="item-link" href="{href}">{e(p["name"])}</a></h3><p class="item-blurb">{e(p["blurb"])}</p>{pr}'
        f'<div class="buy"><span class="buy-label">Buy on</span>{buy_buttons(p)}</div></div></li>'
    )


def sample_note():
    if not SAMPLE:
        return ""
    return ('<p class="sample-note">Sample products for previewing the site. '
            'Photos from Unsplash; shop links go to each marketplace’s home page.</p>')


def stores_strip():
    links = "".join(
        f'<a class="store-chip" href="{e(s["url"])}" target="_blank" rel="noopener" title="{e(s["line"])}">'
        f'{e(s["name"])}<span class="visually-hidden"> (opens in a new tab)</span></a>'
        for s in DATA["stores"])
    return f'<span class="stores-label">Where to buy</span>{links}'


def product_jsonld(p):
    if SAMPLE:
        return ""  # no search-engine product data for sample items
    data = {"@context": "https://schema.org", "@type": "Product", "name": p["name"],
            "image": [img(u, 1200, 1440, SITE + "/") for u in images(p)],
            "description": p.get("description") or p["blurb"], "category": p["category"],
            "brand": {"@type": "Brand", "name": p.get("brand") or "Five14 Trading"},
            "url": f"{SITE}/{SHOP}/{p['id']}/"}
    if p.get("price") is not None and p["links"]:
        data["offers"] = [{"@type": "Offer", "price": str(p["price"]), "priceCurrency": "GBP", "url": url,
                           "seller": {"@type": "Organization", "name": STORES[sid]["name"]}}
                          for sid, url in p["links"].items() if sid in STORES]
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>\n"


# ---------- pages ----------

def shop_index():
    P = "../"
    chips = ['<button type="button" class="chip" aria-pressed="true" data-filter="all">All</button>']
    chips += [f'<button type="button" class="chip" aria-pressed="false" data-filter="{slug(c)}">{e(c)}</button>'
              for c in DATA["categories"]]
    body = f"""  <div class="shop-top">
    <div>
      <p class="division"><img src="{P}assets/emblem.svg" alt="" width="28" height="28">Five14 <b>Marketplace</b></p>
      <h1 class="display">The collection</h1>
      <p>Every piece is sold through Amazon, Etsy or eBay, so you get their checkout, delivery and returns. Choose a piece, then the marketplace you prefer.</p>
    </div>
    <div class="filters" role="group" aria-label="Filter by category">{''.join(chips)}</div>
  </div>
  <p class="shop-count" aria-live="polite"><span data-count>{len(PRODUCTS)}</span> pieces</p>
  <ul class="grid">{''.join(card(p, P) for p in PRODUCTS)}</ul>
  <div class="stores-strip">{stores_strip()}</div>
  {sample_note()}"""
    return page(P, "Marketplace — Five14 Trading",
                "Rings, necklaces, earrings and bracelets from Five14 Trading, available on Amazon, Etsy and eBay.",
                f"/{SHOP}/", body, og_image(f"{SITE}/assets/og.png"))


def product_page(p):
    P = "../../"
    imgs, alt = images(p), alts(p)
    gallery = "".join(
        f'<li><button type="button" class="thumb" data-index="{i}" aria-label="Show photo {i + 1} of {len(imgs)}"'
        f' aria-pressed="{str(i == 0).lower()}"><img src="{e(img(u, 160, 192, P))}" alt=""></button></li>'
        for i, u in enumerate(imgs))
    thumbs = f'<ul class="thumbs">{gallery}</ul>' if len(imgs) > 1 else ""
    photos = json.dumps([{"src": img(u, 900, 1080, P), "full": img(u, 1800, 2160, P), "alt": a}
                         for u, a in zip(imgs, alt)], ensure_ascii=False)
    details = "".join(f"<li>{e(d)}</li>" for d in p.get("details", []))
    related = [q for q in PRODUCTS if q["category"] == p["category"] and q["id"] != p["id"]]
    related += [q for q in PRODUCTS if q["category"] != p["category"]]
    big_buttons = "".join(
        f'<a class="btn btn-buy" href="{e(url)}" target="_blank" rel="noopener">Buy on {e(STORES[sid]["name"])}'
        f'<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3h7v7M13 3L4 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        f'<span class="visually-hidden"> (opens in a new tab)</span></a>'
        for sid, url in p["links"].items() if sid in STORES)
    cat = slug(p["category"])
    body = f"""  <nav class="crumbs" aria-label="Breadcrumb"><a href="{P}{SHOP}/">Marketplace</a><span aria-hidden="true">/</span><a href="{P}{SHOP}/#{cat}">{e(p['category'])}</a><span aria-hidden="true">/</span><span aria-current="page">{e(p['name'])}</span></nav>
  <article class="pdp">
    <div class="pdp-media" data-photos="{e(photos)}">
      <button type="button" class="pdp-main" data-zoom aria-label="Enlarge photo"><img src="{e(img(imgs[0], 900, 1080, P))}" width="900" height="1080" alt="{e(alt[0])}" data-main>
        <span class="zoom-hint" aria-hidden="true"><svg viewBox="0 0 20 20"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M12.6 12.6L17 17M8.5 6v5M6 8.5h5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>Enlarge</span></button>
      {thumbs}
    </div>
    <div class="pdp-info">
      <p class="item-cat">{kicker(p)}</p>
      <h1 class="pdp-title">{e(p['name'])}</h1>
      {f'<p class="pdp-price">{price(p)}</p>' if price(p) else ''}
      <p class="pdp-desc">{e(p.get('description') or p['blurb'])}</p>
      <div class="pdp-buy">{big_buttons}</div>
      <p class="pdp-note">You’ll complete your purchase on the marketplace you choose. Delivery, returns and payment are handled there.</p>
      {f'<h2 class="pdp-h">Details</h2><ul class="pdp-details">{details}</ul>' if details else ''}
    </div>
  </article>
  <dialog class="lightbox" aria-label="Photo of {e(p['name'])}">
    <img src="" alt="" data-lightbox-img>
    <button type="button" class="lb-btn lb-close" data-close aria-label="Close">✕</button>
    {'<button type="button" class="lb-btn lb-prev" data-step="-1" aria-label="Previous photo">‹</button><button type="button" class="lb-btn lb-next" data-step="1" aria-label="Next photo">›</button><p class="lb-count" data-lb-count></p>' if len(imgs) > 1 else ''}
  </dialog>
  <section class="related" aria-labelledby="related-title">
    <h2 id="related-title" class="related-title">You might also like</h2>
    <ul class="grid">{''.join(card(q, P) for q in related[:4])}</ul>
  </section>
  {sample_note()}"""
    extra = og_image(img(imgs[0], 1200, 630, SITE + "/")) + product_jsonld(p)
    return page(P, f"{p['name']} — Five14 Trading", p["blurb"], f"/{SHOP}/{p['id']}/", body, extra)


def fill(path, parts):
    text = path.read_text()
    for name, content in parts.items():
        pat = re.compile(rf"(<!-- gen:{name} -->)(.*?)(<!-- /gen:{name} -->)", re.S)
        if not pat.search(text):
            raise SystemExit(f"{path.relative_to(ROOT)}: missing <!-- gen:{name} --> marker")
        text = pat.sub(lambda m: m.group(1) + content + m.group(3), text)
    path.write_text(text)


def main():
    shop = ROOT / SHOP
    if shop.exists():  # rebuild from scratch so removed products disappear
        shutil.rmtree(shop)
    shop.mkdir()
    (shop / "index.html").write_text(shop_index())
    for p in PRODUCTS:
        (shop / p["id"]).mkdir()
        (shop / p["id"] / "index.html").write_text(product_page(p))

    for rel, (P, current) in PAGES.items():
        fill(ROOT / rel, {"header": header(P, current), "footer": footer(P)})

    featured = [p for p in PRODUCTS if p.get("featured")]
    fill(ROOT / "index.html", {
        "featured": "".join(card(p, "./") for p in featured),
        "stores": stores_strip(),
        "sample": sample_note(),
    })

    urls = (["/", "/labs/stewardbooks/", f"/{SHOP}/"] + [f"/{SHOP}/{p['id']}/" for p in PRODUCTS]
            + ["/privacy/", "/terms/", "/cookies/"])
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    print(f"Built /{SHOP}/, {len(PRODUCTS)} product pages, {len(featured)} featured, sitemap with {len(urls)} URLs.")


main()
