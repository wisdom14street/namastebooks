"""Generated titles, meta descriptions and description clean-up for namastebooks.com product pages.

Decisions (Sahil, Dec 7, 2026, BOOKS:seo-plan):
  - Stop using the Shopify SEO title and meta on namastebooks.com; generate our own from the book's own page.
  - Site-side overrides in site/seo_overrides.json (keyed by handle) win over anything generated.
  - Keep the disclaimer sentences in descriptions.
  - Facts-only line for books with no description. Spanish copy for the Spanish-shelf books that had English copy.
Nothing here touches Shopify. Product JSON-LD "name" is left as it is (another worker owns it).
"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
BRAND_SUFFIX = ' | Namaste Books'

def _load(name, default):
    try:
        d = json.load(open(os.path.join(HERE, name)))
        return d
    except Exception:
        return default

_OV = _load('seo_overrides.json', {})
OVERRIDES = {k: v for k, v in _OV.items() if not k.startswith('_')} if isinstance(_OV, dict) else {}
_EX = _load('excluded_nonbooks.json', {})
EXCLUDED = _EX.get('items', {}) if isinstance(_EX, dict) else {}

def override(handle):
    return OVERRIDES.get(handle) or {}

# ------------------------------------------------------------------ description clean-up
LABEL_LI = re.compile(r'^\s*(authors?|title|illustrator|translator|editor|includes|isbn|publisher(/distributor)?|publisher|published by|type|format|sku|pages?|binding|language)\s*:', re.I)
JUNK = re.compile(r"^\s*(ordering online\??|see the rest of our (books|spiritual.*|selection.*)|browse more in our books\.?|prefer to see it first\??|"
                  r"what makes it special|at a glance|why you will love it|highlights|specifications|details|inside the book|shop locally.*|browse in person.*)\s*$", re.I)
LISTING_TALK = re.compile(r"\bthe listing (does not|doesn't) (state|say|specify|mention)\b|\bnamed on the listing\b|\bthis listing is for\b.*\bnot a\b", re.I)
AUTHOR_NAMED = re.compile(r"^\s*the author named on the listing is [^.]*\.\s*", re.I)
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]')
SHOP_BOILER = re.compile(r"available (from|at) namaste bookshop|spiritual and metaphysical (book )?selection|questions about size or availability|"
                         r"gift idea: a thoughtful book|a printed or media title available", re.I)

def _text(h):
    return html.unescape(re.sub(r'<[^>]+>', ' ', h or '')).replace('\xa0', ' ')

def clean_description(h):
    """Remove leaked label lines, storefront fragments, 'the listing does not state...' sentences and emoji from a
    cleaned product description. Disclaimer sentences are kept (Sahil, Dec 7, 2026)."""
    if not h: return ''
    def fix_ul(m):
        items = re.findall(r'<li>(.*?)</li>', m.group(0), re.S)
        keep = [i for i in items if not LABEL_LI.search(_text(i))]
        return '<ul>' + ''.join(f'<li>{i}</li>' for i in keep) + '</ul>' if keep else ''
    h = re.sub(r'<ul>.*?</ul>', fix_ul, h, flags=re.S)
    h = EMOJI.sub('', h)
    h = re.sub(r'<li>\s+', '<li>', h)
    def fix_p(m):
        inner = m.group(1)
        t = _text(inner).strip()
        if JUNK.match(t) or LABEL_LI.match(t) or SHOP_BOILER.search(t) and len(t) < 260:
            return ''
        # drop listing-talk sentences
        sents = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"“(])', inner)
        sents = [s for s in sents if not LISTING_TALK.search(_text(s))]
        inner = ' '.join(sents).strip()
        inner = AUTHOR_NAMED.sub('', inner)
        inner = EMOJI.sub('', inner)
        inner = re.sub(r'^(\s*(?:<b>)?)This book is listed as ([^<]*?)\.?\s*(</b>)?\s*$', r'\1\2.\3', inner)
        inner = re.sub(r'\s{2,}', ' ', inner).strip()
        if len(_text(inner).strip()) < 3: return ''
        return f'<p>{inner}</p>'
    h = re.sub(r'<p>(.*?)</p>', fix_p, h, flags=re.S)
    return h.strip()

def words(h):
    return len(re.findall(r"[\w’'-]+", _text(h)))

# ------------------------------------------------------------------ titles
def _sentences(t):
    parts = [x.strip() for x in re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ0-9"“¿¡(])', t) if x.strip()]
    out = []
    for p in parts:   # re-join splits after initials and abbreviations ("Jaq D. Hawkins", "Dr. X")
        if out and re.search(r'(\b[A-Z]|\b(?:Mr|Mrs|Ms|Dr|St|Jr|Sr|Mt|Rev|Prof|vs|No))\.$', out[-1]):
            out[-1] += ' ' + p
        else:
            out.append(p)
    return out

def _has_author(title, author):
    if not author: return True
    t = re.sub(r'\W+', '', title.lower())
    parts = [p for p in re.split(r'\s+', author) if len(p) > 2]
    return bool(parts) and re.sub(r'\W+', '', parts[-1].lower()) in t

def gen_title(title, author='', extra='', limit=65):
    """'{title} | Namaste Books'.
    Long title: drop the '| Namaste Books' suffix (Google adds the site name) rather than cutting the title."""
    title = re.sub(r'\s+', ' ', (title or '').strip())
    if extra: title = f'{title} ({extra})'
    with_author = f'{title} by {author}' if author and not _has_author(title, author) else None
    for c in ([with_author] if with_author else []) + [title]:
        if len(c) + len(BRAND_SUFFIX) <= limit: return c + BRAND_SUFFIX
    # Title alone is over `limit`: keep it whole. Google cuts the displayed title to fit and adds the site name;
    # a mid-title '…' would also make different editions of one book look identical.
    return title

# ------------------------------------------------------------------ meta descriptions
META_TAIL = ' Ships from NYC or pickup on 14th St.'
SKIP_META_SENT = re.compile(r"presented as|not (a|an) (proven|guarantee|substitute)|rather than (proven|verified)|seek qualified|not established medical|"
                            r"should not be understood|not independently|guarantee", re.I)


def _trim(t, limit):
    if len(t) <= limit: return t
    cut = t[:limit]
    # prefer a clause boundary
    for sep in ('; ', ': ', ', '):
        i = cut.rfind(sep)
        if i >= limit * 0.6: return cut[:i].rstrip(' ,;:') + '.'
    return cut.rsplit(' ', 1)[0].rstrip(' ,;:.') + '…'

def gen_meta(desc_html, fallback, limit=155):
    """First one or two sentences of the book's own cleaned description, trimmed to about 155 characters."""
    t = re.sub(r'\s+', ' ', _text(desc_html)).strip()
    ss = [s for s in _sentences(t) if not SKIP_META_SENT.search(s) and len(s) > 25]
    if not ss:
        return fallback
    out = ss[0]
    for s in ss[1:]:
        if len(out) + 1 + len(s) <= limit: out += ' ' + s
        else: break
    out = _trim(out, limit)
    if len(out) < 90 and len(out) + len(META_TAIL) <= limit + 5:
        out = out.rstrip() + META_TAIL
    return out

def facts_line(title, author, publisher, shelf_name, isbn='', lang='en'):
    """Short facts-only line for a book with no description anywhere (approved by Sahil, Dec 7, 2026)."""
    if lang == 'es':
        s = f'«{title}»' + (f', de {author}' if author else '')
        if publisher: s += f', publicado por {publisher}'
        s += f'. Está en nuestra sección de {shelf_name} en Namaste Books.'
        if isbn: s += f' ISBN {isbn}.'
        return s
    s = title + (f' by {author}' if author else '')
    if publisher: s += f', published by {publisher}'
    s += f'. It is on the {shelf_name} shelf at Namaste Books.'
    if isbn: s += f' ISBN {isbn}.'
    return s

# ------------------------------------------------------------------ structured data: seller, returns, shipping
# Published Shopify policies (refund policy updated Nov 17, 2026; shipping policy updated Nov 29, 2026), approved for
# the namastebooks.com schema by Sahil on Dec 7, 2026. schema.org cannot express "free at $100+": the $7.77 rate is the
# US standard rate for orders under $100 (up to 5 lb); orders of $100+ ship free.
SELLER = {"@type": "Organization", "name": "Namaste Books", "url": "https://namastebooks.com/"}
RETURN_POLICY = {"@type": "MerchantReturnPolicy", "applicableCountry": "US",
                 "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow", "merchantReturnDays": 14,
                 "returnMethod": "https://schema.org/ReturnByMail", "returnFees": "https://schema.org/RestockingFees",
                 "merchantReturnLink": "https://namastebookshop.com/policies/refund-policy"}
SHIPPING = {"@type": "OfferShippingDetails",
            "shippingRate": {"@type": "MonetaryAmount", "value": "7.77", "currency": "USD"},
            "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "US"},
            "deliveryTime": {"@type": "ShippingDeliveryTime",
                             "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 1, "unitCode": "DAY"},
                             "transitTime": {"@type": "QuantitativeValue", "minValue": 2, "maxValue": 5, "unitCode": "DAY"}}}
