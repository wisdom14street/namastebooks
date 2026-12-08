"""Catalog title and author cleanup for namastebooks.com (Phase 1.3). Pure functions, no network.

Runs inside the build (called from sitecopy.category) on every book, every day:
  Step 1  pull an author out of a "By Name" tail left in the title (1A glued, 1B spaced)
  Step 2  find DIRTY authors (empty, shelf/category word, "By " prefix, digits only, bad length) and repair them:
          author found in Step 1, else the committed ISBN cache (site/isbn_authors.json), else NO author
  Step 3  tidy display-title formatting artifacts (3.1 to 3.5, in order)
An empty author is rendered as nothing. A shelf name is never shown in the author slot.

Nothing here touches handle, url, sku, isbn or variant ids; callers pass only the title and author text.
Adjusted from the Phase 1.3 spec after the dry run on real data (see the PR description):
  - 1B anchors on the LAST " by " in the match, skips foreword/translator/illustrator credits, skips a title whose
    clean author is already set to someone else, and collapses a repeated name ("Los Tres Iniciados Los Tres Iniciados").
  - 3.4 keeps real "..." ellipses (every ".." run in the catalog is one) and only shrinks a stray ".." to ".".
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_PATH = os.path.join(HERE, 'isbn_authors.json')

# ---------------- Step 1 ----------------
RX_1A = re.compile(r"(?<=[\)\w])By\s+([A-Z][a-zA-Z\.\-\s']{2,50})$")
RX_1B = re.compile(r"\s+[Bb]y\s+([A-Z][a-zA-Z\.\-\s']{2,50})\.?$")
KNOWN_PHRASES = re.compile(
    r"\b(stand by me|step by step|day by day|little by little|one by one|side by side|word by word|bit by bit|"
    r"hand by hand|piece by piece|page by page|card by card|breath by breath|moment by moment|"
    r"(?:inspired|guided|touched|led|healed|driven|blessed|loved|held|chosen|possessed|haunted|called|"
    r"transformed|ruled|protected|powered|written|told|illustrated|edited|translated|shaped|"
    r"guarded|kissed|saved|kept|known|born|seen|moved|lived|made|death|healing|living|walking|"
    r"standing|learning|reading) by)\b", re.I)
ROLE_CREDIT = re.compile(r"(forew[oa]rd|introduction|preface|afterword|illustrat\w*|translat\w*|edit\w*|photograph\w*)\W*$", re.I)

def step1(title, catalog_authors=frozenset()):
    """-> (rule, extracted_author, title_without_tail). rule is '1A', '1B', or '' (or a '1B_skipped_*' note)."""
    m = RX_1A.search(title)
    if m:
        return '1A', m.group(1).strip(' .-'), title[:m.start()]
    m = RX_1B.search(title)
    if not m:
        return '', '', title
    # The regex is leftmost, so group 1 can swallow an earlier "by"; re-anchor on the last " by " inside the match.
    inner = list(re.finditer(r"\s+[Bb]y\s+(?=[A-Z])", m.group(0)))
    start = m.start() + inner[-1].start() if inner else m.start()
    mm = RX_1B.match(title, start) if inner else m
    if not mm:
        return '1B_skipped_unparsable', '', title
    name = mm.group(1).strip(' .-')
    head = title[:mm.start()]
    lastw = (head.split() or [''])[-1].lower()
    if KNOWN_PHRASES.search(title[max(0, mm.start() - 25):mm.end()]) or lastw == name.split()[0].lower():
        return '1B_skipped_known_phrase', '', title
    if ROLE_CREDIT.search(head):
        return '1B_skipped_role_credit', '', title
    w = name.split()
    if len(w) % 2 == 0 and w[:len(w) // 2] == w[len(w) // 2:]:
        name = ' '.join(w[:len(w) // 2])
    if len(name.split()) >= 2 or name.lower() in catalog_authors:
        return '1B', name, head
    return '1B_skipped_single_word', '', title

# ---------------- Step 2 ----------------
CAT_RX = re.compile(r"^(myths|energy work|book\s*&\s*deck sets|tarot|astrology|witchcraft|crystals\s*&\s*stones|meditation|mindfulness|"
                    r"buddhism|hinduism|kabbalah|shamanism|numerology|divination|spirituality|philosophy|sacred stories|oracle|decks|"
                    r"books|general|unknown|n/a|none|various)\.?$", re.I)
CAT_PREFIX = re.compile(CAT_RX.pattern[:-5] + r")\b", re.I)   # prefix form: "Various Authors"

def dirty_reasons(author, shelf_label):
    """Reasons this author slot is dirty. An empty author used to render the shelf label, so it counts as dirty."""
    if not author:
        return ['2_category_list' if CAT_RX.match(shelf_label or '') else '2_shelf_label_fallback']
    a = author.strip(); r = []
    if CAT_RX.match(a) or CAT_PREFIX.match(a): r.append('2_category_list')
    if re.match(r'^\s*[Bb]y\s+', a): r.append('2_by_prefix')
    if re.match(r'^\d+$', a): r.append('2_digits_only')
    if len(a) < 3 or len(a) > 80: r.append('2_length')
    return r

_cache = None
def _load_cache():
    global _cache
    if _cache is None:
        try: _cache = json.load(open(CACHE_PATH))
        except Exception: _cache = {}
    return _cache
def isbn_author(isbn, handle=''):
    """Author from the committed cache, only for entries marked status "ok". Never calls an API."""
    doc = _load_cache()
    for bucket, key in (('authors', (isbn or '').strip()), ('by_handle', handle or '')):
        if not key: continue
        e = doc.get(bucket, {}).get(key)
        if e and e.get('status') == 'ok' and e.get('author'): return e['author']
    return ''

# ---------------- Step 3 ----------------
def step3(t):
    fired = []
    def sub(rule, rx, rep, s):
        n = re.sub(rx, rep, s)
        if n != s: fired.append(rule)
        return n
    t = sub('3.1_dangling_by', r'\s+[Bb]y\.?\s*$', '', t)
    t = sub('3.2_divider', r'\s*[-\u2013\u2014]+:\s*|\s*:\s*[-\u2013\u2014]+\s*', ': ', t)
    t = sub('3.3_paren_space', r'(?<=[a-zA-Z0-9])\(', ' (', t)
    t = sub('3.3_paren_space', r'\)(?=[a-zA-Z0-9])', ') ', t)
    t = sub('3.4_space_before_punct', r'\s+([,:;])', r'\1', t)
    t = sub('3.4_double_dots', r'\.{2,}', lambda m: m.group(0) if len(m.group(0)) == 3 else '.' if len(m.group(0)) == 2 else '...', t)
    t = sub('3.5_whitespace_trim', r'\s{2,}', ' ', t)
    t = sub('3.5_whitespace_trim', r'^[\s\-\.:;]+|[\s\-:;]+$', '', t)
    return t, list(dict.fromkeys(fired))

# ---------------- Curated per-handle overrides ----------------
OVERRIDES_PATH = os.path.join(HERE, 'catalog_overrides.json')
_overrides = None
def overrides():
    """handle -> {'display_title'?, 'author'?, 'why'} from site/catalog_overrides.json (hand-curated)."""
    global _overrides
    if _overrides is None:
        try: _overrides = json.load(open(OVERRIDES_PATH)).get('overrides', {})
        except Exception: _overrides = {}
    return _overrides

def clean_record(title, author, shelf_label, isbn, catalog_authors=frozenset(), handle=""):
    """Apply Steps 1 to 3 to one book. title/author are the current display title and author text.
    Returns dict(title, author, rules, changed). author '' means: show no author line."""
    old_title, old_author = title, author or ''
    rule1, extracted, t = step1(old_title, catalog_authors)
    rules = []
    if rule1 == '1B' and old_author and not dirty_reasons(old_author, shelf_label) and extracted.lower() != old_author.lower():
        # A clean author is already set and the "by X" text names someone else (a real title, or a photo credit): leave it.
        rule1, extracted, t = '1B_skipped_conflicts_with_author', '', old_title
    if rule1 in ('1A', '1B'): rules.append(rule1)
    new_author = old_author
    reasons = dirty_reasons(old_author, shelf_label)
    if reasons:
        rules += reasons
        if reasons == ['2_by_prefix']:
            new_author = re.sub(r'^\s*[Bb]y\s+', '', old_author).strip(); rules.append('2_repair_strip_by')
        elif extracted:
            new_author = extracted; rules.append('2_repair_step1')
        else:
            a = isbn_author(isbn, handle)
            if a: new_author = a; rules.append('2_repair_isbn_cache')
            else: new_author = ''; rules.append('2_unresolved_null')
    t, fired = step3(t)
    rules += fired
    ov = overrides().get(handle or '')
    if ov:
        if 'display_title' in ov and ov['display_title'] != t:
            t = ov['display_title']; rules.append('override_title')
        if 'author' in ov and (ov['author'] or '') != new_author:
            new_author = ov['author'] or ''; rules.append('override_author')
    changed = t != old_title or new_author != old_author or bool(reasons and not old_author)
    return {'title': t, 'author': new_author, 'rules': rules, 'changed': changed, 'dirty': reasons}
