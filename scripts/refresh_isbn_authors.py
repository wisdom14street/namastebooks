#!/usr/bin/env python3
"""MANUAL helper (never run in the daily deploy): fill site/isbn_authors.json for books that still have no author.

Run after scripts/fetch.py. For every in-stock book whose author is dirty/empty and not yet resolved, ask Google Books,
then Open Library, by ISBN. An answer is accepted only when the returned record carries the exact ISBN and its title
matches ours at similarity >= 0.75. Results are written as status "ok" unless the name looks questionable (publisher,
organisation, initials only, non-Latin, more than 3 names), which are written as "review" and are NOT used by the build
until a person changes them to "ok". Entries already marked ok/review are left alone.

  python3 scripts/refresh_isbn_authors.py [--limit 400] [--dry-run]

Google Books allows a limited number of anonymous requests per day (it answered 429 on 2026-12-05). When that happens the
script stops asking Google, records that only Open Library was tried, and the next run retries Google for those books.
Requests are spaced 1.1 s apart. Review the git diff of site/isbn_authors.json before committing.
"""
import os, sys, json, re, time, datetime, difflib, unicodedata, urllib.request, urllib.error
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path[:0] = [os.path.join(ROOT, 'scripts'), os.path.join(ROOT, 'site')]
import sitecopy, catalog_cleanup as CC
from bookcls import book_kind
PATH = CC.CACHE_PATH
LIMIT = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else 400
DRY = '--dry-run' in sys.argv
ORG = re.compile(r'\b(publish\w*|press|editors?|foundation|service|community|media|books)\b', re.I)

def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\(.*?\)', ' ', s); s = re.sub(r'[^a-z0-9 ]+', ' ', s); s = re.sub(r'^(the|a|an) ', '', s.strip())
    return re.sub(r'\s+', ' ', s).strip()
def sim(ours, t, sub=''):
    o = (norm(ours), norm(ours.split(':')[0])); th = (norm(t), norm(f'{t} {sub}'))
    return max((difflib.SequenceMatcher(None, a, b).ratio() for a in o for b in th if a and b), default=0.0)
def i10to13(i):
    b = '978' + i[:9]; return b + str((10 - sum(int(d) * (1 if k % 2 == 0 else 3) for k, d in enumerate(b)) % 10) % 10)
def i13to10(i):
    if not i.startswith('978'): return ''
    b = i[3:12]; c = (11 - sum(int(d) * (10 - k) for k, d in enumerate(b)) % 11) % 11; return b + ('X' if c == 10 else str(c))
def forms(isbn):
    i = re.sub(r'[^0-9Xx]', '', isbn).upper()
    return {i, i10to13(i)} if len(i) == 10 else ({i, i13to10(i)} - {''}) if len(i) == 13 else {i}
_last = [0.0]
def get(url):
    w = 1.1 - (time.time() - _last[0])
    if w > 0: time.sleep(w)
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'NamasteBooks-catalog-cleanup/1.0 (namastebookshop.com)'})
        d = json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e:
        d = {'_error': e.code}
    except Exception as e:
        d = {'_error': str(e)}
    _last[0] = time.time(); return d
def google(isbn, title):
    d = get(f'https://www.googleapis.com/books/v1/volumes?q=isbn:{isbn}')
    if d.get('_error'): return None, d['_error']
    fs = forms(isbn)
    for it in d.get('items') or []:
        vi = it.get('volumeInfo', {})
        if {x.get('identifier', '').upper() for x in vi.get('industryIdentifiers', [])} & fs and vi.get('authors') and sim(title, vi.get('title', ''), vi.get('subtitle', '')) >= 0.75:
            return ', '.join(vi['authors'][:3]), None
    return '', None
def openlib(isbn, title):
    for f in sorted(forms(isbn), key=len, reverse=True):
        rec = get(f'https://openlibrary.org/api/books?bibkeys=ISBN:{f}&format=json&jscmd=data').get(f'ISBN:{f}')
        if not rec: continue
        ids = {x.upper() for k in ('isbn_13', 'isbn_10') for x in rec.get('identifiers', {}).get(k, [])}
        names = [a['name'] for a in rec.get('authors', []) if a.get('name')]
        if (not ids or ids & forms(isbn)) and names and sim(title, rec.get('title', ''), rec.get('subtitle', '')) >= 0.75:
            return ', '.join(names[:3])
    return ''
def suspicious(a):
    parts = [x.strip() for x in a.split(',')]
    return bool(ORG.search(a) or any(len(re.sub(r'[^A-Za-z]', '', x)) <= 2 for x in parts) or len(parts) > 3 or re.search(r'[^\x00-\u024f\u1e00-\u1eff\u2019\u2018 ]', a))

def main():
    doc = json.load(open(PATH)); auth = doc['authors']
    RAW = json.load(open(os.path.join(ROOT, 'data', 'all_products.json')))
    todo = []
    for p in RAW:
        if not book_kind(p) or not any(v.get('available') and float(v.get('price') or 0) > 0 for v in p['variants']): continue
        if not sitecopy.category(p): continue
        i = sitecopy.INFO[p['handle']]
        if not i['isbn'] or i['author']: continue          # nothing to fix, or no ISBN to ask with
        e = auth.get(i['isbn'])
        if e and (e.get('status') in ('ok', 'review') or set(e.get('tried', [])) >= {'google_books', 'open_library'}): continue
        todo.append((i['isbn'], i['clean_title'], e))
    print(f'{len(todo)} books to look up (limit {LIMIT})')
    gb_down = False; today = datetime.date.today().isoformat(); found = 0
    for isbn, title, e in todo[:LIMIT]:
        tried = set((e or {}).get('tried', [])); a = ''; src = ''
        if 'google_books' not in tried and not gb_down:
            a, err = google(isbn, title)
            if err == 429: gb_down = True; print('Google Books quota reached; continuing with Open Library only')
            elif err is None: tried.add('google_books'); src = 'google_books'
        if not a and 'open_library' not in tried:
            a = openlib(isbn, title); tried.add('open_library'); src = 'open_library'
        if a:
            a = a.strip().rstrip('.').strip(); found += 1
            auth[isbn] = {'author': a, 'source': src, 'status': 'review' if suspicious(a) else 'ok', 'checked': today, 'title': title[:90]}
            if suspicious(a): auth[isbn]['review_reason'] = 'auto-flagged: publisher/organisation, initials, non-Latin, or many names'
        else:
            auth[isbn] = {'author': '', 'status': 'unresolved', 'tried': sorted(tried), 'checked': today, 'title': title[:90]}
    print(f'resolved {found} of {min(len(todo), LIMIT)}')
    if not DRY:
        doc['authors'] = dict(sorted(auth.items())); doc['_meta']['generated'] = today
        json.dump(doc, open(PATH, 'w'), indent=1, ensure_ascii=False); print('wrote', PATH)
if __name__ == '__main__': main()
