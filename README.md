# namastebooks.com
Spiritual, metaphysical and philosophy bookstore for Namaste Bookshop (Wealth Edge Ventures Inc.). Static site on GitHub Pages, rebuilt daily from the namastebookshop.com public catalog by `.github/workflows/deploy.yml`. Checkout uses Shopify cart permalinks on namastebookshop.com with `attributes[Storefront]=Namaste Books`.
- `site/sitecopy.py`, `site/bookcls.py`: shelves, book detection and all copy. `site/p2site.py`: visit/pickup copy. `site/theme.css`: look.
- Build locally: `python3 scripts/fetch.py && python3 scripts/build.py --preview`

## Title and author cleanup (Phase 1.3)
- `site/catalog_cleanup.py` runs inside the build (from `sitecopy.category`) on every book: pulls an author out of a "By Name" title tail, repairs dirty author fields (empty, shelf name, "By " prefix, digits, bad length), and tidies title formatting. It makes no network calls and never touches handle, url, sku, isbn or variant ids.
- Authors that the title does not carry come from `site/isbn_authors.json` (ISBN to author). Only entries with `"status": "ok"` are used; `review` and `unresolved` entries show no author line. Fill it with `python3 scripts/refresh_isbn_authors.py` (manual, Google Books then Open Library, never in deploy; set `GOOGLE_BOOKS_API_KEY` in the environment, never commit the key), then review the diff before committing. Books without an ISBN may be stored under `by_handle` after a title search.
- A book with no author shows no author line; the shelf name is never shown in its place.
- `scripts/test_cleanup.py` is the QA gate in `deploy.yml` (empty or short titles, category words as author). It writes `data/catalog_cleanup_diff.csv` with every book changed that day.

## Product canonicals point to namastebookshop.com
- Decision (Sahil, Dec 7, 2026): namastebookshop.com ranks in Google for book product pages. Each namastebooks.com product page sets `rel=canonical` and `og:url` to `https://namastebookshop.com/products/<same handle>`, and the Product JSON-LD `url` and `offers.url` use the same URL. Product URLs are left out of `sitemap.xml`; shelves, authors, reading lists and other pages stay. Product pages stay live and are not noindexed.
- A handle whose namastebookshop.com page returns 404 goes in `site/canonical_self_handles.json`; that page keeps a self-canonical and stays in the sitemap. Checked Dec 7, 2026: none (all 3,342 handles are in the namastebookshop.com product sitemaps).
- `scripts/test_canonical.py` runs after the build in `deploy.yml` and fails the deploy if a product canonical or og:url is wrong, the Product JSON-LD disagrees, a product page is noindex, or the sitemap lists a product URL.
