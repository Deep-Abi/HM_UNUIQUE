#!/usr/bin/env bash
# Cloudflare Pages build step: copy only the publishable site into ./dist (Batch 37).
# Build command:  bash scripts/build-dist.sh     Build output directory:  dist
# Not published on purpose: backend/ (Worker source), documents/, scripts/, build_pages.py,
# product_data.py, product_images.py, .git*, .claude, .vscode, LICENSE, README.md.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf dist
mkdir -p dist
for f in index.html 404.html sitemap.xml robots.txt site.webmanifest browserconfig.xml _headers; do
  cp "$f" "dist/$f"
done
[ -f _redirects ] && cp _redirects dist/_redirects   # optional; none is needed today
for d in assets css js pages; do
  cp -R "$d" "dist/$d"
done
# internal notes / placeholders inside dist are not part of the website
find dist \( -name README.txt -o -name .gitkeep \) -type f -delete
# supplied logo/icon master artwork (not referenced by any page; the site uses assets/logo/web/ derivatives).
# Masters stay in the repository for future regeneration but are not published.
rm -rf dist/assets/logo/icon dist/assets/logo/logo
# fail the build rather than silently deploying without the headers file
test -f dist/_headers && test -f dist/index.html && test -f dist/404.html
echo "dist ready: $(find dist -type f | wc -l) files"
