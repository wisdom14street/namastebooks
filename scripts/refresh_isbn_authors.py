#!/usr/bin/env python3
"""MANUAL helper (never run in the daily deploy): fill site/isbn_authors.json for books that still have no author.

Run after scripts/fetch.py. For every in-stock book whose author is dirty/empty and not yet resolved, ask Google Books,
then Open Library, by ISBN. An answer is accepted only when the returned record carries the exact ISBN and its title
matches ours at similarity >= 0.75. Results are written as status "ok" unless the name looks questionable (publisher,
organisation, initials only, non-Latin, more than 3 names), which are written as "review" and are NOT used by the build
until a person changes them to "ok".

Google Books: set GOOGLE_BOOKS_API_KEY in the environment (never pass the key on the command line, and never commit it).
The key is added to requests only; it is never written to isbn_authors.json, logs, or error text. Without a key the
anonymous daily quota is shared and may already be exhausted.

  python3 scripts/refresh_isbn_authors.py [--limit 400] [--dry-run] [--recheck-review]

--recheck-review asks Google Books for a second opinion on entries already marked "review" (used once the key is available).
Books with no ISBN that look like real books (not sessions, DVDs, or display cards) are searched by title; a match is
kept only at title similarity >= 0.75, and is marked review if more than one author could fit or the title is short.

Requests are spaced 1.1 s apart. Review the git diff of site/isbn_authors.json before committing.
"""
import os, sys, json, re, time, datetime, difflib, unicodedata, urllib.request, urllib.error, urllib.parse, socket
socket.setdefaulttimeout(20)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path[:0] = [os.path.join(ROOT, 'scripts'), os.path.join(ROOT, 'site')]
import sitecopy, catalog_cleanup as CC
from bookcls import book_kind
PATH = CC.CACHE_PATH
import builtins
def print(*a, **k):
    k.setdefault('flush', True)
    return builtins.print(*a, **k)
LIMIT = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else 400
DRY = '--dry-run' in sys.argv
RECHECK_REVIEW = '--recheck-review' in sys.argv
ORG = re.compile(r'\b(publish\w*|press|editors?|foundation|service|community|media|books|llewellyn|'
                 r'dorling\s+kindersley|\bdk\b|staff|studio|gifts|kindersley|flame tree)\b', re.I)
# Title search is unsafe for shop services, discs, and non-book merch: a loose title can hit the wrong work.
SKIP_TITLE_SEARCH = re.compile(
    r'(\b\d+\s*minutes?\b|\bsession\b|\breadings?\s+with\b|\bdisplay card\b|\(DVD\)|\bDVD\b)', re.I)
GB_KEY = (os.environ.get('GOOGLE_BOOKS_API_KEY') or '').strip()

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

def _redact(s):
    s = str(s or '')
    if GB_KEY:
        s = s.replace(GB_KEY, '[redacted]')
        s = re.sub(r'(?i)([?&]key=)[^&\s]+', r'\1[redacted]', s)
    return s

def _gb_url(query, extra=None):
    params = {'q': query}
    if extra: params.update(extra)
    if GB_KEY: params['key'] = GB_KEY
    return 'https://www.googleapis.com/books/v1/volumes?' + urllib.parse.urlencode(params)

_last = [0.0]
def get(url):
    w = 1.1 - (time.time() - _last[0])
    if w > 0: time.sleep(w)
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'NamasteBooks-catalog-cleanup/1.0 (namastebookshop.com)'})
        d = json.load(urllib.request.urlopen(req, timeout=20))
    except urllib.error.HTTPError as e:
        d = {'_error': e.code}
    except Exception as e:
        d = {'_error': _redact(e)}
    _last[0] = time.time(); return d

def google_isbn(isbn, title):
    d = get(_gb_url('isbn:' + isbn))
    if d.get('_error'): return None, d['_error']
    fs = forms(isbn)
    for it in d.get('items') or []:
        vi = it.get('volumeInfo', {})
        if {x.get('identifier', '').upper() for x in vi.get('industryIdentifiers', [])} & fs and vi.get('authors') and sim(title, vi.get('title', ''), vi.get('subtitle', '')) >= 0.75:
            return ', '.join(vi['authors'][:3]), None
    return '', None

def google_title(title):
    """Title search. Returns (author, error, hits) where hits are (score, author, gb_title)."""
    d = get(_gb_url('intitle:"' + title.replace('"', '') + '"', {'maxResults': '10'}))
    if d.get('_error'): return None, d['_error'], []
    hits = []
    for it in d.get('items') or []:
        vi = it.get('volumeInfo', {})
        if not vi.get('authors'): continue
        s = sim(title, vi.get('title', ''), vi.get('subtitle', ''))
        if s >= 0.75:
            hits.append((s, ', '.join(vi['authors'][:3]), vi.get('title', '')))
    hits.sort(key=lambda x: -x[0])
    if not hits:
        return '', None, []
    return hits[0][1], None, hits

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

def tidy(a):
    return (a or '').strip().rstrip('.').strip()

def nameset(a):
    return {norm(x) for x in re.split(r'\s*,\s*|\s+and\s+', a or '') if norm(x)}

def main():
    if not GB_KEY:
        printfl('GOOGLE_BOOKS_API_KEY is not set; Google Books will use the shared anonymous quota')
    doc = json.load(open(PATH))
    auth = doc.setdefault('authors', {})
    by_handle = doc.setdefault('by_handle', {})
    RAW = json.load(open(os.path.join(ROOT, 'data', 'all_products.json')))
    unresolved, reviews, noisbn = [], [], []
    for p in RAW:
        if not book_kind(p) or not any(v.get('available') and float(v.get('price') or 0) > 0 for v in p['variants']): continue
        if not sitecopy.category(p): continue
        i = sitecopy.INFO[p['handle']]
        title = i.get('clean_title') or i.get('raw_title') or p['title']
        if not i['isbn']:
            if i['author']: continue
            noisbn.append((p['handle'], title))
            continue
        e = auth.get(i['isbn'])
        st = (e or {}).get('status')
        if st == 'review':
            reviews.append((i['isbn'], title, e))
            continue
        # Already has a usable author (from the title or an ok cache entry): leave it alone.
        if i['author'] or st == 'ok':
            continue
        unresolved.append((i['isbn'], title, e))

    print(f'Google Books pass: {len(unresolved)} unresolved, {len(reviews)} review, {len(noisbn)} with no ISBN')
    gb_down = False
    today = datetime.date.today().isoformat()
    stats = dict(unresolved_ok=0, unresolved_review=0, unresolved_still=0,
                 review_corrected_ok=0, review_updated_review=0, review_confirmed=0, review_no_gb=0,
                 noisbn_ok=0, noisbn_review=0, noisbn_none=0, noisbn_skipped=0, gb_errors=0)

    def gb(isbn, title):
        nonlocal gb_down
        if gb_down:
            return None, 'skipped: quota'
        a, err = google_isbn(isbn, title)
        if err == 429:
            gb_down = True
            print('Google Books quota reached; stopping further Google requests')
            return None, 429
        if err is not None:
            stats['gb_errors'] += 1
            print(f'Google Books error {err} for ISBN ending {isbn[-4:]}')
            return None, err
        return tidy(a) if a else '', None

    # --- 1. unresolved ISBNs ---
    n = 0
    for isbn, title, e in unresolved:
        if n >= LIMIT: break
        n += 1
        a, err = gb(isbn, title)
        print(f'  unresolved {n}: ISBN ...{isbn[-4:]} -> {("ok" if a and not suspicious(a) else "review" if a else "none")}')
        tried = set((e or {}).get('tried', []))
        tried.add('google_books')
        if a:
            rec = {'author': a, 'source': 'google_books', 'status': 'review' if suspicious(a) else 'ok',
                   'checked': today, 'title': title[:90]}
            if suspicious(a):
                rec['review_reason'] = 'auto-flagged: publisher/organisation, initials, non-Latin, or many names'
                stats['unresolved_review'] += 1
            else:
                stats['unresolved_ok'] += 1
            if e and e.get('author') and e.get('source'):
                rec['previous'] = {'author': e['author'], 'source': e.get('source')}
            auth[isbn] = rec
        else:
            rec = dict(e or {})
            rec.update({'author': rec.get('author') or '', 'status': rec.get('status') or 'unresolved',
                        'tried': sorted(tried), 'checked': today, 'title': title[:90]})
            if err is not None:
                rec['google_books_error'] = str(err)
            auth[isbn] = rec
            stats['unresolved_still'] += 1

    # --- 2. review entries, second opinion ---
    if RECHECK_REVIEW:
        for isbn, title, e in reviews:
            if n >= LIMIT: break
            n += 1
            a, err = gb(isbn, title)
            rec = dict(e)
            rec['google_checked'] = today
            rec['title'] = title[:90]
            if not a:
                rec['google_books_result'] = 'no_match' if err is None else f'error:{err}'
                stats['review_no_gb'] += 1
                auth[isbn] = rec
                continue
            rec['google_books_author'] = a
            old = tidy(e.get('author') or '')
            same = nameset(a) == nameset(old) or norm(a) == norm(old)
            if same:
                rec['google_books_result'] = 'confirmed'
                stats['review_confirmed'] += 1
            elif not suspicious(a):
                rec['author'] = a
                rec['source'] = 'google_books'
                rec['status'] = 'ok'
                rec['previous'] = {'author': old, 'source': e.get('source'), 'status': 'review',
                                   'review_reason': e.get('review_reason')}
                rec.pop('review_reason', None)
                rec['google_books_result'] = 'corrected_to_ok'
                stats['review_corrected_ok'] += 1
            else:
                # Prefer a Latin or shorter name still flagged for review (e.g. Sun Tzu vs 孙武)
                rec['author'] = a
                rec['source'] = 'google_books'
                rec['status'] = 'review'
                rec['review_reason'] = e.get('review_reason') or 'auto-flagged after Google Books second opinion'
                rec['previous'] = {'author': old, 'source': e.get('source')}
                rec['google_books_result'] = 'updated_still_review'
                stats['review_updated_review'] += 1
            auth[isbn] = rec

    # --- 3. no-ISBN title search (safe titles only) ---
    for handle, title in noisbn:
        if n >= LIMIT: break
        if SKIP_TITLE_SEARCH.search(title):
            stats['noisbn_skipped'] += 1
            continue
        n += 1
        if gb_down:
            stats['noisbn_none'] += 1
            continue
        a, err, hits = google_title(title)
        if err == 429:
            gb_down = True
            print('Google Books quota reached; stopping further Google requests')
            stats['noisbn_none'] += 1
            continue
        if err is not None:
            stats['gb_errors'] += 1
            stats['noisbn_none'] += 1
            print(f'Google Books error {err} for a no-ISBN title search')
            continue
        a = tidy(a) if a else ''
        if not a:
            by_handle[handle] = {'author': '', 'status': 'unresolved', 'tried': ['google_books_title'],
                                 'checked': today, 'title': title[:90]}
            stats['noisbn_none'] += 1
            continue
        authors = {norm(h[1]) for h in hits}
        short = len(norm(title)) < 20
        disagree = len(authors) > 1
        flag = suspicious(a) or disagree or short
        rec = {'author': a, 'source': 'google_books_title', 'status': 'review' if flag else 'ok',
               'checked': today, 'title': title[:90], 'similarity': round(hits[0][0], 3)}
        if flag:
            reasons = []
            if suspicious(a): reasons.append('auto-flagged name')
            if disagree: reasons.append('multiple Google Books authors at >=0.75 title similarity')
            if short: reasons.append('short title; title-only match kept for review')
            rec['review_reason'] = '; '.join(reasons)
            stats['noisbn_review'] += 1
        else:
            stats['noisbn_ok'] += 1
        by_handle[handle] = rec

    print('results: ' + json.dumps(stats, sort_keys=True))
    if not DRY:
        doc['authors'] = dict(sorted(auth.items()))
        doc['by_handle'] = dict(sorted(by_handle.items()))
        doc['_meta']['generated'] = today
        doc['_meta']['last_google_pass'] = today
        json.dump(doc, open(PATH, 'w'), indent=1, ensure_ascii=False)
        print('wrote', PATH)

if __name__ == '__main__':
    main()
