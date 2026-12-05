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
