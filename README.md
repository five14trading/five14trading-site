# five14trading.co.uk

Static company site for Five14 Trading Ltd. No build step: Vercel serves the files as they are.
`vercel.json` turns on clean URLs (`/privacy` serves `privacy.html`), adds security headers and
redirects the old shop pages (`/shop`, `/world`, `/cinema`…) to the home page.

## Deploy
1. `npx vercel` in this folder (sign in with your own Vercel account), or import the repo in the Vercel dashboard
   with framework "Other", no build command and output directory `.`.
2. In Vercel → Domains add `five14trading.co.uk` and `www.five14trading.co.uk` (set www to redirect to the apex).
3. Update DNS where the domain is managed (currently Cloudflare) to the records Vercel shows.

## Before going live, check
- Privacy, terms and cookies pages are plain-English drafts: have them reviewed, and add your ICO registration
  number to `privacy.html` if you have one.
- The shop uses **sample data**: 14 made-up jewellery products, free Unsplash photos, and marketplace links that
  go to each marketplace's home page. A "Sample products" notice shows while `"sample": true` in
  `data/products.json`. Replace them with real products before launch (see "Editing the shop").
- The two "Coming soon" software cards are placeholders.
- The logo (`assets/emblem.svg`) and colours come from the previous five14trading site.
- The Services list is a first draft: confirm which services you actually offer.
- `assets/og.png` is the social preview image (1200×630).

## Editing the shop
All products, categories and marketplace shops live in `data/products.json`. After editing it, run

    python3 scripts/build.py

which writes `shop/index.html` (the catalogue with filters), one page per product at
`shop/<id>/index.html`, the sitemap, and the generated parts of `index.html` (featured rail, where-to-buy cards).
Commit the result; the hosts serve the HTML as it is, with no build step. Pages live in folders
(`/shop/`, `/shop/pearl-studs/`, `/privacy/`), so the same addresses work on Vercel, GitHub Pages and any
local server, e.g. `python3 -m http.server`.
- `featured: true` puts a product in the home page rail (8 looks best).
- `links` holds only the marketplaces a product is on: `amazon`, `etsy`, `ebay` (add more under `stores`).
- `description` and `details` fill the product page; `blurb` is the one line on cards.
- `image` can be a full URL or a file in `assets/` (e.g. `./assets/products/twin-band.webp`), or a list of them for a photo gallery.
- A product's `id` is its address: `/shop/<id>/`. Don't change it once the site is live.
- Set `"sample": false` when the data is real: that removes the notice and adds product data for search engines.

## GitHub Pages (alternative or preview)
The site also works on GitHub Pages as it is: all links are relative, and Pages serves `/privacy` from
`privacy.html` on its own. In the repo go to Settings → Pages → "Deploy from a branch", branch `main`, folder `/`.
It appears at https://five14trading.github.io/five14trading-site/.
`vercel.json` (security headers, redirects of old shop pages) only applies on Vercel; Pages ignores it.
Point the five14trading.co.uk domain at one host only: Vercel or Pages, not both.
