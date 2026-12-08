"""Shelf copy, shelf retitles, reading-list links and CollectionPage/ItemList data for namastebooks.com.

Used by build.py. Copy lives in site/shelves_seo.py. Sahil, Dec 7, 2026 (BOOKS:seo-plan).
"""
import html, json, re
import shelves_seo as SS

E = html.escape

def _link(x, label=None):
    return f'<a href="/products/{x["handle"]}/">{E(label or x["ctitle"])}</a>'

def _join(items):
    items = list(items)
    if len(items) <= 1: return ''.join(items)
    return ', '.join(items[:-1]) + ' and ' + items[-1]

def notable(xs, n=5):
    picks = [x for x in xs if not x['noimg']][:n]
    if len(picks) < 3: picks = xs[:n]
    return picks

def beginners(xs, n=3):
    return [x for x in xs if x.get('family') == 'for-beginners' and not x['noimg']][:n]

def list_links(slugs, list_pages):
    out = []
    for s in slugs:
        p = f'/reading-list/{s}/'
        if p in list_pages: out.append(f'<a href="{p}">{E(list_pages[p])}</a>')
    return out

def shelf_about_html(k, pool, list_pages, heading='About this shelf'):
    c = SS.SHELVES.get(k)
    if not c: return ''
    nb = notable(pool)
    lang = c.get('lang', 'en')
    if nb:
        lead = 'Algunos títulos disponibles ahora: ' if lang == 'es' else 'A few titles on this shelf right now: '
        notable_html = lead + _join(_link(x) for x in nb) + '.'
    else:
        notable_html = ''
    beg = beginners(pool)
    beg_html = ''
    if beg and lang != 'es':
        beg_html = '<p>Marked for beginners: ' + _join(_link(x) for x in beg) + '.</p>'
    lists = list_links(c.get('lists', []), list_pages)
    lists_html = ''
    if lists and not any(f'href="/reading-list/{sl}/"' in ''.join(c['copy']) for sl in c.get('lists', [])):
        lists_html = '<p>' + ('Lista de lectura relacionada: ' if lang == 'es' else 'Related reading list: ' if len(lists) == 1 else 'Related reading lists: ') + _join(lists) + '.</p>'
    parts = []
    for para in c['copy']:
        t = para.replace('{n}', f'{len(pool):,}').replace('{notable}', notable_html)
        if '{notable}' in para and not notable_html: continue
        parts.append(t)
    body = ''.join(parts)
    # put beginner + reading-list lines after the notable paragraph
    extra = beg_html + lists_html
    if extra:
        if notable_html and notable_html in body:
            i = body.index(notable_html) + len(notable_html)
            j = body.index('</p>', i) + 4
            body = body[:j] + extra + body[j:]
        else:
            body += extra
    return f'<section class="wrap shelfabout prose"><h2>{E(heading) if lang != "es" else "Sobre esta sección"}</h2>{body}</section>'

def collection_ld(site, path, name, desc, pool, canonical_for, start=0, lang='en'):
    items = []
    for i, x in enumerate(pool):
        items.append({"@type": "ListItem", "position": start + i + 1, "url": canonical_for(x['handle']), "name": x['dtitle']})
    d = {"@context": "https://schema.org", "@type": "CollectionPage", "name": name, "url": site + path,
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(pool), "itemListOrder": "https://schema.org/ItemListUnordered",
                        "itemListElement": items}}
    if desc: d["description"] = desc
    if lang == 'es': d["inLanguage"] = 'es'
    return d

def count_words(h):
    t = html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))
    return len(re.findall(r"[\w’'áéíóúñü-]+", t, re.I))
