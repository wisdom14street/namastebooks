# namastebooks.com
Spiritual, metaphysical and philosophy bookstore for Namaste Bookshop (Wealth Edge Ventures Inc.). Static site on GitHub Pages, rebuilt daily from the namastebookshop.com public catalog by `.github/workflows/deploy.yml`. Checkout uses Shopify cart permalinks on namastebookshop.com with `attributes[Storefront]=Namaste Books`.
- `site/sitecopy.py`, `site/bookcls.py`: shelves, book detection and all copy. `site/p2site.py`: visit/pickup copy. `site/theme.css`: look.
- Build locally: `python3 scripts/fetch.py && python3 scripts/build.py --preview`

## Title and author cleanup (Phase 1.3)
- `site/catalog_cleanup.py` runs inside the build (from `sitecopy.category`) on every book: pulls an author out of a "By Name" title tail, repairs dirty author fields (empty, shelf name, "By " prefix, digits, bad length), and tidies title formatting. It makes no network calls and never touches handle, url, sku, isbn or variant ids.
- Authors that the title does not carry come from `site/isbn_authors.json` (ISBN to author). Only entries with `"status": "ok"` are used; `review` and `unresolved` entries show no author line. Fill it with `python3 scripts/refresh_isbn_authors.py` (manual, Google Books then Open Library, never in deploy; set `GOOGLE_BOOKS_API_KEY` in the environment, never commit the key), then review the diff before committing. Books without an ISBN may be stored under `by_handle` after a title search.
- A book with no author shows no author line; the shelf name is never shown in its place.
- `scripts/test_cleanup.py` is the QA gate in `deploy.yml` (empty or short titles, category words as author). It writes `data/catalog_cleanup_diff.csv` with every book changed that day.
