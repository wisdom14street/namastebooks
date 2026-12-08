# namastebooks.com
Spiritual, metaphysical and philosophy bookstore for Namaste Bookshop (Wealth Edge Ventures Inc.). Static site on GitHub Pages, rebuilt daily from the namastebookshop.com public catalog by `.github/workflows/deploy.yml`. Checkout uses Shopify cart permalinks on namastebookshop.com with `attributes[Storefront]=Namaste Books`.
- `site/sitecopy.py`, `site/bookcls.py`: shelves, book detection and all copy. `site/p2site.py`: visit/pickup copy. `site/theme.css`: look.
- Build locally: `python3 scripts/fetch.py && python3 scripts/build.py --preview`

## Title and author cleanup (Phase 1.3)
- `site/catalog_cleanup.py` runs inside the build (from `sitecopy.category`) on every book: pulls an author out of a "By Name" title tail, repairs dirty author fields (empty, shelf name, "By " prefix, digits, bad length), and tidies title formatting. It makes no network calls and never touches handle, url, sku, isbn or variant ids.
- Authors that the title does not carry come from `site/isbn_authors.json` (ISBN to author). Only entries with `"status": "ok"` are used; `review` and `unresolved` entries show no author line. Fill it with `python3 scripts/refresh_isbn_authors.py` (manual, Google Books then Open Library, never in deploy; set `GOOGLE_BOOKS_API_KEY` in the environment, never commit the key), then review the diff before committing. Books without an ISBN may be stored under `by_handle` after a title search.
- A book with no author shows no author line; the shelf name is never shown in its place.
- `scripts/test_cleanup.py` is the QA gate in `deploy.yml` (empty or short titles, category words as author). It writes `data/catalog_cleanup_diff.csv` with every book changed that day.

## Reading-list landing pages
- `site/landing_pages.py` defines extra reading lists that cut across the shelves (for example zodiac-sign books, Vedic astrology, pocket editions, yearly calendars). Each has a hand-written intro and a rule over the title, tags and shelf. A list is published only while at least 12 in-stock cards match.
- The build tags each card with the lists it belongs to (`l` in `dist/data/catalog.json`), and the page filter in `src/assets/site.js` reads that tag, so the count, "show more" and filters agree.
- The yearly calendar list follows next year's editions from August. Its URL stays the same.
- Each new list has a one-sentence intro above the books and an "about this list" block under the grid. Together they are 120 to 250 words of original copy, and `scripts/test_shelves.py` fails if a list falls outside that range.
- Links: the home page "Reading lists" row, a "Reading lists" block on `/shelves/`, and a "Keep browsing" block under each new list. Every new list is in `sitemap.xml`.
- `scripts/test_shelves.py` checks the rules (books that must be on or off each list), the path format, intro length and similarity, and the calendar year.
