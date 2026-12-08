"""Author pages for namastebooks.com, built from the CLEANED author of each book (Phase 1.3 output + curated overrides).

- One page per real author: spelling variants (case, accents, initials spacing, hyphens, "Dr."/"PhD") are grouped by a
  normalized key, plus hand-checked aliases in site/catalog_overrides.json ("author_aliases").
- Publishers/imprints listed in "not_authors" never get an author page.
- Slugs keep accented letters as their base letter (Estés -> estes, Däniken -> daniken). Old accent-stripped slugs
  (est-s, d-niken) and merged duplicates (louise-l-hay) become redirect stubs (see redirects.py).
- A page exists when the author has MIN_TITLES in-stock titles, or had a live author page before and still has
  KEEP_EXISTING_MIN (so an existing page does not flap off when one copy sells out).
"""
import json, os, re, unicodedata
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_TITLES = 3
KEEP_EXISTING_MIN = 2
_SPACES = dict.fromkeys(map(ord, '\u00a0\u202f\u2009\u2007\u200a\u200b'), ' ')

def norm(s):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', s or '').translate(_SPACES)).strip()

def fold(s):
    s = ''.join(c for c in unicodedata.normalize('NFKD', norm(s)) if not unicodedata.combining(c)).lower()
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9]+', ' ', s)).strip()

def key(s):
    """Identity key: accent/case/punctuation-insensitive, joins spaced initials, drops Dr./PhD/MD."""
    f = fold(s)
    f = re.sub(r'^(dr|doctor) ?', '', f)
    f = re.sub(r' (phd|ph d|md)$', '', f)
    out = []
    for t in f.split():
        if len(t) == 1 and out and len(out[-1]) <= 2 and out[-1].isalpha():
            out[-1] += t
        else:
            out.append(t)
    return ' '.join(out)

def slug(n):
    """Accent-safe slug: Estés -> estes."""
    s = ''.join(c for c in unicodedata.normalize('NFKD', norm(n)) if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def legacy_slug(n):
    """The old slug rule (no unicode folding), kept only to recognise old author URLs."""
    return re.sub(r'[^a-z0-9]+', '-', (n or '').lower()).strip('-')

def _load():
    try:
        d = json.load(open(os.path.join(HERE, 'catalog_overrides.json')))
    except Exception:
        d = {}
    aliases = {key(a): b for a, b in (d.get('author_aliases') or {}).items()}
    ALIAS_TARGETS.clear()
    for a, b in (d.get('author_aliases') or {}).items():
        ALIAS_TARGETS[key(b)] = b
    not_authors = {key(a) for a in (d.get('not_authors') or [])}
    return aliases, not_authors

ALIAS_TARGETS = {}
ALIASES, NOT_AUTHORS = _load()

def canon_key(author):
    k = key(author)
    seen = set()
    while k in ALIASES and k not in seen:
        seen.add(k); k = key(ALIASES[k])
    return k

def display_name(variants, alias_target=None):
    """Pick the spelling to show: an alias target if given, else the most common, preferring accented / no honorific."""
    if alias_target:
        return alias_target
    def score(item):
        name, n = item
        accented = any(ord(c) > 127 for c in unicodedata.normalize('NFC', name))
        honorific = bool(re.match(r'^(dr|doctor)\b', name, re.I) or re.search(r'\b(phd|ph\.d|md)\.?$', name, re.I))
        spaced_hyphen = bool(re.search(r'\s-\s|\s-|\s?\u2010\s', name))
        allcaps = name.isupper() and len(name) > 3
        shouting = sum(1 for w in name.split()[1:] if len(w) > 2 and w.isupper())   # "OSHO" alone is fine, "LaVEY" is not
        return (not honorific, not spaced_hyphen, n, accented, not allcaps, -shouting)
    name = max(variants.items(), key=score)[0]
    name = re.sub(r'^(?:Dr\.?|Doctor)\s*(?=[A-Z])', '', name)
    name = re.sub(r'\s*,?\s+(?:Ph\.?D\.?|MD)$', '', name)
    name = re.sub(r'\s+-\s+|\s+-|-\s+', '-', name)
    return name

class AuthorIndex:
    def __init__(self):
        self.variants = defaultdict(Counter)      # canon key -> Counter(spelling)
        self.handles = defaultdict(list)          # canon key -> product handles
        self.shelves = defaultdict(Counter)       # canon key -> Counter(shelf key)
        self.slug_keys = defaultdict(set)         # any slug (new or legacy, any spelling) -> canon keys
        self.pages = {}                           # slug -> {'key','name','n'}
        self.key_page = {}                        # canon key -> slug of its page
        self.alias_targets = ALIAS_TARGETS

    def add(self, author, handle, shelf):
        a = norm(author)
        if not a:
            return
        k = canon_key(a)
        self.variants[k][a] += 1
        self.handles[k].append(handle)
        if shelf:
            self.shelves[k][shelf] += 1
        for s in (slug(a), legacy_slug(a)):
            if s:
                self.slug_keys[s].add(k)

    def name_of(self, k):
        return display_name(self.variants[k], self.alias_targets.get(k))

    def build_pages(self, previous_author_slugs=()):
        prev = set(previous_author_slugs)
        for k, var in self.variants.items():
            if k in NOT_AUTHORS:
                continue
            n = sum(var.values())
            slugs = {s for s, ks in self.slug_keys.items() if k in ks}
            had_page = bool(slugs & prev)
            if n >= MIN_TITLES or (had_page and n >= KEEP_EXISTING_MIN):
                name = self.name_of(k)
                s = slug(name)
                if s in self.pages and self.pages[s]['key'] != k:
                    continue   # slug collision between two different authors: keep the first, skip (reported by tests)
                self.pages[s] = {'key': k, 'name': name, 'n': n}
                self.key_page[k] = s
        return self.pages

    def register_variant(self, author):
        """Remember a spelling (e.g. from the old title parse or a sold-out book) so its slug resolves, without counting it."""
        a = norm(author)
        if not a:
            return
        k = canon_key(a)
        for s in (slug(a), legacy_slug(a)):
            if s:
                self.slug_keys[s].add(k)

    def target_for_slug(self, s):
        """Where an old author URL /authors/<s>/ should go: its page, or None if the author has no page."""
        ks = self.slug_keys.get(s, set())
        pages = {self.key_page[k] for k in ks if k in self.key_page}
        if len(pages) == 1:
            return '/authors/' + pages.pop() + '/'
        return None

    def shelf_for_slug(self, s):
        ks = self.slug_keys.get(s, set())
        c = Counter()
        for k in ks:
            c.update(self.shelves[k])
        return c
