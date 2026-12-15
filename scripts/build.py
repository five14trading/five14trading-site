#!/usr/bin/env python3
"""Builds the shop from data/products.json.

    python3 scripts/build.py

Writes:
  shop/index.html          the full catalogue with category filters
  shop/<id>/index.html     one page per product
  index.html               only the parts between <!-- gen:NAME --> markers (featured rail, stores, notice)

Everything stays plain static HTML in folders, so /shop/ and /shop/<id>/ work on any host
(Vercel, GitHub Pages, or a simple local server) with no build step there.
"""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "products.json").read_text())
SITE = "https://five14trading.co.uk"
CUR = DATA.get("currency", "£")
STORES = {s["id"]: s for s in DATA["stores"]}
PRODUCTS = DATA["products"]
SAMPLE = bool(DATA.get("sample"))
e = html.escape
PRESSED = ' aria-pressed="true"'


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def images(p):
    imgs = p["image"] if isinstance(p["image"], list) else [p["image"]]
    return imgs


def img(url, w, h, prefix=""):
    if "images.unsplash.com" in url:
        return f"{url}?w={w}&h={h}&fit=crop&crop=entropy&auto=format&q=72"
    if url.startswith("./"):
        return prefix + url[2:]
    return url


def price(p):
    return f"{CUR}{p['price']}" if p.get("price") is not None else ""


# ---------- shared page frame ----------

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
<meta property="og:site_name" content="five14trading">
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


def header(P):
    return f"""<a class="skip" href="#main">Skip to content</a>

<header class="site-head">
  <a class="brand" href="{P}#top" aria-label="five14trading home"><img src="{P}assets/emblem.svg" alt="" width="36" height="36"><span>five14trading</span></a>
  <nav class="nav" aria-label="Main">
    <a href="{P}#software">Software</a>
    <a href="{P}shop/" aria-current="page">Shop</a>
    <a href="{P}#where">Where to buy</a>
    <a href="{P}#about">About</a>
  </nav>
  <a class="btn btn-dark btn-small" href="{P}#contact">Contact us</a>
</header>"""


def footer(P):
    return f"""  <footer class="site-foot">
    <ul class="foot-links">
      <li><a href="{P}">Home</a></li>
      <li><a href="{P}shop/">Shop</a></li>
      <li><a href="{P}privacy/">Privacy</a></li>
      <li><a href="{P}terms/">Terms</a></li>
      <li><a href="{P}cookies/">Cookies</a></li>
    </ul>
    <p>© <span data-year>2026</span> Five14 Trading Ltd. Registered in England and Wales, company number 17547336. Registered office: 94 Angus Street, Cardiff, CF24 3LX.</p>
  </footer>"""


def page(P, title, desc, path, body, extra_head="", body_class="page shop-page"):
    return (head(P, title, desc, path, extra_head) + f'\n<body class="{body_class}">\n' + header(P)
            + '\n\n<main id="main">\n<section class="slide slide-last"><div class="panel panel-ivory">\n'
            + body + "\n" + footer(P) + '\n</div></section>\n</main>\n'
            + f'<script src="{P}assets/site.js" defer></script>\n</body>\n</html>\n')


def og_image(url):
    return (f'<meta property="og:image" content="{e(url)}">\n'
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n')


# ---------- pieces ----------

def buy_buttons(p, cls="buy-btn"):
    return "".join(
        f'<a class="{cls}" href="{e(url)}" target="_blank" rel="noopener" '
        f'aria-label="Buy {e(p["name"])} on {e(STORES[sid]["name"])} (opens in a new tab)">{e(STORES[sid]["name"])}</a>'
        for sid, url in p["links"].items() if sid in STORES
    )


def card(p, P):
    """P is the path prefix from the page holding the card to the site root."""
    first = images(p)[0]
    href = f"{P}shop/{p['id']}/"
    pr = f'<p class="item-price">{price(p)}</p>' if price(p) else ""
    return (
        f'<li class="item" data-cat="{slug(p["category"])}">'
        f'<a class="item-img" href="{href}" tabindex="-1" aria-hidden="true"><img src="{e(img(first, 600, 720, P))}" '
        f'srcset="{e(img(first, 400, 480, P))} 400w, {e(img(first, 800, 960, P))} 800w" '
        f'sizes="(max-width:640px) 78vw, 320px" width="600" height="720" loading="lazy" alt="{e(p["alt"])}"></a>'
        f'<div class="item-body"><p class="item-cat">{e(p["category"])}</p>'
        f'<h3><a class="item-link" href="{href}">{e(p["name"])}</a></h3><p class="item-blurb">{e(p["blurb"])}</p>{pr}'
        f'<div class="buy"><span class="buy-label">Buy on</span>{buy_buttons(p)}</div></div></li>'
    )


def sample_note():
    if not SAMPLE:
        return ""
    return ('<p class="sample-note">Sample products for previewing the site. '
            'Photos from Unsplash; shop links go to each marketplace’s home page.</p>')


def stores():
    return "".join(
        f'<a class="store anim" style="--d:{0.2 + i * 0.1:.1f}s" href="{e(s["url"])}" target="_blank" rel="noopener">'
        f'<span class="store-name">{e(s["name"])}</span><p>{e(s["line"])}</p>'
        f'<span class="store-go">Visit our {e(s["name"])} shop</span></a>'
        for i, s in enumerate(DATA["stores"])
    )


def product_jsonld(p, P_abs):
    if SAMPLE:
        return ""  # no search-engine product data for sample items
    data = {"@context": "https://schema.org", "@type": "Product", "name": p["name"],
            "image": [img(u, 1200, 1440, SITE + "/") for u in images(p)],
            "description": p.get("description") or p["blurb"], "category": p["category"],
            "brand": {"@type": "Brand", "name": "five14trading"}, "url": f"{SITE}/shop/{p['id']}/"}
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
      <h1 class="display">The <mark>shop</mark></h1>
      <p>Every piece is sold through Amazon, Etsy or eBay, so you get their checkout, delivery and returns. Choose a piece, then the marketplace you prefer.</p>
    </div>
    <div class="filters" role="group" aria-label="Filter by category">{''.join(chips)}</div>
  </div>
  <p class="shop-count" aria-live="polite"><span data-count>{len(PRODUCTS)}</span> pieces</p>
  <ul class="grid">{''.join(card(p, P) for p in PRODUCTS)}</ul>
  {sample_note()}"""
    return page(P, "Shop — five14trading",
                "Rings, necklaces, earrings and bracelets from five14trading, available on Amazon, Etsy and eBay.",
                "/shop/", body, og_image(f"{SITE}/assets/og.png"))


def product_page(p):
    P = "../../"
    imgs = images(p)
    main = img(imgs[0], 900, 1080, P)
    thumbs = ""
    if len(imgs) > 1:
        thumbs = '<div class="thumbs">' + "".join(
            f'<button type="button" class="thumb" data-src="{e(img(u, 900, 1080, P))}" aria-label="Show photo {i + 1}"'
            f'{PRESSED if i == 0 else ""}><img src="{e(img(u, 160, 192, P))}" alt=""></button>'
            for i, u in enumerate(imgs)) + "</div>"
    details = "".join(f"<li>{e(d)}</li>" for d in p.get("details", []))
    related = [q for q in PRODUCTS if q["category"] == p["category"] and q["id"] != p["id"]]
    related += [q for q in PRODUCTS if q["category"] != p["category"]]
    related = related[:4]
    big_buttons = "".join(
        f'<a class="btn btn-buy" href="{e(url)}" target="_blank" rel="noopener">Buy on {e(STORES[sid]["name"])}'
        f'<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3h7v7M13 3L4 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        f'<span class="visually-hidden"> (opens in a new tab)</span></a>'
        for sid, url in p["links"].items() if sid in STORES)
    cat = slug(p["category"])
    body = f"""  <nav class="crumbs" aria-label="Breadcrumb"><a href="{P}shop/">Shop</a><span aria-hidden="true">/</span><a href="{P}shop/#{cat}">{e(p['category'])}</a><span aria-hidden="true">/</span><span aria-current="page">{e(p['name'])}</span></nav>
  <article class="pdp">
    <div class="pdp-media">
      <div class="pdp-main"><img src="{e(main)}" width="900" height="1080" alt="{e(p['alt'])}" data-main></div>
      {thumbs}
    </div>
    <div class="pdp-info">
      <p class="item-cat">{e(p['category'])}</p>
      <h1 class="pdp-title">{e(p['name'])}</h1>
      {f'<p class="pdp-price">{price(p)}</p>' if price(p) else ''}
      <p class="pdp-desc">{e(p.get('description') or p['blurb'])}</p>
      <div class="pdp-buy">{big_buttons}</div>
      <p class="pdp-note">You’ll complete your purchase on the marketplace you choose. Delivery, returns and payment are handled there.</p>
      {f'<h2 class="pdp-h">Details</h2><ul class="pdp-details">{details}</ul>' if details else ''}
    </div>
  </article>
  <section class="related" aria-labelledby="related-title">
    <h2 id="related-title" class="related-title">You might also like</h2>
    <ul class="grid">{''.join(card(q, P) for q in related)}</ul>
  </section>
  {sample_note()}"""
    extra = og_image(img(imgs[0], 1200, 630, SITE + "/")) + product_jsonld(p, SITE)
    return page(P, f"{p['name']} — five14trading", p["blurb"], f"/shop/{p['id']}/", body, extra)


def fill(path, parts):
    text = path.read_text()
    for name, content in parts.items():
        pat = re.compile(rf"(<!-- gen:{name} -->)(.*?)(<!-- /gen:{name} -->)", re.S)
        if not pat.search(text):
            raise SystemExit(f"{path.name}: missing <!-- gen:{name} --> marker")
        text = pat.sub(lambda m: m.group(1) + content + m.group(3), text)
    path.write_text(text)


def main():
    shop = ROOT / "shop"
    # rebuild product folders from scratch so removed products disappear
    if shop.exists():
        for child in shop.iterdir():
            if child.is_dir():
                shutil.rmtree(child)
    shop.mkdir(exist_ok=True)
    (shop / "index.html").write_text(shop_index())
    for p in PRODUCTS:
        d = shop / p["id"]
        d.mkdir()
        (d / "index.html").write_text(product_page(p))

    featured = [p for p in PRODUCTS if p.get("featured")]
    fill(ROOT / "index.html", {
        "featured": "".join(card(p, "./") for p in featured),
        "stores": stores(),
        "sample": sample_note(),
    })

    urls = ["/", "/shop/"] + [f"/shop/{p['id']}/" for p in PRODUCTS] + ["/privacy/", "/terms/", "/cookies/"]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    print(f"Built /shop/, {len(PRODUCTS)} product pages, {len(featured)} featured, sitemap with {len(urls)} URLs.")


main()
