#!/usr/bin/env python3
"""Build the static AI Tool Explorer site from data/*.json (stdlib only)."""

from pathlib import Path
import html
import json

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


SITE = load("site.json")
CATEGORIES = load("categories.json")
PRODUCTS = load("products.json")
GUIDES = load("guides.json")
COMPARISONS = load("comparisons.json")

BASE = SITE["base_url"].rstrip("/")
DATE = SITE["research_date"]
CAT_BY = {c["slug"]: c for c in CATEGORIES}
PROD_BY = {p["slug"]: p for p in PRODUCTS}
GUIDE_BY = {g["slug"]: g for g in GUIDES}
COMP_BY = {c["slug"]: c for c in COMPARISONS}

NAV = [
    ("Home", "index.html"),
    ("Categories", "categories/index.html"),
    ("Reviews", "reviews/index.html"),
    ("Comparisons", "comparisons/index.html"),
    ("Guides", "guides/index.html"),
    ("About", "about.html"),
    ("Disclosure", "disclosure.html"),
]

FOOTER = [
    ("About", "about.html"),
    ("Contact", "contact.html"),
    ("Privacy Policy", "privacy.html"),
    ("Terms", "terms.html"),
    ("Affiliate Disclosure", "disclosure.html"),
]

PAGES = []


def e(value):
    return html.escape(str(value), quote=True)


def u(root, path):
    return root + path


def link(root, path, label, attrs=""):
    extra = (" " + attrs) if attrs else ""
    return f'<a href="{e(u(root, path))}"{extra}>{e(label)}</a>'


def ext(url, label):
    return (
        f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer external">'
        f"{e(label)}</a>"
    )


def json_ld(obj):
    text = json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{text}</script>'


def breadcrumbs(root, items):
    parts = []
    for index, (label, path) in enumerate(items):
        if index:
            parts.append("<span aria-hidden=\"true\">/</span>")
        if path:
            parts.append(link(root, path, label))
        else:
            parts.append(f"<span>{e(label)}</span>")
    return '<nav class="breadcrumbs" aria-label="Breadcrumb">' + "".join(parts) + "</nav>"


def page(path, title, description, body, extra_head="", schema=None):
    root = "../" if "/" in path else ""
    canonical = BASE + "/" + path
    nav_html = []
    for label, target in NAV:
        current = ' aria-current="page"' if target == path else ""
        nav_html.append(link(root, target, label, current))
    footer_html = [link(root, target, label) for label, target in FOOTER]
    favicon = (
        "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' "
        "viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' "
        "fill='%232457d6'/%3E%3Ctext x='16' y='22' font-size='18' text-anchor='middle' "
        "fill='white' font-family='Arial'%3EA%3C/text%3E%3C/svg%3E"
    )
    head = f"""  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="canonical" href="{e(canonical)}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{e(SITE['name'])}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{e(canonical)}">
  <link rel="icon" href="{favicon}">
  <link rel="stylesheet" href="{e(u(root, 'assets/styles.css'))}">
  <script src="{e(u(root, 'assets/site.js'))}" defer></script>{extra_head}"""
    if schema:
        head += "\n" + json_ld(schema)

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
{head}
</head>
<body>
  <a class="skip-link" href="#main">Skip to main content</a>
  <header class="site-header">
    <div class="header-inner">
      <a class="logo" href="{e(u(root, 'index.html'))}">{e(SITE['name'])}</a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
      <nav class="site-nav" id="site-nav" aria-label="Main navigation">
        {"".join(nav_html)}
      </nav>
    </div>
  </header>

  <main id="main">
{body}
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <strong>{e(SITE['name'])}</strong>
      <nav class="footer-links" aria-label="Footer navigation">{"".join(footer_html)}</nav>
      <p class="footer-note">Independent educational guides. Official product links only — no affiliate links at present. © 2026 {e(SITE['name'])}.</p>
    </div>
  </footer>
</body>
</html>
"""
    write(path, html_doc)
    PAGES.append((path, title, description))


def write(path, text):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def badge(text, neutral=False):
    cls = "badge badge-neutral" if neutral else "badge"
    return f'<span class="{cls}">{e(text)}</span>'


def product_card(product, root):
    cat = CAT_BY[product["category"]]
    review = f"reviews/{product['slug']}.html"
    status = "Pricing verified" if product["pricing_verified"] else "Check official pricing"
    return f"""        <article class="card" data-filter-card>
          <div class="card-meta" style="padding-top:0;margin-top:0">{badge(cat['name'], True)} {badge(status)}</div>
          <h3>{link(root, review, product['name'])}</h3>
          <p>{e(product['tagline'])}</p>
          <div class="card-meta">Checked {e(product['verification_date'])} · {link(root, review, 'Read review →', 'class="card-link"')}</div>
        </article>"""


def guide_card(guide, root):
    target = f"guides/{guide['slug']}.html"
    return f"""        <article class="guide-card" data-filter-card>
          <div class="card-meta" style="padding-top:0;margin-top:0">{badge('Guide', True)}</div>
          <h3>{link(root, target, guide['title'])}</h3>
          <p>{e(guide['description'])}</p>
          <div class="card-meta">{e(guide['date'])} · {link(root, target, 'Read guide →', 'class="card-link"')}</div>
        </article>"""


def comparison_card(comp, root):
    target = f"comparisons/{comp['slug']}.html"
    names = " vs ".join(PROD_BY[s]["name"] for s in comp["products"])
    return f"""        <article class="guide-card" data-filter-card>
          <div class="card-meta" style="padding-top:0;margin-top:0">{badge('Comparison', True)}</div>
          <h3>{link(root, target, comp['title'])}</h3>
          <p>{e(comp['description'])}</p>
          <div class="card-meta">{e(names)} · {link(root, target, 'Compare →', 'class="card-link"')}</div>
        </article>"""


def category_card(cat, root):
    target = f"categories/{cat['slug']}.html"
    count = sum(1 for p in PRODUCTS if p["category"] == cat["slug"])
    return f"""        <article class="card" data-filter-card>
          <span class="card-icon" aria-hidden="true">{e(cat['icon'])}</span>
          <h3>{link(root, target, cat['name'])}</h3>
          <p>{e(cat['short'])}</p>
          <div class="card-meta">{count} {'review' if count == 1 else 'reviews'} · {link(root, target, 'Browse →', 'class="card-link"')}</div>
        </article>"""


def sidebar_boxes(root, boxes):
    return "\n".join(
        f'      <aside class="sidebar-box"><h3>{e(title)}</h3>{content}</aside>'
        for title, content in boxes
    )


def disclosure_banner(root):
    return f"""    <section class="notice" aria-label="Affiliate disclosure">
      <h2>How we make money</h2>
      <p>{e(SITE['affiliate_status'])} {link(root, 'disclosure.html', 'Read our Affiliate Disclosure →')}</p>
    </section>"""


def build_home():
    featured = [p for p in PRODUCTS if p.get("featured")]
    body = f"""    <section class="hero">
      <p class="eyebrow">{e(SITE['tagline'])}</p>
      <h1>Find the right AI tools for your work and everyday life.</h1>
      <p class="lead">{e(SITE['description'])}</p>
      <div class="button-row">
        {link('', 'categories/index.html', 'Browse categories', 'class="button"')}
        {link('', 'guides/beginners-guide-to-ai-tools.html', 'Start with the basics', 'class="button button-secondary"')}
      </div>
    </section>

    <section class="section" id="featured">
      <div class="section-head">
        <div>
          <h2>Featured AI tools and software</h2>
          <p>Shortlisted from official product information checked on {e(DATE)}.</p>
        </div>
        {link('', 'reviews/index.html', 'All reviews →')}
      </div>
      <div class="card-grid">
{chr(10).join(product_card(p, '') for p in featured)}
      </div>
    </section>

    <section class="section" id="categories">
      <div class="section-head">
        <div>
          <h2>Browse by category</h2>
          <p>Explore tools by what you want to accomplish.</p>
        </div>
        {link('', 'categories/index.html', 'All categories →')}
      </div>
      <div class="category-grid">
{chr(10).join(category_card(c, '') for c in CATEGORIES)}
      </div>
    </section>

    <section class="section" id="guides">
      <div class="section-head">
        <div>
          <h2>Latest guides and recommendations</h2>
          <p>Practical explanations for beginners and everyday users.</p>
        </div>
        {link('', 'guides/index.html', 'All guides →')}
      </div>
      <div class="guide-grid">
{chr(10).join(guide_card(g, '') for g in GUIDES[:3])}
      </div>
    </section>

    <section class="section" id="comparisons">
      <div class="section-head">
        <div>
          <h2>Compare before you choose</h2>
          <p>Side-by-side differences based on official feature lists and prices.</p>
        </div>
        {link('', 'comparisons/index.html', 'All comparisons →')}
      </div>
      <div class="guide-grid">
{chr(10).join(comparison_card(c, '') for c in COMPARISONS)}
      </div>
    </section>

{disclosure_banner('')}"""
    schema = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE["name"],
        "url": BASE + "/",
        "description": SITE["description"],
    }
    page(
        "index.html",
        f"{SITE['name']} | Discover Better AI Tools and Software",
        SITE["description"],
        body,
        schema=schema,
    )


def build_index_pages():
    # Categories index
    body = f"""    {breadcrumbs('', [('Home', 'index.html'), ('Categories', None)])}
    <div class="article-header">
      <p class="eyebrow">Browse</p>
      <h1>Categories</h1>
      <p class="lead">Explore AI tools, software and digital services by category. Every review links to the official product website.</p>
    </div>
    <div class="filter-bar"><input type="search" data-filter-input placeholder="Filter categories by name or topic..." aria-label="Filter categories"></div>
    <p class="filter-hint" data-filter-status aria-live="polite"></p>
    <section class="category-grid">
{chr(10).join(category_card(c, '../') for c in CATEGORIES)}
    </section>"""
    page(
        "categories/index.html",
        f"Categories | {SITE['name']}",
        "Browse AI writing, image and video, productivity, automation, website builders, business software and digital services.",
        body,
        schema=breadcrumb_schema("Categories", "categories/index.html"),
    )

    # Reviews index
    body = f"""    {breadcrumbs('', [('Home', 'index.html'), ('Reviews', None)])}
    <div class="article-header">
      <p class="eyebrow">Product guides</p>
      <h1>Product Reviews</h1>
      <p class="lead">Each review explains features, pros and cons, pricing with a verification date, and who the product suits. Based on public official-site information, not personal testing.</p>
    </div>
    <div class="filter-bar"><input type="search" data-filter-input placeholder="Filter reviews by product or topic..." aria-label="Filter reviews"></div>
    <p class="filter-hint" data-filter-status aria-live="polite"></p>
    <section class="card-grid">
{chr(10).join(product_card(p, '../') for p in PRODUCTS)}
    </section>"""
    page(
        "reviews/index.html",
        f"Product Reviews | {SITE['name']}",
        "Honest product guides with features, pros and cons, pricing verification dates and official links.",
        body,
        schema=breadcrumb_schema("Reviews", "reviews/index.html"),
    )

    # Guides index
    body = f"""    {breadcrumbs('', [('Home', 'index.html'), ('Guides', None)])}
    <div class="article-header">
      <p class="eyebrow">Learn</p>
      <h1>Educational Guides</h1>
      <p class="lead">Plain-language articles that help beginners understand, compare and use AI tools and digital services safely.</p>
    </div>
    <div class="filter-bar"><input type="search" data-filter-input placeholder="Filter guides by keyword..." aria-label="Filter guides"></div>
    <p class="filter-hint" data-filter-status aria-live="polite"></p>
    <section class="guide-grid">
{chr(10).join(guide_card(g, '../') for g in GUIDES)}
    </section>"""
    page(
        "guides/index.html",
        f"Educational Guides | {SITE['name']}",
        "Beginner-friendly guides to evaluating, comparing and safely using AI tools and digital services.",
        body,
        schema=breadcrumb_schema("Guides", "guides/index.html"),
    )

    # Comparisons index
    body = f"""    {breadcrumbs('', [('Home', 'index.html'), ('Comparisons', None)])}
    <div class="article-header">
      <p class="eyebrow">Side by side</p>
      <h1>Comparisons</h1>
      <p class="lead">Factual comparisons built from official feature lists and pricing pages, with verification dates.</p>
    </div>
    <section class="guide-grid">
{chr(10).join(comparison_card(c, '../') for c in COMPARISONS)}
    </section>"""
    page(
        "comparisons/index.html",
        f"Product Comparisons | {SITE['name']}",
        "Side-by-side comparisons of AI tools and software using verified official features and pricing.",
        body,
        schema=breadcrumb_schema("Comparisons", "comparisons/index.html"),
    )


def breadcrumb_schema(name, path):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Home",
                "item": BASE + "/index.html",
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": name,
                "item": BASE + "/" + path,
            },
        ],
    }


def build_categories():
    for cat in CATEGORIES:
        items = [p for p in PRODUCTS if p["category"] == cat["slug"]]
        related = [
            g for g in GUIDES
            if any(pid in g.get("related_products", []) for pid in [p["slug"] for p in items])
        ]
        path = f"categories/{cat['slug']}.html"
        body = f"""    {breadcrumbs('../', [('Home', 'index.html'), ('Categories', 'categories/index.html'), (cat['name'], None)])}
    <div class="article-header">
      <p class="eyebrow">{e(cat['icon'])} Category</p>
      <h1>{e(cat['name'])}</h1>
      <p class="lead">{e(cat['intro'])}</p>
    </div>
    <div class="filter-bar"><input type="search" data-filter-input placeholder="Filter tools in this category..." aria-label="Filter tools"></div>
    <p class="filter-hint" data-filter-status aria-live="polite"></p>
    <section class="card-grid">
{chr(10).join(product_card(p, '../') for p in items)}
    </section>"""
        if related:
            body += f"""
    <section class="section">
      <div class="section-head"><h2>Related guides</h2></div>
      <div class="guide-grid">
{chr(10).join(guide_card(g, '../') for g in related[:3])}
      </div>
    </section>"""
        body += f"""
{disclosure_banner('../')}"""
        page(
            path,
            f"{cat['name']} | {SITE['name']}",
            cat["intro"],
            body,
            schema=breadcrumb_schema(cat["name"], path),
        )


def build_reviews():
    for p in PRODUCTS:
        cat = CAT_BY[p["category"]]
        path = f"reviews/{p['slug']}.html"
        pros = "\n".join(f"          <li>{e(item)}</li>" for item in p["pros"])
        cons = "\n".join(f"          <li>{e(item)}</li>" for item in p["cons"])
        features = "\n".join(f"          <li>{e(item)}</li>" for item in p["features"])
        related_guides = [
            g for g in GUIDES if p["slug"] in g.get("related_products", [])
        ]
        related_comps = [
            c for c in COMPARISONS if p["slug"] in c.get("products", [])
        ]
        official_button = (
            f'<a class="button" href="{e(p["official_url"])}" target="_blank" '
            f'rel="noopener noreferrer external">Visit official {e(p["name"])} website →</a>'
        )
        affiliate_html = ""
        if p.get("affiliate_url"):
            affiliate_html = (
                f'<a class="button button-secondary" href="{e(p["affiliate_url"])}" '
                'target="_blank" rel="noopener noreferrer sponsored nofollow">'
                "Affiliate link (disclosed)</a>"
            )
        pricing_warn = ""
        if not p["pricing_verified"]:
            pricing_warn = (
                '<p><strong>Note:</strong> We could not verify current paid plan figures '
                f'on {e(p["verification_date"])}. Check the official pricing page before buying.</p>'
            )
        sidebar = [
            ("Quick facts", f"<ul><li>Category: {link('../', f'categories/{cat['slug']}.html', cat['name'])}</li><li>Information checked: {e(p['verification_date'])}</li><li>Official pricing: {ext(p['pricing_source'], 'View page →')}</li></ul>"),
            ("Official links", f'<p>{official_button}</p>{affiliate_html}'),
        ]
        if related_comps:
            sidebar.append(
                ("Related comparisons", "<ul>" + "".join(
                    f"<li>{link('../', f'comparisons/{c['slug']}.html', c['title'])}</li>"
                    for c in related_comps
                ) + "</ul>")
            )
        if related_guides:
            sidebar.append(
                ("Related guides", "<ul>" + "".join(
                    f"<li>{link('../', f'guides/{g['slug']}.html', g['title'])}</li>"
                    for g in related_guides
                ) + "</ul>")
            )
        body = f"""    {breadcrumbs('../', [('Home', 'index.html'), ('Reviews', 'reviews/index.html'), (p['name'], None)])}
    <div class="article-header">
      <p class="eyebrow">{e(cat['name'])}</p>
      <h1>{e(p['name'])} Review</h1>
      <p class="lead">{e(p['tagline'])}</p>
      <div class="meta-line"><span>Information checked {e(p['verification_date'])}</span><span>Pricing {'verified on official site' if p['pricing_verified'] else 'not verified — check official site'}</span></div>
    </div>

    <div class="article-layout">
      <article class="article-body">
        <h2>Introduction</h2>
        <p>{e(p['intro'])}</p>

        <h2>Main features</h2>
        <p>Features listed on the official product or pricing pages checked on {e(p['verification_date'])}:</p>
        <ul>
{features}
        </ul>

        <h2>Advantages and disadvantages</h2>
        <div class="two-col">
          <div class="list-box">
            <h3>Advantages</h3>
            <ul>
{pros}
            </ul>
          </div>
          <div class="list-box">
            <h3>Disadvantages and limits</h3>
            <ul>
{cons}
            </ul>
          </div>
        </div>

        <h2>Pricing information</h2>
        <div class="info-box">
          <p>{e(p['pricing_summary'])}</p>
          {pricing_warn}
          <p><strong>Verification date:</strong> {e(p['verification_date'])} · <strong>Source:</strong> {ext(p['pricing_source'], 'Official pricing page →')}</p>
          <p>Prices, currencies, taxes and plan limits can change. Always confirm on the official pricing page before subscribing.</p>
        </div>

        <h2>Who is it for?</h2>
        <p>{e(p['best_for'])}</p>

        <h2>Honest recommendation</h2>
        <p>{e(p['verdict'])}</p>
        <p class="button-row">{official_button}{affiliate_html}</p>

        <h2>How we researched this page</h2>
        <div class="warn-box">
          <p>This guide is based on publicly available information from official product pages checked on {e(p['verification_date'])}. We have <strong>not personally tested</strong> this product and we do not publish ratings or unverified claims. {e(SITE['affiliate_status'])}</p>
          <p>{link('../', 'disclosure.html', 'Read our full Affiliate Disclosure →')}</p>
        </div>
      </article>
      <div class="article-sidebar">
{sidebar_boxes('../', sidebar)}
      </div>
    </div>"""
        schema = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": f"{p['name']} Review",
            "description": p["tagline"],
            "datePublished": p["verification_date"],
            "dateModified": p["verification_date"],
            "publisher": {"@type": "Organization", "name": SITE["name"]},
            "mainEntityOfPage": BASE + "/" + path,
        }
        page(
            path,
            f"{p['name']} Review: Features, Pricing and Alternatives | {SITE['name']}",
            f"{p['tagline']}. Features, pros and cons, pricing verified {p['verification_date']}, and official link.",
            body,
            schema=schema,
        )


def build_guides():
    for g in GUIDES:
        path = f"guides/{g['slug']}.html"
        sections = []
        for section in g["sections"]:
            parts = [f"        <h2>{e(section['heading'])}</h2>"]
            for para in section.get("paragraphs", []):
                parts.append(f"        <p>{e(para)}</p>")
            if section.get("bullets"):
                parts.append("        <ul>")
                parts.extend(f"          <li>{e(item)}</li>" for item in section["bullets"])
                parts.append("        </ul>")
            sections.append("\n".join(parts))
        boxes = []
        if g.get("related_products"):
            boxes.append(
                ("Related reviews", "<ul>" + "".join(
                    f"<li>{link('../', f'reviews/{pid}.html', PROD_BY[pid]['name'])}</li>"
                    for pid in g["related_products"] if pid in PROD_BY
                ) + "</ul>")
            )
        if g.get("related_comparisons"):
            boxes.append(
                ("Related comparisons", "<ul>" + "".join(
                    f"<li>{link('../', f'comparisons/{cid}.html', COMP_BY[cid]['title'])}</li>"
                    for cid in g["related_comparisons"] if cid in COMP_BY
                ) + "</ul>")
            )
        boxes.append(("Stay informed", f"<p>{e(SITE['affiliate_status'])} {link('../', 'disclosure.html', 'Disclosure →')}</p>"))
        body = f"""    {breadcrumbs('../', [('Home', 'index.html'), ('Guides', 'guides/index.html'), (g['title'], None)])}
    <div class="article-header">
      <p class="eyebrow">Guide</p>
      <h1>{e(g['title'])}</h1>
      <div class="meta-line"><span>Published {e(g['date'])}</span><span>{e(SITE['name'])}</span></div>
    </div>
    <div class="article-layout">
      <article class="article-body">
        <p class="lead">{e(g['intro'])}</p>
{chr(10).join(sections)}
      </article>
      <div class="article-sidebar">
{sidebar_boxes('../', boxes)}
      </div>
    </div>"""
        schema = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": g["title"],
            "description": g["description"],
            "datePublished": g["date"],
            "dateModified": g["date"],
            "publisher": {"@type": "Organization", "name": SITE["name"]},
            "mainEntityOfPage": BASE + "/" + path,
        }
        page(path, f"{g['title']} | {SITE['name']}", g["description"], body, schema=schema)


def build_comparisons():
    for c in COMPARISONS:
        path = f"comparisons/{c['slug']}.html"
        rows = []
        for row in c["table"]:
            rows.append(
                "          <tr>" + "".join(f"<td>{e(cell)}</td>" for cell in row) + "</tr>"
            )
        sections = []
        for section in c["sections"]:
            sections.append(f"        <h2>{e(section['heading'])}</h2>")
            for para in section.get("paragraphs", []):
                sections.append(f"        <p>{e(para)}</p>")
        boxes = [
            (
                "Products compared",
                "<ul>" + "".join(
                    f"<li>{link('../', f'reviews/{pid}.html', PROD_BY[pid]['name'])}</li>"
                    for pid in c["products"] if pid in PROD_BY
                ) + "</ul>",
            ),
            ("More comparisons", "<ul>" + "".join(
                f"<li>{link('../', f'comparisons/{other['slug']}.html', other['title'])}</li>"
                for other in COMPARISONS if other["slug"] != c["slug"]
            ) + "</ul>"),
        ]
        body = f"""    {breadcrumbs('../', [('Home', 'index.html'), ('Comparisons', 'comparisons/index.html'), (c['title'], None)])}
    <div class="article-header">
      <p class="eyebrow">Comparison</p>
      <h1>{e(c['title'])}</h1>
      <div class="meta-line"><span>Checked {e(c['date'])}</span><span>Based on official product pages</span></div>
    </div>
    <div class="article-layout">
      <article class="article-body">
        <p class="lead">{e(c['intro'])}</p>
        <h2>Side-by-side overview</h2>
        <div class="table-wrap">
          <table>
            <thead><tr>{''.join(f'<th scope="col">{e(cell)}</th>' for cell in c['table'][0])}</tr></thead>
            <tbody>
{chr(10).join(rows[1:])}
            </tbody>
          </table>
        </div>
{chr(10).join(sections)}
        <h2>Our verdict</h2>
        <p>{e(c['verdict'])}</p>
        <div class="warn-box">
          <p>We have not personally tested these products and do not publish scores or ratings. Verify features, limits and prices on the official pages before subscribing. {e(SITE['affiliate_status'])}</p>
        </div>
      </article>
      <div class="article-sidebar">
{sidebar_boxes('../', boxes)}
      </div>
    </div>"""
        schema = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": c["title"],
            "description": c["description"],
            "datePublished": c["date"],
            "dateModified": c["date"],
            "publisher": {"@type": "Organization", "name": SITE["name"]},
            "mainEntityOfPage": BASE + "/" + path,
        }
        page(path, f"{c['title']} | {SITE['name']}", c["description"], body, schema=schema)


def build_static_pages():
    email = SITE["contact_email"]

    about = f"""    {breadcrumbs('', [('Home', 'index.html'), ('About Us', None)])}
    <div class="article-body">
      <h1>About {e(SITE['name'])}</h1>
      <p class="lead">{e(SITE['description'])}</p>
      <h2>What we do</h2>
      <p>We publish clear, structured guides to AI tools, software, SaaS products and digital services for readers in India and internationally. Our aim is to help you understand what a tool does, what it costs and who it suits before you spend time or money.</p>
      <h2>How we work</h2>
      <ul>
        <li>We check features and prices against official product websites and record the verification date.</li>
        <li>We state clearly when pricing could not be verified and link to the official pricing page.</li>
        <li>We do not publish invented prices, discounts, ratings, testimonials or affiliate links.</li>
        <li>We do not claim to have personally tested products we have only researched publicly.</li>
      </ul>
      <h2>Affiliate relationships</h2>
      <p>{e(SITE['affiliate_status'])} {link('', 'disclosure.html', 'Read our Affiliate Disclosure →')}</p>
      <h2>Get in touch</h2>
      <p>Questions, corrections or suggestions? {link('', 'contact.html', 'Visit our Contact page →')}</p>
    </div>"""
    page("about.html", f"About Us | {SITE['name']}", "Learn how AI Tool Explorer researches and publishes honest guides to AI tools and digital services.", about)

    placeholder = (
        '<div class="placeholder-note"><strong>Placeholder contact address:</strong> '
        f"<code>{e(email)}</code> is a placeholder and must be replaced with a real "
        "contact email before the site is used for public enquiries.</div>"
        if SITE.get("contact_email_is_placeholder") else ""
    )
    contact = f"""    {breadcrumbs('', [('Home', 'index.html'), ('Contact Us', None)])}
    <div class="article-body">
      <h1>Contact Us</h1>
      <p class="lead">Have a question, a correction, or a product you would like us to research? Write to us.</p>
      {placeholder}
      <h2>Email</h2>
      <p>{ext('mailto:' + email, email)}</p>
      <h2>What to include</h2>
      <ul>
        <li>The product name and official link, if you are suggesting a tool.</li>
        <li>The page URL if you are reporting an outdated price or broken link.</li>
        <li>A short description of the correction or question.</li>
      </ul>
      <h2>Response expectations</h2>
      <p>This is a small independent site. We cannot guarantee a reply time, and we cannot provide individual product support or financial advice. For account, billing or technical issues, please contact the product's official support team.</p>
    </div>"""
    page("contact.html", f"Contact Us | {SITE['name']}", "How to contact AI Tool Explorer with questions, corrections or product suggestions.", contact)

    privacy = f"""    {breadcrumbs('', [('Home', 'index.html'), ('Privacy Policy', None)])}
    <div class="article-body">
      <h1>Privacy Policy</h1>
      <p class="lead">Last updated {e(DATE)}.</p>
      <h2>What this website collects</h2>
      <p>This website is a static HTML site hosted on GitHub Pages. It does not run its own user accounts, forms, cookies or analytics scripts, and we do not collect personal information directly through the site.</p>
      <h2>External links</h2>
      <p>Our pages link to official product websites. When you follow an external link, that provider's own privacy policy, cookies and terms apply. We are not responsible for how third-party websites handle your data.</p>
      <h2>Emails you send us</h2>
      <p>If you choose to email us, we use your message only to reply to your enquiry or correct our content. Do not send passwords, bank details or sensitive personal information.</p>
      <h2>Future changes</h2>
      <p>If we later add analytics, a newsletter or affiliate links, we will update this page and clearly disclose those features before or when they go live.</p>
      <h2>Contact</h2>
      <p>{link('', 'contact.html', 'Contact page →')} ({e(email)}{' — placeholder address' if SITE.get('contact_email_is_placeholder') else ''}).</p>
    </div>"""
    page("privacy.html", f"Privacy Policy | {SITE['name']}", "How AI Tool Explorer handles privacy, external links and contact emails.", privacy)

    terms = f"""    {breadcrumbs('', [('Home', 'index.html'), ('Terms and Conditions', None)])}
    <div class="article-body">
      <h1>Terms and Conditions</h1>
      <p class="lead">Last updated {e(DATE)}.</p>
      <h2>Informational purpose</h2>
      <p>{e(SITE['name'])} publishes general information and educational guides about software and digital services. Content is not professional, legal, financial or tax advice.</p>
      <h2>Prices and product claims</h2>
      <p>Prices, plans, features and availability change often and vary by region. We record a verification date on product pages, but we cannot guarantee that information stays current. Always confirm details on the official product website before buying.</p>
      <h2>No personal testing claims</h2>
      <p>Unless explicitly stated, reviews are based on publicly available official information and are not hands-on tests, scores or endorsements from personal use.</p>
      <h2>External websites</h2>
      <p>Links to third-party websites are provided for convenience. We do not control those sites and are not responsible for their content, billing or support.</p>
      <h2>Content use</h2>
      <p>You may read and share links to our pages for personal, non-commercial use. Please do not copy whole articles or present our content as your own.</p>
      <h2>Contact</h2>
      <p>Questions about these terms? {link('', 'contact.html', 'Contact us →')}.</p>
    </div>"""
    page("terms.html", f"Terms and Conditions | {SITE['name']}", "Terms for using AI Tool Explorer guides and product information.", terms)

    disclosure = f"""    {breadcrumbs('', [('Home', 'index.html'), ('Affiliate Disclosure', None)])}
    <div class="article-body">
      <h1>Affiliate Disclosure</h1>
      <p class="lead">Last updated {e(DATE)}.</p>
      <div class="info-box">
        <h2>Current status: no affiliate links</h2>
        <p>{e(SITE['affiliate_status'])} Every product link on this website currently points to the product's official website.</p>
      </div>
      <h2>What may happen in the future</h2>
      <p>We may apply to legitimate software and SaaS referral or affiliate programmes. If a programme is approved and an affiliate link is added, we will:</p>
      <ul>
        <li>Clearly label affiliate links on the relevant page.</li>
        <li>Explain that we may earn a commission at no extra cost to you, when that is accurate for the programme.</li>
        <li>Keep editorial decisions independent of commissions.</li>
        <li>Never invent affiliate links, prices, discounts or personal testing claims.</li>
      </ul>
      <h2>How we choose products</h2>
      <p>Products are selected to help readers understand useful tools, based on information available on official websites. We publish pros, cons, limits and verification dates so you can make your own decision.</p>
      <h2>Questions</h2>
      <p>{link('', 'contact.html', 'Contact us →')} if you have a question about a link or disclosure.</p>
    </div>"""
    page("disclosure.html", f"Affiliate Disclosure | {SITE['name']}", "Current affiliate status and how AI Tool Explorer will disclose future affiliate relationships.", disclosure)

    not_found = f"""    <section class="notice">
      <h1>Page not found (404)</h1>
      <p>The page you requested does not exist or has moved.</p>
      <p>{link('', 'index.html', 'Return to the homepage →')} · {link('', 'categories/index.html', 'Browse categories →')}</p>
    </section>"""
    page("404.html", f"Page Not Found | {SITE['name']}", "The requested page was not found.", not_found)


def build_seo_files():
    lines = [
        "<?xml version=\"1.0\" encoding=\"UTF-8\"?>",
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for path, _, _ in PAGES:
        lines.append("  <url>")
        lines.append(f"    <loc>{e(BASE + '/' + path)}</loc>")
        lines.append(f"    <lastmod>{e(DATE)}</lastmod>")
        lines.append("  </url>")
    lines.append("</urlset>")
    write("sitemap.xml", "\n".join(lines) + "\n")

    write(
        "robots.txt",
        f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n",
    )

    index = [
        {
            "title": title,
            "url": BASE + "/" + path,
            "description": description,
            "type": path.split("/")[0].replace(".html", ""),
        }
        for path, title, description in PAGES
    ]
    write("data/search-index.json", json.dumps(index, indent=2, ensure_ascii=False) + "\n")


def main():
    build_home()
    build_index_pages()
    build_categories()
    build_reviews()
    build_guides()
    build_comparisons()
    build_static_pages()
    build_seo_files()
    print(f"Built {len(PAGES)} HTML pages, sitemap.xml, robots.txt and search index.")


if __name__ == "__main__":
    main()
