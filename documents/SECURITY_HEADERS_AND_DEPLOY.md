# Security headers, clean URLs and Cloudflare Pages deployment (Batch 37)

Observed live on 2026-12-08 (read through the built-in browser; `*.hmunique.com` is not reachable from the cloud sandbox). Re-check after every deploy.

## 1. Observed live behaviour (before this batch)
| Check | Result |
|---|---|
| `/pages/about.html` | **308** to `/pages/about` (final URL 200). Same for every page; `/index.html` -> `/`; `/404.html` -> `/404` |
| `/pages/about` | 200 (this is the real, indexable URL) |
| `http://www.hmunique.com/...` and `http://hmunique.com/...` | redirect to HTTPS (no loop) |
| `https://hmunique.com/...` (apex) | **200, serves the full site itself - no redirect to www.** Both hosts are live duplicates; canonicals point at www |
| Unknown URL | 404 |
| Response headers on pages and assets | only `Referrer-Policy: strict-origin-when-cross-origin`, `X-Content-Type-Options: nosniff`, `Access-Control-Allow-Origin: *`. **No HSTS, no CSP, no X-Frame-Options** |
| `/_headers` | 404 (not published today) |

So before this batch every sitemap URL, canonical, `og:url` and internal link pointed at a **redirecting** `.html` URL.

## 2. What changed in the repo
- `build_pages.py` now emits clean URLs everywhere: canonicals, `og:url`, JSON-LD, sitemap, and every internal `href` (`clean_href` / `clean_urls`). Files are still written as `*.html`.
- `site.webmanifest` `start_url` is `/`.
- New `_headers` (headers below), `scripts/build-dist.sh` (publishes `_headers`), `scripts/dev_server.py` (local preview with Pages-style clean URLs; plain `python -m http.server` cannot resolve `/pages/about`).
- No `_redirects` file is needed: Pages already 308s `.html` -> clean URL, and adding a rule would risk a loop.

## 3. `_headers` contents and why
- `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin` - same as today's defaults, made explicit.
- `X-Frame-Options: DENY` - the site is never meant to be framed (the Maps iframe is *inside* our page, unaffected).
- `Strict-Transport-Security: max-age=31536000` - **no `includeSubDomains`, no `preload`.** Do not add either until every subdomain (mail, webmail, MX-related hosts, any other record in the zone) is confirmed to work over HTTPS. HSTS is sent on both `www` and the apex because Pages serves both. If you also enable HSTS in the Cloudflare dashboard (SSL/TLS > Edge Certificates), remove one of the two so the header is not duplicated.
- `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()` - the site uses none of these.
- `Content-Security-Policy-Report-Only` (does NOT block anything yet):
  - `default-src 'self'`; `script-src 'self'` (one module script, no inline scripts, no inline handlers; JSON-LD blocks are data, not executed)
  - `style-src 'self' https://fonts.googleapis.com https://cdnjs.cloudflare.com` (Google Fonts CSS, Font Awesome CSS; no inline `<style>` or `style=` attributes exist in generated HTML)
  - `font-src 'self' https://fonts.gstatic.com https://cdnjs.cloudflare.com`
  - `img-src 'self' data:`
  - `connect-src 'self' https://hm-unuique.hmunitecenterprises02.workers.dev` (the enquiry Worker from `js/enquiry-config.js`. **If the endpoint ever changes - custom domain, renamed Worker - update this line in the same commit.**)
  - `frame-src https://www.google.com` (Contact-page map embed)
  - `manifest-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'`

### Tested locally (Chromium, mocked endpoint, no real request)
All 12 pages, quote modal, drawer, category tabs and a mocked Contact submission loaded with the CSP as **report-only** and again **enforced**: 0 violations, forms still showed success and sent exactly one (mocked) POST. Limits: the real Google Maps frame and the real Google Fonts/Font Awesome hosts are unreachable from the sandbox (fonts/icons were served from local copies; font URLs are allowed by `font-src`), so those are confirmed only by the policy text, not by a live load.

### Promote CSP to enforcing (after deploy)
1. Deploy; open every page, open the quote modal, submit the Contact and Quote forms once, open the map, with DevTools Console open. Look for "Content Security Policy" messages.
2. Optional: add a `report-uri`/`report-to` endpoint to collect real-world violations for a week.
3. When clean, rename the header in `_headers` to `Content-Security-Policy` and redeploy.

## 4. Cloudflare Pages build settings (required, otherwise `_headers` is NOT published)
Project > Settings > Builds & deployments (Pages project that serves www.hmunique.com):

| Setting | Value |
|---|---|
| Framework preset | None |
| Root directory (advanced) | *leave empty* (repository root; `scripts/build-dist.sh` finds the root itself) |
| Build command | `bash scripts/build-dist.sh` |
| Build output directory | `dist` |
| Environment variables | none needed (no secrets in the site build) |

The build only copies files; it does not run Python or Node. `build_pages.py` is a developer step: run it locally and commit the regenerated HTML (it is not run by Cloudflare).
If you prefer to keep your existing command, append `&& cp _headers dist/_headers` instead (not recommended: it cannot exclude backend/ and documents/).

What `scripts/build-dist.sh` puts in `dist/` (verified 2026-12-08 by running it): `index.html`, `404.html`, `sitemap.xml`, `robots.txt`, `site.webmanifest`, `browserconfig.xml`, `_headers`, and the folders `assets`, `css`, `js`, `pages` (1,143 files after Batch 38). It deletes `README.txt` and `.gitkeep` placeholders. It deliberately does NOT copy `backend/` (Worker source), `documents/`, `scripts/`, `build_pages.py`, `product_data.py`, `product_images.py`, `.git*`, `.claude`, `.vscode`, `LICENSE`, `README.md`. `dist/` is in `.gitignore`.
Note: the supplied logo/icon master artwork (`assets/logo/icon/`, `assets/logo/logo/`, about 5 MB, not referenced by any page) stays in the repository for regeneration but `build-dist.sh` no longer publishes it (Batch 38). `assets/logo/web/` (the derivatives the site uses) is published.

Verify after deploy: `https://www.hmunique.com/_headers` should 404 (it is consumed, not served) while response headers on `/` include `strict-transport-security`, `x-frame-options`, `content-security-policy-report-only`.

## 5. Apex -> www redirect (NOT applied; DNS and dashboard untouched)
Do this only after the Batch 37 deploy is live and www is confirmed as the chosen host.
1. Cloudflare dashboard > hmunique.com zone > Rules > Redirect Rules > Create rule (use the "Redirect from root to WWW" template or the custom rule below).
2. Name: `apex-to-www`. When incoming requests match: Custom filter expression, Field **Hostname**, operator **equals**, value `hmunique.com` (expression: `(http.host eq "hmunique.com")`).
3. Then: **Dynamic** redirect, expression `concat("https://www.hmunique.com", http.request.uri.path)`; status code **301**; tick **Preserve query string** (this appends `?...` unchanged; do not also put the query in the expression or it will be doubled).
4. The apex DNS record must stay **proxied** (orange cloud) or the rule never runs. Do not edit DNS.
5. Deploy the rule, then test (expect a single 301, then 200, no loop):
   - `curl -sI "https://hmunique.com/pages/about?x=1"` -> `301`, `location: https://www.hmunique.com/pages/about?x=1`
   - `curl -sI https://hmunique.com/` -> `location: https://www.hmunique.com/`
   - `curl -sI http://hmunique.com/pages/contact` -> ends at `https://www.hmunique.com/pages/contact` (HTTP->HTTPS may add one hop)
   - `curl -sIL https://www.hmunique.com/pages/about` -> single 200.
6. Keep the apex in the enquiry Worker's `ALLOWED_ORIGINS` until the redirect is tested.
7. Roll back by disabling the rule (instant). Then in Search Console add/verify the apex as a Domain property so the move is visible.
Do not also configure the same redirect as a Pages custom-domain redirect or a `_redirects` rule (double rules cause loops).

Other dashboard items (yours):
- Optional: keep the `hm-unuique.pages.dev` preview host out of search (`_headers` host block with `X-Robots-Tag: noindex`; project name from `ALLOWED_ORIGINS`, unverified).
- Check Web Analytics / Worker logging settings (needed by the Privacy Policy owner decisions).
- Search Console: after deploy, submit `https://www.hmunique.com/sitemap.xml` and request re-crawl; old `.html` URLs drop as the 308s are followed.
If you also enable HSTS in the dashboard (SSL/TLS > Edge Certificates), remove one of the two so it is not duplicated.

## 5b. After deployment: what only a live check can confirm
CSP stays **Report-Only** (nothing is blocked). Not verifiable from the sandbox, so check on the live site with DevTools Console open:
- Google Fonts and Font Awesome from their real CDNs load and are not reported;
- the Contact-page Google Maps iframe loads (`frame-src https://www.google.com`);
- one **real** enquiry from the Contact page and one from the Quote modal reach the Worker (`connect-src`), the success state appears, and the email arrives (do this once, deliberately, by the owner);
- response headers on `/`, a page, an image and a PDF (`curl -I`), HSTS only on HTTPS, no duplicated HSTS;
- `.html` URLs 308 to clean URLs, canonicals equal the final URL, `/404` still noindex;
- no CSP messages on any of the 12 pages, the drawer, quote modal, category tabs, catalogue downloads.
Only then rename `Content-Security-Policy-Report-Only` to `Content-Security-Policy` (separate batch).

## 6. Findings NOT reproducible from here
- "16 internal URLs with no response", "1 internal 4xx", "6 pages without canonicals": see the issue table in the Batch 37 report. All 630 product image files (AVIF+JPG), the page assets and the five catalogue PDFs returned 200 live; the only 404s were URLs that do not exist in the repo. Needed: the crawler's *Internal > No Response* and *Response Codes > Client Error* exports.
