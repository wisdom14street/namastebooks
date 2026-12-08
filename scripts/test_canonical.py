#!/usr/bin/env python3
"""Cross-domain canonical check (Sahil, Dec 7, 2026: namastebookshop.com ranks for book product pages).

Reads the built site in dist/ (run after scripts/build.py), then fails if any product page's rel=canonical or og:url does not point to
https://namastebookshop.com/products/<same handle>, if the Product JSON-LD url / offers.url disagree with that canonical,
if a product page is noindex, or if sitemap.xml still lists product URLs. Handles listed in
site/canonical_self_handles.json (404 on namastebookshop.com) must keep a self-canonical and stay in the sitemap.
"""
import os, sys, re, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://namastebooks.com'
SHOP = 'https://namastebookshop.com/products/'
FAILS = []
def fail(m): FAILS.append(m)

try:
    d = json.load(open(os.path.join(ROOT, 'site', 'canonical_self_handles.json')))
    SELF = set(d.get('handles', []) if isinstance(d, dict) else d)
except Exception:
    SELF = set()

out = os.path.join(ROOT, 'dist')
if not os.path.isdir(os.path.join(out, 'products')):
    sys.exit('dist/ not found: run python3 scripts/build.py first')
pdir = os.path.join(out, 'products')
handles = sorted(h for h in os.listdir(pdir) if os.path.exists(os.path.join(pdir, h, 'index.html')))
# Redirect stubs (PR #31 adds them for sold-out books and removed DVDs) carry <meta http-equiv="refresh"> and a canonical
# pointing at their replacement page. They are not product pages, so they are skipped here.
_all = handles
handles = [h for h in _all if not re.search(r'<meta[^>]*http-equiv=["\']refresh["\']', open(os.path.join(pdir, h, 'index.html'), encoding='utf-8').read(), re.I)]
n_stubs = len(_all) - len(handles)
sm = open(os.path.join(out, 'sitemap.xml')).read()
sm_products = set(re.findall(r'<loc>[^<]*/products/([^/<]+)/</loc>', sm))
n_shop = 0
for h in handles:
    s = open(os.path.join(pdir, h, 'index.html')).read()
    want = f'{SITE}/products/{h}/' if h in SELF else f'{SHOP}{h}'
    can = re.findall(r'<link rel="canonical" href="([^"]*)"', s)
    og = re.findall(r'<meta property="og:url" content="([^"]*)"', s)
    if can != [want]: fail(f'{h}: canonical {can} != {want}')
    if og != [want]: fail(f'{h}: og:url {og} != {want}')
    if re.search(r'<meta name="robots"[^>]*noindex', s) and '--preview' not in sys.argv: fail(f'{h}: product page is noindex')
    for l in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        o = json.loads(l)
        t = o.get('@type'); t = t if isinstance(t, list) else [t]
        if 'Product' in t:
            if o.get('url') != want: fail(f'{h}: Product JSON-LD url {o.get("url")} != canonical {want}')
            off = o.get('offers') or {}
            if isinstance(off, dict) and off.get('url') and off.get('url') != want: fail(f'{h}: Offer url {off.get("url")} != canonical {want}')
    if h in SELF:
        if h not in sm_products: fail(f'{h}: self-canonical exception missing from sitemap')
    else:
        n_shop += 1
        if h in sm_products: fail(f'{h}: product URL still in sitemap.xml')
extra = sm_products - set(handles)
if extra: fail(f'sitemap lists product URLs with no page: {sorted(extra)[:5]}')
for h in SELF - set(handles):
    print(f'note: canonical_self_handles.json lists {h}, which is not a built product page')

print(f'canonical: {len(handles)} product pages ({n_stubs} redirect stubs skipped), {n_shop} canonical to namastebookshop.com, {len(SELF & set(handles))} self-canonical exceptions; '
      f'sitemap has {sm.count("<loc>")} URLs, {len(sm_products)} of them products')
if FAILS:
    print(f'\n{len(FAILS)} FAILURES')
    for f in FAILS[:60]: print(' -', f)
    sys.exit(1)
print('canonical QA ok')
