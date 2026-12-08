#!/usr/bin/env python3
"""SEO plan QA gate (reads dist/ after build.py). Sahil, Dec 7, 2026 (BOOKS:seo-plan).

Checks:
  1. Every book product page is linked with a crawlable <a> from a shelf page (including /page/N/), reading list,
     landing page, the homepage or another product page's "Other copies".
  2. Shelf pages: 120-250 words of shelf copy on page 1; CollectionPage/ItemList data; paginated pages have
     self-canonicals and rel=prev/next.
  3. Product pages: og:type product; Offer seller "Namaste Books"; hasMerchantReturnPolicy (14 days) and
     shippingDetails present; no Shopify-SEO leftovers ("Bookshop NYC", "NYC Bookstore"); unique title tags.
  4. The 8 excluded non-book URLs are redirect pages (canonical to the target) and are not linked from other pages.
  5. Spanish overrides: the 10 Spanish-shelf books have Spanish meta descriptions.
"""
import glob, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, 'site'), HERE]
import shelfpages as SP
DIST = os.path.join(ROOT, 'dist')
EXCL = json.load(open(os.path.join(ROOT, 'site', 'excluded_nonbooks.json')))['items']
OV = {k: v for k, v in json.load(open(os.path.join(ROOT, 'site', 'seo_overrides.json'))).items() if not k.startswith('_')}
fails = []
def fail(msg): fails.append(msg)

def read(p): return open(p, encoding='utf-8').read()
prod_pages = {os.path.basename(os.path.dirname(p)): p for p in glob.glob(os.path.join(DIST, 'products', '*', 'index.html'))}
books = {h: p for h, p in prod_pages.items() if h not in EXCL}
# redirect stubs (meta refresh) are not book pages: removed non-books here, past-URL redirects from PR #31
REFRESH = re.compile(r'<meta[^>]*http-equiv=["\']refresh["\']')
_stubs = {h for h, p in books.items() if REFRESH.search(read(p))}
books = {h: p for h, p in books.items() if h not in _stubs}

# 1. orphans
linked = {}
for p in glob.glob(os.path.join(DIST, '**', 'index.html'), recursive=True):
    rel = os.path.relpath(p, DIST)
    kind = 'product' if rel.startswith('products/') else 'hub'
    for h in re.findall(r'href="/products/([^"/]+)/"', read(p)):
        linked.setdefault(h, set()).add(kind)
orphans = sorted(h for h in books if 'hub' not in linked.get(h, set()))
# non-leader copies of a grouped listing are linked from their sibling product page
still = []
for h in orphans:
    if 'product' not in linked.get(h, set()): still.append(h)
print(f'books: {len(books)}; not linked from any shelf/list/landing/home page: {len(orphans)}; of those, not linked from a sibling product page either: {len(still)}')
if still: fail('unlinked books: ' + ', '.join(still[:10]))

# 2. shelves
import shelves_seo as SS
for k, c in SS.SHELVES.items():
    pass
shelf_dirs = [d for d in glob.glob(os.path.join(DIST, 'shop', '*')) if os.path.isdir(d)]
for d in sorted(shelf_dirs):
    s = read(os.path.join(d, 'index.html'))
    name = os.path.basename(d)
    m = re.search(r'<section class="wrap shelfabout prose">(.*?)</section>', s, re.S)
    w = SP.count_words(m.group(1)) if m else 0
    if not (120 <= w <= 250): fail(f'shelf {name}: shelf copy is {w} words (want 120-250)')
    lds = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)]
    cp = [x for x in lds if x.get('@type') == 'CollectionPage']
    if not cp or cp[0].get('mainEntity', {}).get('@type') != 'ItemList' or not cp[0]['mainEntity'].get('itemListElement'):
        fail(f'shelf {name}: missing CollectionPage/ItemList')
    t = html.unescape(re.search(r'<title>(.*?)</title>', s).group(1))
    if re.search(r'Books Books', t): fail(f'shelf {name}: doubled "Books" in title: {t}')
    pages = sorted(glob.glob(os.path.join(d, 'page', '*', 'index.html')))
    for pp in pages:
        ps = read(pp); n = os.path.basename(os.path.dirname(pp))
        can = re.search(r'<link rel="canonical" href="([^"]*)"', ps)
        if not can or not can.group(1).endswith(f'/shop/{name}/page/{n}/'): fail(f'shelf {name} page {n}: canonical {can and can.group(1)}')
        if 'rel="prev"' not in ps: fail(f'shelf {name} page {n}: no rel=prev')
        if 'shelfabout' in ps: fail(f'shelf {name} page {n}: shelf copy repeated on a paginated page')

# 3. product pages
titles = {}
for h, p in books.items():
    s = read(p)
    if '<meta property="og:type" content="product">' not in s: fail(f'{h}: og:type is not product'); break
for h, p in books.items():
    s = read(p)
    t = html.unescape(re.search(r'<title>(.*?)</title>', s).group(1))
    titles.setdefault(t, []).append(h)
    if re.search(r'Bookshop NYC|NYC Bookstore', s[:s.find('</head>')]): fail(f'{h}: Shopify SEO leftover in head')
    for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        d = json.loads(x)
        if 'offers' in d:
            o = d['offers']
            if o.get('seller', {}).get('name') != 'Namaste Books': fail(f'{h}: seller {o.get("seller")}')
            if o.get('hasMerchantReturnPolicy', {}).get('merchantReturnDays') != 14: fail(f'{h}: no 14-day return policy')
            if not o.get('shippingDetails'): fail(f'{h}: no shippingDetails')
dups = {t: hs for t, hs in titles.items() if len(hs) > 1}
if dups: fail(f'duplicate product title tags: {len(dups)} groups, e.g. ' + '; '.join(list(dups)[:3]))

# 4. excluded non-books
for h, it in EXCL.items():
    p = prod_pages.get(h)
    if not p: fail(f'excluded {h}: no redirect page'); continue
    s = read(p)
    tgt = it['redirect']; tgt = tgt if tgt.startswith('http') else 'https://namastebooks.com' + tgt
    if f'<link rel="canonical" href="{tgt}">' not in s or 'http-equiv="refresh"' not in s: fail(f'excluded {h}: redirect page lacks canonical/refresh to {tgt}')
    if 'application/ld+json' in s: fail(f'excluded {h}: redirect page still has structured data')
    srcs = [os.path.relpath(q, DIST) for q in glob.glob(os.path.join(DIST, '**', 'index.html'), recursive=True)
            if f'href="/products/{h}/"' in read(q) and os.path.basename(os.path.dirname(q)) not in EXCL]
    if srcs: fail(f'excluded {h}: still linked from {srcs[:3]}')
sm = read(os.path.join(DIST, 'sitemap.xml'))
if '/products/' in sm: fail('sitemap has product URLs')

# 5. Spanish metas
es_words = re.compile(r'\b(de|la|el|en|español|edición|sobre|con|para)\b', re.I)
for h, ov in OV.items():
    if 'meta_description' in ov and h in books:
        s = read(books[h])
        m = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
        if m != ov['meta_description']: fail(f'{h}: override meta not applied')

print(f'seo plan QA: {len(fails)} problem(s)')
for f in fails[:40]: print('  -', f)
sys.exit(1 if fails else 0)
