#!/usr/bin/env python3
"""QA gate for the Phase 1.3 title/author cleanup (site/catalog_cleanup.py). Run after scripts/fetch.py.

Fails the build if the cleanup produces an empty or under-3-character title, a category word in the author slot,
or if any shelf label could still render as an author. Also writes data/catalog_cleanup_diff.csv (not committed)
listing every book the cleanup changed today, and prints counts per rule and the books left with no author.
"""
import os, sys, json, csv, re
from collections import Counter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path[:0] = [os.path.join(ROOT, 'scripts'), os.path.join(ROOT, 'site')]
import sitecopy, catalog_cleanup as CC
from bookcls import book_kind
FAILS = []
def fail(m): FAILS.append(m)

# ---- unit cases ----
def one(title, author='', shelf='Myths', isbn='', cat=frozenset()):
    return CC.clean_record(title, author, shelf, isbn, cat)
r = one('Loki: An Illustrated Guide to the Trickster God (Norse Gods and Goddesses)By L Dean Lee')
if (r['title'], r['author']) != ('Loki: An Illustrated Guide to the Trickster God (Norse Gods and Goddesses)', 'L Dean Lee'): fail(f'1A Loki: {r}')
r = one('Tarot in Other Words: An Essential Anthology by Leading Queer Tarot Writers by Cassandra Snow', '', 'Tarot')
if r['author'] != 'Cassandra Snow': fail(f'1B should anchor on the last "by": {r}')
r = one('Brushing the Spirit Art by Charan Sharma/ Foreward by Donald Kuspit', 'Charan Sharma', 'Art & design')
if r['author'] != 'Charan Sharma': fail(f'1B must not take a foreword writer as author: {r}')
r = one('Surrender Self by Sighting Me', 'Adi Da Samraj', 'Spirituality')
if r['title'] != 'Surrender Self by Sighting Me' or r['author'] != 'Adi Da Samraj': fail(f'1B must not override a clean author: {r}')
r = one('Stand By Me', 'Jane Doe', 'Fiction')
if r['title'] != 'Stand By Me': fail(f'known phrase: {r}')
r = one('El Kybalion by Los Tres Iniciados Los Tres Iniciados', '', 'En español')
if r['author'] != 'Los Tres Iniciados': fail(f'repeated name: {r}')
if one('Teachings of Buddha Shambhala Pocket Classics By.', 'X Y')['title'] != 'Teachings of Buddha Shambhala Pocket Classics': fail('3.1')
if one("Ramayana -: A New Retelling", 'A B')['title'] != 'Ramayana: A New Retelling': fail('3.2')
if one('Guide(Norse Gods)Deluxe', 'A B')['title'] != 'Guide (Norse Gods) Deluxe': fail('3.3')
if one('Guide : Part, two ;x', 'A B')['title'] != 'Guide: Part, two;x': fail('3.4 spaces')
for t in ('Allah Loves...', 'WTF is Tarot?: ...& How Do I Do It?', 'to be continued...Reincarnation & the purpose of our lives'):
    if one(t, 'A B')['title'] != t: fail(f'3.4 must keep a real ellipsis: {t}')
if one('A Guide..Home', 'A B')['title'] != 'A Guide.Home': fail('3.4 stray ..')
for a in ('Myths', 'Tarot.', 'Various', 'Various Authors', 'by Jane Doe', '12345', 'DK'):
    if not CC.dirty_reasons(a, 'Tarot'): fail(f'dirty author not flagged: {a}')
if one('Some Book', 'by Jane Doe')['author'] != 'Jane Doe': fail('by-prefix repair')
if one('Some Book', '')['author'] != '': fail('empty author with no source must stay empty (null)')

# ---- whole catalog ----
RAW = json.load(open(os.path.join(ROOT, 'data', 'all_products.json')))
rows, rules, nulls, n = [], Counter(), [], 0
for p in RAW:
    if not book_kind(p): continue
    if not any(v.get('available') and float(v.get('price') or 0) > 0 for v in p['variants']): continue
    shelf = sitecopy.category(p)
    if not shelf: continue
    n += 1
    i = sitecopy.INFO[p['handle']]
    x = {'handle': p['handle'], 'title': p['title'], 'aisle': sitecopy.assign({'base': shelf})}
    t, a, tag = sitecopy.DISPLAY_TITLE(x), i['author'], sitecopy.CARD_TAG(x)
    if len(t.strip()) < 3: fail(f'{p["handle"]}: display title empty or under 3 characters: {t!r}')
    if a and (CC.CAT_RX.match(a) or CC.CAT_PREFIX.match(a) or re.match(r'^\s*[Bb]y\s+', a) or re.match(r'^\d+$', a)):
        fail(f'{p["handle"]}: category/dirty text left in author: {a!r}')
    if tag != a: fail(f'{p["handle"]}: card tag {tag!r} is not the author {a!r} (shelf label leaking?)')
    if not a: nulls.append((i['isbn'], t))
    if i.get('cleanup_changed'):
        for r in i['cleanup_rules']: rules[r] += 1
        rows.append({'sku': (p['variants'][0].get('sku') or '').strip(), 'isbn': i['isbn'], 'old_title': i['raw_title'], 'new_title': t,
                     'old_author': i['raw_author'] or f'[shelf label shown: {sitecopy.AISLES[shelf][1]}]', 'new_author': a,
                     'rule_triggered': '|'.join(i['cleanup_rules'])})
os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
with open(os.path.join(ROOT, 'data', 'catalog_cleanup_diff.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, ['sku', 'isbn', 'old_title', 'new_title', 'old_author', 'new_author', 'rule_triggered']); w.writeheader(); w.writerows(rows)
print(f'cleanup: {n} books, {len(rows)} changed, {len(nulls)} with no author (author line hidden)')
for k, c in rules.most_common(): print(f'  {c:4}  {k}')
if FAILS:
    print(f'\n{len(FAILS)} FAILURES')
    for f in FAILS[:80]: print(' -', f)
    sys.exit(1)
print('cleanup QA ok')

# ---- follow-ups: curated overrides, author pages from cleaned authors, redirect stubs ----
import glob
ovs = CC.overrides()
if len(ovs) < 80: fail(f'overrides file looks short: {len(ovs)}')
for h, o in ovs.items():
    i = sitecopy.INFO.get(h)
    if i is None: continue   # sold out / not a book today
    if 'display_title' in o and i.get('clean_title') != o['display_title']:
        fail(f'override title not applied: {h}: {i.get("clean_title")!r} != {o["display_title"]!r}')
    if 'author' in o and (i.get('author') or '') != (o['author'] or ''):
        fail(f'override author not applied: {h}: {i.get("author")!r} != {o["author"]!r}')
import authors as AU
if AU.slug('Clarissa Pinkola Estés') != 'clarissa-pinkola-estes': fail('accent slug Estés')
if AU.slug('Erich\u00a0von\u00a0Däniken') != 'erich-von-daniken': fail('accent slug Däniken')
if AU.canon_key('Louise L. Hay') != AU.canon_key('Louise Hay'): fail('Louise Hay alias')
if AU.canon_key('don Miguel Ruiz Jr') == AU.canon_key('don Miguel Ruiz'): fail('don Miguel Ruiz Jr must stay separate from don Miguel Ruiz')
if AU.canon_key('Marianne Williamson') == AU.canon_key('Marion Williamson'): fail('Marianne and Marion Williamson are different authors')

DIST = os.path.join(ROOT, 'dist')
if os.path.isdir(DIST):
    import redirects as RD
    past = RD.load_past()
    stubs = {}
    for f in glob.glob(os.path.join(DIST, 'products', '*', 'index.html')) + glob.glob(os.path.join(DIST, 'authors', '*', 'index.html')):
        b = open(f).read()
        if 'http-equiv="refresh"' in b:
            stubs['/' + os.path.relpath(os.path.dirname(f), DIST) + '/'] = b
    sm = open(os.path.join(DIST, 'sitemap.xml')).read()
    for s, b in stubs.items():
        m = re.search(r'<link rel="canonical" href="https://namastebooks.com([^"]+)"', b)
        if not m: fail(f'stub without canonical: {s}'); continue
        t = m.group(1)
        if t in stubs: fail(f'redirect chain: {s} -> {t}')
        if not os.path.exists(os.path.join(DIST, t.strip('/'), 'index.html')): fail(f'stub target missing: {s} -> {t}')
        if f'namastebooks.com{s}<' in sm: fail(f'stub in sitemap: {s}')
    for kind, pre in (('products', '/products/'), ('authors', '/authors/')):
        for k in past[kind]:
            p = f'{pre}{k}/'
            f = os.path.join(DIST, p.strip('/'), 'index.html')
            built = os.path.exists(f) and 'http-equiv="refresh"' not in open(f).read()
            if not built and p not in stubs:
                fail(f'past URL neither built nor redirected: {p}')
    for s in ('dk', 'lo-scarabeo', 'llewellyn', 'amber-lotus-publishing'):
        f = os.path.join(DIST, 'authors', s, 'index.html')
        if os.path.exists(f) and 'http-equiv="refresh"' not in open(f).read():
            fail(f'publisher has an author page: /authors/{s}/')
    for s in ('clarissa-pinkola-est-s', 'erich-von-d-niken', 'louise-l-hay'):
        if f'/authors/{s}/' not in stubs: fail(f'old author URL not redirected: /authors/{s}/')
    for f in glob.glob(os.path.join(DIST, 'products', '*', 'index.html')):
        b = open(f).read()
        if 'http-equiv="refresh"' in b: continue
        if 'class="tag shelftag"' not in b: fail(f'product page shelf chip not labelled: {f}'); break
        for m in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', b, re.S):
            o = json.loads(m)
            t = o.get('@type')
            if (t == 'Product' or (isinstance(t, list) and 'Product' in t)) and re.search(r'\SBy\s+[A-Z]', o.get('name', '')):
                fail(f'JSON-LD name has a glued By: {o["name"]}')
            if t == 'BreadcrumbList' and not o.get('name'): fail('BreadcrumbList without name')
    print(f'follow-ups: {len(ovs)} overrides, {len(stubs)} redirect stubs checked')
else:
    print('follow-ups: dist/ not built yet; skipped built-page checks')

# approved missing-author picks (Sahil, 2026-12-07): every high/medium credit applied, approved blanks stay blank,
# publisher / imprint credits ("DK", "Llewellyn", ...) are shown as a credit line but never link to or create an /authors/ page
_na = {AU.key(n) for n in AU.NOT_AUTHORS} if hasattr(AU, 'NOT_AUTHORS') else set()
if not _na: fail('authors.NOT_AUTHORS missing')
_n_ok = 0
for h, o in ovs.items():
    if o.get('status') == 'ok':
        _n_ok += 1
        if o.get('author') == '' and 'approved' not in o.get('why', ''):
            fail(f'blank author override without approval note: {h}')
for _pub in ('DK', 'Llewellyn', 'Mother Tongue Ink', 'Lo Scarabeo'):
    if AU.key(_pub) not in _na: fail(f'publisher credit not in not_authors: {_pub}')
if os.path.isdir(DIST):
    for f in glob.glob(os.path.join(DIST, 'products', '*', 'index.html')):
        b = open(f).read()
        if 'http-equiv="refresh"' in b: continue
        m = re.search(r'<p class="h1sub">(.*?)</p>', b, re.S)
        if not m or '/authors/' not in m.group(1): continue
        txt = re.sub('<[^>]+>', '', m.group(1)).strip()
        txt = re.sub(r'^by\s+', '', txt)
        if AU.key(txt) in _na: fail(f'publisher credit links to an author page: {f}: {txt}')
        for u in re.findall(r'href="/authors/([^/"]+)/"', m.group(1)):
            if AU.key(u.replace('-', ' ')) in _na: fail(f'publisher author link: /authors/{u}/ in {f}')
print(f'approved missing-author overrides (status ok): {_n_ok}')

# ---- past-URL history: committed site/past_urls.json + live deployed /data/past_urls.json ----
import io, contextlib, http.server, threading
import redirects as RD
_c = {'products': {'a': {'title': 'A committed'}, 'b': {'title': 'B'}}, 'authors': {'x': {'name': 'X'}}}
_l = {'products': {'a': {'title': 'A live'}, 'c': {'title': 'C'}}, 'authors': {'y': {'name': 'Y'}}}
_m = RD.merge_past(_c, _l)
if set(_m['products']) != {'a', 'b', 'c'}: fail(f'merge_past products union: {sorted(_m["products"])}')
if _m['products']['a']['title'] != 'A committed': fail('merge_past: committed entry should win on conflict')
if set(_m['authors']) != {'x', 'y'}: fail(f'merge_past authors union: {sorted(_m["authors"])}')
if RD.merge_past(_c, None) != {'products': _c['products'], 'authors': _c['authors']}: fail('merge_past with no live list')

class _H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/ok.json':
            body = json.dumps(_l).encode(); self.send_response(200); self.send_header('Content-Type', 'application/json')
        else:
            body = b'<html>404</html>'; self.send_response(404); self.send_header('Content-Type', 'text/html')
        self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass
_srv = http.server.HTTPServer(('127.0.0.1', 0), _H)
threading.Thread(target=_srv.serve_forever, daemon=True).start()
_base = f'http://127.0.0.1:{_srv.server_port}'
try:
    _live = RD.fetch_live_past(_base + '/ok.json', timeout=5)
    if not _live or set(_live['products']) != {'a', 'c'}: fail(f'fetch_live_past ok: {_live}')
    _err = io.StringIO()
    with contextlib.redirect_stderr(_err):
        _bad = RD.fetch_live_past(_base + '/missing.json', timeout=5)
    if _bad is not None: fail('fetch_live_past should return None on 404')
    if 'WARNING' not in _err.getvalue(): fail('fetch_live_past 404 should log a warning')
    _err = io.StringIO()
    with contextlib.redirect_stderr(_err):
        _bad2 = RD.fetch_live_past('http://127.0.0.1:9/past_urls.json', timeout=2)   # nothing listens
    if _bad2 is not None or 'WARNING' not in _err.getvalue(): fail('fetch_live_past should fall back (with warning) when unreachable')
finally:
    _srv.shutdown()
_committed = RD.load_past()
_err = io.StringIO()
with contextlib.redirect_stderr(_err):
    _fb = RD.load_past_with_live('http://127.0.0.1:9/past_urls.json')
if set(_fb['products']) != set(_committed['products']) or set(_fb['authors']) != set(_committed['authors']):
    fail('load_past_with_live fallback should equal the committed list')
print('past-URL merge: union, committed-wins, live fetch and fallback-with-warning checked')
