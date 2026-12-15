#!/usr/bin/env python3
"""Writes the shop sections of index.html and shop.html from data/products.json.

Run after editing the product list:  python3 scripts/build.py
The pages stay plain static HTML (no build step on the host); this script only rewrites the parts
between <!-- gen:NAME --> and <!-- /gen:NAME --> markers.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "products.json").read_text())
CUR = DATA.get("currency", "£")
STORES = {s["id"]: s for s in DATA["stores"]}
e = html.escape


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def img(url, w, h):
    if "images.unsplash.com" in url:
        return f"{url}?w={w}&h={h}&fit=crop&crop=entropy&auto=format&q=70"
    return url


def card(p):
    buys = "".join(
        f'<a class="buy-btn" href="{e(url)}" target="_blank" rel="noopener" '
        f'aria-label="Buy {e(p["name"])} on {e(STORES[sid]["name"])} (opens in a new tab)">{e(STORES[sid]["name"])}</a>'
        for sid, url in p["links"].items() if sid in STORES
    )
    price = f'<p class="item-price">{CUR}{p["price"]}</p>' if p.get("price") is not None else ""
    return (
        f'<li class="item" data-cat="{slug(p["category"])}">'
        f'<div class="item-img"><img src="{e(img(p["image"], 600, 720))}" '
        f'srcset="{e(img(p["image"], 400, 480))} 400w, {e(img(p["image"], 800, 960))} 800w" '
        f'sizes="(max-width:640px) 78vw, 320px" width="600" height="720" loading="lazy" alt="{e(p["alt"])}"></div>'
        f'<div class="item-body"><p class="item-cat">{e(p["category"])}</p>'
        f'<h3>{e(p["name"])}</h3><p class="item-blurb">{e(p["blurb"])}</p>{price}'
        f'<div class="buy"><span class="buy-label">Buy on</span>{buys}</div></div></li>'
    )


def stores():
    return "".join(
        f'<a class="store anim" style="--d:{0.2 + i * 0.1:.1f}s" href="{e(s["url"])}" target="_blank" rel="noopener">'
        f'<span class="store-name">{e(s["name"])}</span><p>{e(s["line"])}</p>'
        f'<span class="store-go">Visit our {e(s["name"])} shop</span></a>'
        for i, s in enumerate(DATA["stores"])
    )


def sample_note():
    if not DATA.get("sample"):
        return ""
    return ('<p class="sample-note">Sample products for previewing the site. '
            'Photos from Unsplash; shop links go to each marketplace’s home page.</p>')


def filters():
    chips = ['<button type="button" class="chip" aria-pressed="true" data-filter="all">All</button>']
    chips += [f'<button type="button" class="chip" aria-pressed="false" data-filter="{slug(c)}">{e(c)}</button>'
              for c in DATA["categories"]]
    return "".join(chips)


def jsonld():
    if DATA.get("sample"):
        return ""  # don't publish product data for sample items
    items = []
    for i, p in enumerate(DATA["products"], 1):
        offer_url = next(iter(p["links"].values()), "")
        prod = {"@type": "Product", "name": p["name"], "image": img(p["image"], 800, 960), "description": p["blurb"],
                "category": p["category"], "brand": {"@type": "Brand", "name": "five14trading"}}
        if p.get("price") is not None and offer_url:
            prod["offers"] = {"@type": "Offer", "price": str(p["price"]), "priceCurrency": "GBP", "url": offer_url}
        items.append({"@type": "ListItem", "position": i, "item": prod})
    data = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": items}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


def fill(path, parts):
    text = path.read_text()
    for name, content in parts.items():
        pat = re.compile(rf"(<!-- gen:{name} -->)(.*?)(<!-- /gen:{name} -->)", re.S)
        if not pat.search(text):
            raise SystemExit(f"{path.name}: missing <!-- gen:{name} --> marker")
        text = pat.sub(lambda m: m.group(1) + content + m.group(3), text)
    path.write_text(text)


featured = [p for p in DATA["products"] if p.get("featured")]
fill(ROOT / "index.html", {
    "featured": "".join(card(p) for p in featured),
    "stores": stores(),
    "sample": sample_note(),
})
fill(ROOT / "shop.html", {
    "filters": filters(),
    "grid": "".join(card(p) for p in DATA["products"]),
    "sample": sample_note(),
    "jsonld": jsonld(),
    "count": str(len(DATA["products"])),
})
print(f"Built {len(featured)} featured and {len(DATA['products'])} products.")
