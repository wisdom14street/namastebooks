"""Redirect stubs for product and author URLs that namastebooks.com used to publish but no longer builds.

GitHub Pages cannot send HTTP 301s, so a stub is a small HTML page with <meta http-equiv="refresh"> and a
rel=canonical pointing at the best replacement (the author's page, else the book's shelf, else /shop/ or /authors/).
Google treats a canonicalised refresh stub like a redirect.

site/past_urls.json is the persistent list of URLs the site has published (committed in the repo):
  {"products": {"<handle>": {"title", "author", "shelf", "source"}}, "authors": {"<slug>": {"name", "source"}}}
Every build:
  0. fetches the live https://namastebooks.com/data/past_urls.json (the list the last deploy published) and merges it
     with the committed site/past_urls.json, so history keeps growing without CI committing back to the repo.
     If the fetch fails (offline, 404 before the first deploy of this file, bad JSON), the committed file is used and a warning is logged.
  1. adds every product and author page it generates today to the in-memory list,
  2. for every listed URL that was NOT generated today, writes a redirect stub at that path,
  3. writes the merged list to dist/data/past_urls.json (deployed, and read back by the next build).
"""
import html, json, os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PAST_PATH = os.path.join(HERE, 'past_urls.json')

def load_past():
    try:
        d = json.load(open(PAST_PATH))
    except Exception:
        d = {}
    d.setdefault('products', {}); d.setdefault('authors', {})
    return d

def previous_author_slugs(past):
    return set(past.get('authors', {}))

def stub_html(target, label, site='https://namastebooks.com'):
    t = html.escape(target, quote=True); lab = html.escape(label)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{lab} | Namaste Books</title><link rel="canonical" href="{site}{t}"><meta http-equiv="refresh" content="0; url={t}">
<body><main style="font-family:Georgia,serif;max-width:36em;margin:3em auto;padding:0 1em"><h1>This page has moved</h1>
<p>This book or author page is no longer on our shelves. Continue to <a href="{t}">{lab}</a>.</p>
<p><a href="/authors/">Authors A to Z</a> &middot; <a href="/shelves/">Every shelf</a> &middot; <a href="/">Namaste Books home</a></p></main></body></html>
'''

def write_stub(dist, path, target, label, site='https://namastebooks.com'):
    out = os.path.join(dist, path.strip('/'), 'index.html')
    if os.path.exists(out):
        return False
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(stub_html(target, label, site))
    return True

LIVE_PAST_URL = 'https://namastebooks.com/data/past_urls.json'

def _valid(d):
    return isinstance(d, dict) and all(isinstance(d.get(k, {}), dict) for k in ('products', 'authors'))

def merge_past(*lists):
    """Union of past-URL lists, in order. The first list that has an entry for a URL keeps it (its title/author/shelf/source)."""
    out = {'products': {}, 'authors': {}}
    for d in lists:
        if not d: continue
        for kind in ('products', 'authors'):
            for k, e in (d.get(kind) or {}).items():
                if k and k not in out[kind]:
                    out[kind][k] = e
    return out

def fetch_live_past(url=LIVE_PAST_URL, timeout=20):
    """The deployed past-URL list, or None (with a warning) if it cannot be fetched or is not valid."""
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'namastebooks-build', 'Cache-Control': 'no-cache'})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            if getattr(r, 'status', 200) != 200: raise OSError(f'HTTP {r.status}')
            d = json.loads(r.read().decode('utf-8'))
        if not _valid(d): raise ValueError('unexpected format')
        d.setdefault('products', {}); d.setdefault('authors', {})
        return d
    except Exception as e:
        print(f'WARNING: could not fetch live past-URL list {url} ({type(e).__name__}: {e}); using committed site/past_urls.json only', file=sys.stderr)
        return None

def load_past_with_live(url=LIVE_PAST_URL, fetch=True):
    """Committed site/past_urls.json merged with the live deployed copy (committed entries win on conflicts)."""
    committed = load_past()
    live = fetch_live_past(url) if fetch else None
    merged = merge_past(committed, live)
    if live is not None:
        added = sum(len(merged[k]) - len(committed[k]) for k in ('products', 'authors'))
        print(f'past-URL history: committed {len(committed["products"])} products / {len(committed["authors"])} authors, '
              f'live {len(live["products"])} / {len(live["authors"])}, merged +{added}')
    return merged
