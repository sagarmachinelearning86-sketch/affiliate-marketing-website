# affiliate-marketing-website

Affiliate marketing website promoting useful AI tools, software, SaaS products and digital services to Indian and international audiences. Published as **AI Tool Explorer**.

## How it works

- Static HTML and CSS. No build framework, paid service, database or paid API.
- Content lives in `data/*.json`; `scripts/build.py` (Python standard library only) generates all HTML pages, `sitemap.xml`, `robots.txt` and `data/search-index.json`.
- GitHub Actions (`.github/workflows/static.yml`) deploys the repository root to GitHub Pages on pushes to `main`.
- Live site: https://sagarmachinelearning86-sketch.github.io/affiliate-marketing-website/

## Build locally

```bash
python3 scripts/build.py
```

Open `index.html` in a browser, or run a local server:

```bash
python3 -m http.server 8000
```

Then visit `http://localhost:8000`.

## Update content

1. Edit `data/products.json`, `data/categories.json`, `data/guides.json` or `data/comparisons.json`.
2. Record the official source and verification date in `data/research.md`.
3. Run `python3 scripts/build.py`.
4. Check links and pages locally before pushing to `main`.

## Honesty rules

- Official product links only. No affiliate links until an affiliate programme is actually approved.
- Never invent prices, discounts, ratings, testimonials or product claims.
- Every price block must show a verification date and link to the official pricing page.
- Do not claim to have personally tested a product unless that is true.
- The contact email is `Sagar.machine.learning.86@gmail.com`, configured in `data/site.json` (`contact_email`). Change it there and rebuild so the contact and privacy pages stay in sync.

## Enable affiliate links later

Only after programme approval: set `affiliate_url` for the product in `data/products.json`, update the disclosure text if needed, record approval in `data/research.md`, then rebuild and test.
