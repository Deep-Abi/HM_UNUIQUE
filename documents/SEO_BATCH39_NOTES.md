# SEO Batch 39 notes

Scope: homepage brand signals, crawlable product groups, Download Centre indexing, animation fallback. Nothing here promises or forces any Google ranking, search-result order or sitemap order.

## What changed in the code (generator: build_pages.py)
- Homepage: one permanent H1 ("Electrical, Hardware & Industrial Supplies in Chennai") in an intro band under the hero. Carousel slide titles are now H2. The intro names HM UNIQUE Technology Enterprises, George Town, Chennai and the five categories; it makes no delivery, certification, stock or dealership claims.
- Homepage title: `HM UNIQUE | Electrical, Hardware & Industrial Supplies in Chennai` (was `HM UNIQUE | Industrial Supplies in Chennai`). Description unchanged. OG, Twitter and WebPage schema read from the same value.
- Category pages: all 7 product groups (63 products) are in the initial HTML as `div.catalog-panel` blocks (id = group key, so `#group-key` links still work). Inactive panels carry `hidden` when JS is on; `css/noscript.css` (linked in `<noscript>`) shows every group and hides the tab strip when JS is off. Product JSON-LD now lists all 63 products.
- Download Centre: `robots_noindex` page flag adds `<meta name="robots" content="noindex, follow">`, keeps its canonical, and drops it from sitemap.xml.
- Scroll animations: content is visible by default. `js/animations.js` adds `.is-pending` only to below-the-fold elements after IntersectionObserver is created; a 3 s watchdog and a try/catch reveal everything if it never reports or throws.

## Download Centre: why noindex and how to undo it
The page lists draft/placeholder documents (the catalogue PDFs are placeholders awaiting approval). `noindex, follow` affects the HTML page only. It is not blocked in robots.txt (a blocked page could not be crawled to see the noindex).
To restore indexing once documents are approved: in build_pages.py delete the `"robots_noindex": True` line from the Download Centre entry in `PAGES`, run `python3 build_pages.py`, redeploy.

## PDF indexing (separate concern, NOT changed)
The PDFs under `/assets/catalogue/` are separate URLs; the HTML noindex does not cover them. If the placeholders should stay out of search, add this to `_headers` (not applied; owner decision):

    /assets/catalogue/*
      X-Robots-Tag: noindex

Remove the rule when the final documents are approved.

## Pending dashboard / Search Console actions (not done by this batch)
- Apex to www redirect (path and query preserved): see SECURITY_HEADERS_AND_DEPLOY.md. Not applied.
- Search Console, after deployment: URL Inspection on `https://www.hmunique.com/`; check the Google-selected canonical and the rendered HTML (H1, intro text); submit sitemap.xml; request indexing for the homepage and the five category pages.
