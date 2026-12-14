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
- The two "Coming soon" products ("Next product", "And another") are placeholders. They appear in three places in
  `index.html`: the hero plates, the studio orbit, and the products slide. To add a real product, copy the
  StewardBooks `<li class="product">` block on the products slide and swap its plate icon in the hero.
- The logo (`assets/emblem.svg`) and colours come from the previous five14trading site.
- The Services list is a first draft: confirm which services you actually offer.
- `assets/og.png` is the social preview image (1200×630).

## GitHub Pages (alternative or preview)
The site also works on GitHub Pages as it is: all links are relative, and Pages serves `/privacy` from
`privacy.html` on its own. In the repo go to Settings → Pages → "Deploy from a branch", branch `main`, folder `/`.
It appears at https://five14trading.github.io/five14trading-site/.
`vercel.json` (security headers, redirects of old shop pages) only applies on Vercel; Pages ignores it.
Point the five14trading.co.uk domain at one host only: Vercel or Pages, not both.
