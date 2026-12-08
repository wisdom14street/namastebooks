"""Reading-list landing pages for namastebooks.com.

Each page is a hand-written intro plus a rule that picks books out of the in-stock catalog. A rule looks at the
title (author tail removed), the tags and the shelf, never at the URL or handle. A page only appears when at least
MIN_BOOKS books match, so a thin list never gets published. The build, the sitemap and the tests all read PAGES.
"""
import collections, datetime, html as _html, re
from bookcls import split_author

MIN_BOOKS = 12
BASE = '/reading-list/'
I = re.I


def _rx(p, flags=I):
    return re.compile(p, flags)


_SIGNS = r'aries|taurus|gemini|cancer|leo|virgo|libra|scorpio|sagittarius|capricorn|aquarius|pisces'
_SIGN_SERIES = _rx(rf'\b(?:{_SIGNS}) witch\b|self-care for (?:{_SIGNS})\b')
_ZODIAC = _rx(r'\bzodiac\b|\bsun signs?\b')
_CRYSTAL = _rx(r'\bcrystals?\b|gemstones?|\bstones\b')
_CRYSTAL_HOW = _rx(r'beginner|introduc|\bbasics?\b|handbook|how to|guide|essential|a[\s\u2011-]?to[\s\u2011-]?z|\b101\b|practical|everyday|simple|rituals|starter|pocket|reference|sourcebook|prescriptions|complete')
_WITCH_START = _rx(r"beginner|\b101\b|getting started|get started|first spell|introduction|solitary|for the new|basics|starter|simple|your first")
_CRAFT = _rx(r"witch|wicca|pagan|magic|magick|spell|ritual|amulet|talisman|moon")
_VEDIC = _rx(r'vedic|jyotish|nakshatra|hindu astrology')
_DIASPORA = _rx(r'\bvoodoo\b|\bvodou\b|\bhoodoo\b|\borishas?\b|\bsanter[ií]a\b|\byoruba\b|\bif[aá]\b|\blwa\b|\bconjure\b|container conjure|conjuring the|rootwork|21 divisions|afro-cuban|candombl|diloggún|caribbean')
_POCKET = _rx(r'\bpocket\b|mini book|\(rp minis\)|tiny book|little pocket')
_CAL_WORD = _rx(r'calendar|calendario|planner|almanac|datebook|diary|ephemeris')
_MANIFEST_CORE = _rx(r'manifest(?!ations\b)|law of attraction|law of assumption')
_MANIFEST_SIDE = _rx(r'abundance|\bmoney\b|prosperity|wealth|\battract')
_AFTER = _rx(r'\bdying\b|\bdeath\b|\bgrief|bereave|near[\s\u2011-]death|after[\s\u2011-]death|afterlife|\bbardo\b|reincarnat|beyond the veil|life beyond|messages from (?:spirit|beyond|heaven)|from heaven|the other side|\bphowa\b|mourning|sorrow')


def short(title):
    return split_author(title or '')[0]


def target_year(today=None):
    """Calendars go on sale in autumn: from August on, the list follows next year's editions."""
    d = today or datetime.date.today()
    return d.year + 1 if d.month >= 8 else d.year


def _crystals(t, tags, shelf, full):
    return shelf in ('crystals', 'energy') and bool(_CRYSTAL.search(t)) and bool(_CRYSTAL_HOW.search(t))


def _signs(t, tags, shelf, full):
    if shelf in ('journals',): return False
    return bool(_SIGN_SERIES.search(t) or _ZODIAC.search(t))


def _witch_start(t, tags, shelf, full):
    if shelf not in ('witchcraft', 'herbs', 'divination'): return False
    if re.search(r'ayurved|herbal medicine|infusions|calendar', t, I): return False
    starter = bool(_WITCH_START.search(t)) or bool(re.search(r"essential book of wicca|witches. bible|illuminated guide to wicca", t, I))
    return bool(_CRAFT.search(t)) and starter


def _vedic(t, tags, shelf, full):
    return bool(_VEDIC.search(t)) and not re.search(r'\breadings?\b|\bayurved|cooking|counsel|palmistry', t, I)


def _diaspora(t, tags, shelf, full):
    return bool(_DIASPORA.search(t)) and not re.search(r'not always so|precious treasury|wiccan self-care', t, I)


def _pocket(t, tags, shelf, full):
    # Keep to titles that say pocket, mini or tiny, so every book on the page really is a small edition.
    if shelf in ('fiction',): return False
    if re.search(r'kama sutra|planner|ephemeris|your pocket|in your pocket|full of money', t, I): return False
    return bool(_POCKET.search(t))


def calendars_rule(year):
    def rule(t, tags, shelf, full):
        return str(year) in full and bool(_CAL_WORD.search(full)) and shelf != 'spanish'
    return rule


def _manifest(t, tags, shelf, full):
    if shelf in ('religions', 'fiction'): return False
    if re.search(r'trilogy|dying to be me|cancer|troubadour|embodying tara|hindu deities', t, I): return False
    if _MANIFEST_CORE.search(t): return True
    # Money and abundance books join only when the title is about creating or attracting it.
    return bool(_MANIFEST_SIDE.search(t)) and bool(re.search(r'creat|attract|magnet|secret|inner path|unlimited|financial sorcery|law of divine compensation|money loves|energy of money|at peace with money|cosmic currency|zenvesting', t, I))


def _afterlife(t, tags, shelf, full):
    if not _AFTER.search(t): return False
    return not re.search(r'life and (?:impeccable )?death|covid|jesus|break the norms|psychedelic|bhagavad gita for daily living|other side of nothing|diamonds from heaven', t, I)


def _gift(t, tags, shelf, full):
    # Only editions made to be given, or a boxed book-and-deck set. A plain hardcover "(H)" is not enough.
    if shelf == 'sets':
        return not re.search(r'\bset of|volume set|2 volume|english and hindi', t, I)
    return bool(re.search(r'gift edition|deluxe|gilded|slipcase|silkbound|silk hardbound', full, I))


# Each intro is written for this site. {n} is the live book count, {lo}/{hi} the lowest and highest price.
PAGES = [
    {'key': 'crystal-guides', 'slug': 'crystal-books-to-start-with', 'h1': 'Crystal books to start with', 'rule': _crystals,
     'title': 'Crystal Books for Beginners and Everyday Use', 'shelves': ['crystals', 'energy', 'witchcraft'],
     'sub': 'Practical guides to choosing, cleansing and using stones.',
     'desc': 'Crystal guides and handbooks for people starting a collection: how to choose stones, what they are said to do, and simple rituals.',
     'intro': ['Most crystal books fall into two kinds: encyclopedias you look things up in, and short guides that tell you what to do with a stone once it is in your hand. This list is the second kind plus the handiest references: beginner guides, A-to-Z directories, grid layouts and everyday ritual books.',
               'They are written from the point of view of the tradition, so a book will tell you what stones are believed to do rather than prove it. If you want a single volume to keep beside a collection, look at the handbooks first; if you are still deciding whether crystals are for you, a pocket-size title costs the least.']},
    {'key': 'zodiac', 'slug': 'books-by-zodiac-sign', 'h1': 'Books by zodiac sign', 'rule': _signs,
     'title': 'Zodiac Books: One Book for Each Sign and Sun-Sign Guides', 'shelves': ['astrology', 'witchcraft'],
     'sub': 'Sign-by-sign series and general guides to the twelve signs.',
     'desc': 'Books for each zodiac sign: self-care guides, sun-sign witchcraft, and general references on the signs.',
     'intro': ['If you know your sign and want a book that is about it, start here. Some series publish one small volume per sign, such as the Little Book of Self-Care series and the Witch\u2019s Sun Sign Series, so you can find yours or give someone theirs. Others, such as sun-sign guides and zodiac references, cover all twelve at once.',
               'A sign-by-sign book is a light read and an easy gift. For a deeper look at your own birth chart, the full <a href="/shop/astrology-books/">astrology shelf</a> has guides to the houses, planets and transits.']},
    {'key': 'witch-start', 'slug': 'witchcraft-for-beginners', 'h1': 'Witchcraft and Wicca for beginners', 'rule': _witch_start,
     'title': 'Witchcraft and Wicca for Beginners: Books to Start With', 'shelves': ['witchcraft', 'herbs', 'divination'],
     'sub': 'First books for a new practice: spells, herbs, candles and Wicca.',
     'desc': 'Beginner-friendly books on witchcraft, Wicca and practical magic, including candle magic, herb magic and moon spells.',
     'intro': ['These are the books written for someone starting out: plain explanations, small spells and a gentle order to do things in. Some focus on a single tool, such as candles, herbs, jars or the moon, which is an easy way in because you only need to learn one thing at a time.',
               'Wicca is a specific religion with its own tradition, and witchcraft is a wider craft that people practice with or without a religion. Some of these books teach one and some the other, so check the subtitle before you buy. Once you know what you want to practice, the main <a href="/shop/witchcraft-wicca-pagan-books/">witchcraft shelf</a> goes much further.']},
    {'key': 'vedic', 'slug': 'vedic-astrology-and-jyotish', 'h1': 'Vedic astrology and Jyotish', 'rule': _vedic,
     'title': 'Vedic Astrology and Jyotish Books', 'shelves': ['astrology', 'hindu-yoga'],
     'sub': 'Sidereal charts, nakshatras and the astrology of India.',
     'desc': 'Books on Vedic astrology (Jyotish): fundamentals, nakshatras, divisional charts, and how it compares with Western astrology.',
     'intro': ['Jyotish, the astrology of India, reads the sky against the fixed stars instead of the seasons, so a chart often looks quite different from a Western one. Its own tools include the 27 nakshatras, or lunar mansions, the divisional charts and the planetary periods.',
               'Beginners will find introductions that explain the system from scratch. People who already read charts can go to the books on the nakshatras and divisional charts, or to the one that sets Vedic and Western methods side by side.']},
    {'key': 'diaspora', 'slug': 'vodou-hoodoo-and-afro-caribbean-traditions', 'h1': 'Vodou, hoodoo and Afro-Caribbean traditions', 'rule': _diaspora,
     'title': 'Vodou, Hoodoo, Santer\u00eda and Yoruba Tradition Books', 'shelves': ['religions', 'witchcraft', 'divination'],
     'sub': 'Religions and folk magic from West Africa, the Caribbean and the American South.',
     'desc': 'Books on Haitian Vodou, hoodoo and conjure, Santer\u00eda, Yoruba religion and Ifá, including a few in Spanish.',
     'intro': ['These traditions are related but not the same. Vodou, Santer\u00eda and Ifá are religions with their own spirits, initiations and elders. Hoodoo, or conjure, is an American folk-magic practice built on rootwork, with African, Native and European sources. Books here cover each, from first introductions to practical handbooks.',
               'Read them as you would any book on a living religion: as a window, not a manual to initiation. The handbooks and histories give the background, and a few titles are written in Spanish by practitioners of Santer\u00eda and Ifá.']},
    {'key': 'pocket', 'slug': 'pocket-sized-books', 'h1': 'Pocket-sized books', 'rule': _pocket,
     'title': 'Pocket-Sized Spiritual Books and Mini Editions', 'shelves': ['buddhism', 'meditation', 'spirit'],
     'sub': 'Small books to carry, give or keep by the bed.',
     'desc': 'Pocket editions and mini books on mindfulness, Buddhism, tarot and more, small enough for a coat pocket and priced for gifts.',
     'intro': ['Small books suit reading a page at a time: on a train, before sleep, between meetings. The list takes in the Shambhala Pocket Classics, a few gilded pocket editions of classics, and other little editions marked pocket or mini.',
               'They also make easy presents. Prices run from {lo} to {hi}, so a few can go into one parcel.']},
    {'key': 'calendars', 'slug': 'wall-calendars-planners-and-almanacs', 'h1': None, 'rule': None,
     'title': None, 'shelves': ['journals', 'astrology', 'witchcraft'],
     'sub': 'Wall calendars, datebooks and almanacs for the coming year.',
     'desc': None,
     'intro': ['Yearly calendars and almanacs go out of date, so this page always follows the coming year. It gathers wall calendars from Amber Lotus, Llewellyn\u2019s almanacs and datebooks, and the We\u2019Moon moon-phase calendar and datebook, among others.',
               'The wall calendars are artwork you hang up; the almanacs and datebooks are for planting, planning and moon-phase notes. The stock changes through the season, and popular editions can sell out.']},
    {'key': 'manifest', 'slug': 'manifestation-and-the-law-of-attraction', 'h1': 'Manifestation and the law of attraction', 'rule': _manifest,
     'title': 'Manifestation, Abundance and Law of Attraction Books', 'shelves': ['self-help', 'spirit', 'witchcraft'],
     'sub': 'Books on setting an intention, shaping a habit and attracting what you want.',
     'desc': 'Manifestation, abundance and law of attraction books: practical guides, spiritual teachings, money magic and journals.',
     'intro': ['The same idea shows up in very different books: that attention and intention shape what happens next. Some titles treat it as practical psychology, with steps, scripts and journal prompts. Some come from spiritual teachers and channeled material, and some from witchcraft, where it becomes spells and moon work.',
               'Pick the voice that suits you. If you like a workbook, look for the journals. If you prefer a long read, the Abraham-Hicks titles and the New Thought classics have been in print for years. Money-focused books are in here too.']},
    {'key': 'afterlife', 'slug': 'death-dying-and-the-afterlife', 'h1': 'Death, dying and the afterlife', 'rule': _afterlife,
     'title': 'Books on Death, Dying, Grief and the Afterlife', 'shelves': ['buddhism', 'esoteric', 'spirit'],
     'sub': 'Near-death accounts, grief books and teachings on what comes after.',
     'desc': 'Books on death and dying, near-death experiences, grief, reincarnation and the afterlife, from Buddhist and spiritual traditions.',
     'intro': ['People come to these books after a loss, near the end of a life, or out of plain curiosity about what death means. They sit in several traditions: the Tibetan Book of the Dead and its modern commentaries, accounts of near-death experiences, and books on mediumship and after-death communication.',
               'Some are for those who are grieving, some for those who are dying, and some for anyone thinking about reincarnation. If you are not sure where to begin, a short book from a teacher such as Thich Nhat Hanh is a gentle place to start. These are spiritual books and are not a substitute for medical or bereavement care.']},
    {'key': 'gift', 'slug': 'gift-editions-and-boxed-sets', 'h1': 'Books to give: gift editions and boxed sets', 'rule': _gift,
     'title': 'Spiritual Book Gifts: Deluxe, Gilded and Boxed Editions', 'shelves': ['sets', 'buddhism', 'self-help'],
     'sub': 'Gift editions, deluxe and slipcased editions, and book-and-deck sets.',
     'desc': 'Gift-ready spiritual books: gift editions, deluxe and gilded editions, slipcased classics and boxed book-and-deck sets.',
     'intro': ['A book that arrives as a slipcased classic, a gilded pocket edition or a boxed set feels like a present before it is opened. This list pulls together the editions publishers label as gift, deluxe or slipcase, from across the shelves, so you can compare them in one place.',
               'Boxed sets with a full book and a card deck are here too, and are an easy way to give someone a first tarot or oracle practice.']},
]


def _money(v):
    return f'${v:,.2f}'.replace('.00', '')


def page_defs(today=None):
    """The page list with the calendar year filled in for the yearly calendar page."""
    y = target_year(today)
    out = []
    for P in PAGES:
        P = dict(P)
        if P['key'] == 'calendars':
            P['rule'] = calendars_rule(y)
            P['h1'] = f'Calendars and almanacs for {y}'
            P['title'] = f'{y} Calendars, Planners and Almanacs'
            P['desc'] = f'{y} wall calendars, datebooks, planners and almanacs: lunar, witch, astrology and nature editions.'
        P['path'] = BASE + P['slug'] + '/'
        out.append(P)
    return out


def matches(P, title, tags, shelf):
    return bool(P['rule'](short(title), tags or [], shelf, title or ''))


def _esc(t):
    return _html.escape(t, quote=True)


def existing_reading_lists(S, landings):
    return [L for L in landings if L['path'].startswith(BASE) and 'key' not in L]


def published(S, today=None):
    """New landing pages that have at least MIN_BOOKS cards in stock, counted the way the page grid counts them."""
    cards = getattr(S, 'leaders', None) or S.products
    L = []
    for P in page_defs(today):
        xs = [x for x in cards if P['key'] in x.get('lists', ())]
        n = len(xs)
        if n < MIN_BOOKS: continue
        prices = [x['price'] for x in xs]
        fmt = {'n': n, 'lo': _money(min(prices)), 'hi': _money(max(prices))}
        intro = ''.join(f'<p class="intro">{p.format(**fmt)}</p>' for p in P['intro'])
        counts = collections.Counter(x['aisle'] for x in xs)
        shelves = [k for k, _ in counts.most_common() if k in S.AISLES][:3]   # the shelves most of these books sit on
        L.append({'path': P['path'], 'key': P['key'], 'title': f"{P['title']} ({n} books) | Namaste Books",
                  'desc': f"{P['desc']} {n} in stock at Namaste Books.", 'h1': P['h1'], 'sub': f'{n} books in stock. {P["sub"]}',
                  'filter': {'list': P['key']}, 'intro': intro, 'shelves': shelves, 'n': n})
    return L


def with_footer_links(S, entries, landings):
    """Add a 'Keep browsing' block under each new list: the shelves it draws from and the other reading lists."""
    old = existing_reading_lists(S, landings)
    for e in entries:
        shelves = ''.join(f'<a class="chip" href="/shop/{S.AISLES[k][2]}/">{_esc(S.AISLES[k][0])}</a>' for k in e['shelves'])
        lists = ''.join(f'<a class="chip" href="{o["path"]}">{_esc(o["h1"])}</a>' for o in old + entries if o['path'] != e['path'])
        e['extra'] = (f'<section class="wrap"><div class="sechead"><h2>Keep browsing</h2></div>'
                      f'<p class="intro">Shelves most of these books come from</p><div class="chips">{shelves}<a class="chip" href="/shelves/">Every shelf</a></div>'
                      f'<p class="intro">Other reading lists</p><div class="chips">{lists}</div></section>')
    return entries


def shelves_section(S, entries, landings):
    """A 'Reading lists' block for the Every shelf page."""
    items = existing_reading_lists(S, landings) + entries
    if not items: return ''
    chips = ''.join(f'<a class="chip" href="{L["path"]}">{_esc(L["h1"])}</a>' for L in items)
    return (f'<h2>Reading lists</h2><p>Lists that cut across the shelves: a subject, a kind of book, or a way to start.</p>'
            f'<div class="chips">{chips}</div>')
