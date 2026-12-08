"""Redirect stubs for product and author URLs that namastebooks.com used to publish but no longer builds.

GitHub Pages cannot send HTTP 301s, so a stub is a small HTML page with <meta http-equiv="refresh"> and a
rel=canonical pointing at the best replacement (the author's page, else the book's shelf, else /shop/ or /authors/).
Google treats a canonicalised refresh stub like a redirect.

site/past_urls.json is the persistent list of URLs the site has published (committed in the repo):
  {"products": {"<handle>": {"title", "author", "shelf", "source"}}, "authors": {"<slug>": {"name", "source"}}}
Every build:
  1. adds every product and author page it generates today to the in-memory list,
  2. for every listed URL that was NOT generated today, writes a redirect stub at that path,
  3. writes the merged list to dist/data/past_urls.json so it can be committed back to keep history growing.
"""
import html, json, os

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
