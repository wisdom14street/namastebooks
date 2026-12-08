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
    if re.search(r'ayurved|herbal medicine|infusions|calendar|further guide', t, I): return False   # 'further guide' = a sequel, not a first book
    starter = bool(_WITCH_START.search(t)) or bool(re.search(r"essential book of wicca|witches. bible|illuminated guide to wicca", t, I))
    return bool(_CRAFT.search(t)) and starter


def _vedic(t, tags, shelf, full):
    return bool(_VEDIC.search(t)) and not re.search(r'\breadings?\b|\bayurved|cooking|counsel|palmistry|secrets to happiness', t, I)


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


# Manifestation list: the book has to be about manifesting or the law of attraction, not just mention it.
# A match is the term in the main title (the part before a colon or dash, or the first ten words when there is no
# subtitle). Subtitle-only mentions such as "Everyday Tarot: ... Manifest Your Future" are out. The few titles
# below say in their subtitle that manifesting is the whole subject, and were checked one by one.
_MANIFEST_MAIN = _rx(r'manifest|law of attraction|law of assumption')
_MANIFEST_KEEP = _rx(r'^vortex\b|^attract it all|^beyond wanting|^money loves me|^soulmate secret|^raise your vibration: your guide|^from imagination to reality|'
                     r'^crystal grids: master the secrets of manifestation|^magical ever after|^growing big dreams|^creating money|'
                     r'^21 days to become a money magnet|^wealth witchery|^el diario de la chica con suerte')


def _main_title(t):
    main = re.split(r':| [-\u2013\u2014] ', t, maxsplit=1)[0]
    return ' '.join(main.split()[:10])


def _manifest(t, tags, shelf, full):
    if shelf in ('religions', 'fiction'): return False
    if re.search(r'trilogy|dying to be me|cancer|troubadour|embodying tara|hindu deities|manifesto', t, I): return False
    return bool(_MANIFEST_MAIN.search(_main_title(t))) or bool(_MANIFEST_KEEP.search(t))


def _afterlife(t, tags, shelf, full):
    if not _AFTER.search(t): return False
    return not re.search(r'life and (?:impeccable )?death|covid|jesus|break the norms|psychedelic|bhagavad gita for daily living|other side of nothing|diamonds from heaven', t, I)


def _gift(t, tags, shelf, full):
    # Only editions made to be given, or a boxed book-and-deck set. A plain hardcover "(H)" is not enough.
    if re.search(r'illustrated herbiary|tarot voor beginners', t, I): return False   # a plain hardcover, and a Dutch edition
    if shelf == 'sets':
        return not re.search(r'\bset of|volume set|2 volume|english and hindi', t, I)
    return bool(re.search(r'gift edition|deluxe|gilded|slipcase|silkbound|silk hardbound', full, I))


# Each page has a short `intro` above the books and a longer `about` block under the grid, both written for this site.
# Together they run about 120 to 250 words. Placeholders: {n} live book count, {lo}/{hi} lowest and highest price,
# {year} the calendar page's year.
PAGES = [
    {'key': 'crystal-guides', 'slug': 'crystal-books-to-start-with', 'h1': 'Crystal books to start with', 'rule': _crystals,
     'title': 'Crystal Books for Beginners and Everyday Use',
     'sub': 'Practical guides to choosing, cleansing and using stones.',
     'desc': 'Crystal guides and handbooks for people starting a collection: how to choose stones, what they are said to do, and simple rituals.',
     'intro': ['Handbooks and beginner guides to crystals and gemstones: how to choose stones, care for them, and use them in simple rituals and grids.'],
     'about_h': 'How to choose a first crystal book',
     'about': ['Crystal books tend to split into reference books, which list stone after stone with its properties, and how-to books, which tell you what to do with a stone once it is in your hand. This list leans toward the second kind and adds the handiest references, such as <em>Gemstones A to Z</em> and <em>Complete Crystal Handbook</em>.',
               'If you are just starting, look for a title with &ldquo;beginner&rdquo; or &ldquo;how to&rdquo; in its name. Books like <em>Crystals for Beginners</em> (there are two, by Karen Frazier and by Corrine Kenner) and Richard Webster&rsquo;s <em>How to Use a Crystal</em> explain cleansing, charging and simple ways to work with stones. Once you own a few, a themed book can take you further: <em>An Introduction to Crystal Grids</em> for layouts, <em>Everyday Crystal Rituals</em>, or the <em>Crystal Prescriptions</em> volumes by Judy Hall, which are arranged by complaint.',
               'Small editions are here too, such as the <em>Pocket Book of Stones</em> by Robert Simmons, which is easy to carry to a shop or a gem show. Keep in mind that these books write from inside the tradition, so they describe what stones are believed to do. The full <a href="/shop/crystal-books/">crystals shelf</a> also has books on single stones, such as moldavite and shungite, and on crystal magic.']},
    {'key': 'zodiac', 'slug': 'books-by-zodiac-sign', 'h1': 'Books by zodiac sign', 'rule': _signs,
     'title': 'Zodiac Books: One Book for Each Sign and Sun-Sign Guides',
     'sub': 'Sign-by-sign series and general guides to the twelve signs.',
     'desc': 'Books for each zodiac sign: self-care guides, sun-sign witchcraft, and general references on the signs.',
     'intro': ['Books about the zodiac signs: series with one small volume per sign, and guides that cover all twelve signs together.'],
     'about_h': 'Finding a book for your sign',
     'about': ['Two series here give each sign a book of its own. The <em>Little Book of Self-Care</em> series by Constance Stellas has a volume for every sign, built around small habits and reflections. <em>The Witch&rsquo;s Sun Sign Series</em> by Ivo Dominguez Jr. and co-authors looks at signs through a magical lens, with most of the twelve in stock. Either makes an easy present for someone whose birthday you know, because you can pick the matching volume.',
               'Other books cover the whole wheel. <em>Sun Sign Secrets</em>, <em>Sun Signs</em> by Sasha Fenton and Jonathan Dee, and Judy Hall&rsquo;s <em>Astrology Bible</em> go through the twelve signs one by one, while <em>Zodiac by Degrees</em> looks at the signs degree by degree. There are lighter takes too: <em>Poetry of the Zodiac</em>, <em>Flirting with the Zodiac</em>, a history of sun-sign astrology, and two <em>Crystal Zodiac</em> books that pair stones with signs.',
               'A sun sign is only one part of a birth chart. If you want to read your chart as a whole, with its houses, planets and aspects, the <a href="/shop/astrology-books/">astrology shelf</a> has the fuller guides, and the <a href="/reading-list/vedic-astrology-and-jyotish/">Vedic astrology list</a> covers the Indian system.']},
    {'key': 'witch-start', 'slug': 'witchcraft-for-beginners', 'h1': 'Witchcraft and Wicca for beginners', 'rule': _witch_start,
     'title': 'Witchcraft and Wicca for Beginners: Books to Start With',
     'sub': 'First books for a new practice: spells, herbs, candles and Wicca.',
     'desc': 'Beginner-friendly books on witchcraft, Wicca and practical magic, including candle magic, herb magic and moon spells.',
     'intro': ['Books for someone new to witchcraft or Wicca: plain introductions, and first books on a single tool such as candles, herbs, spell jars or the moon.'],
     'about_h': 'Where to begin with witchcraft or Wicca',
     'about': ['A good first book explains the basics before it gives you spells: what a circle is, how intent works, and how to keep a simple record of what you do. <em>Practical Magic for Beginners</em> by Maggie Haseman and <em>The Beginner&rsquo;s Guide to Wicca</em> by Kirsten Riddle are written for that stage, and <em>An Illuminated Guide to Wicca</em> teaches the same ground with illustrations.',
               'Another easy way in is one tool at a time. There are two <em>Candle Magic for Beginners</em> books here, plus <em>Moon Spells for Beginners</em>, <em>Plant Magic for the Beginner Witch</em>, <em>Your First Spell Jar (and 59 More)</em> and <em>Amulets &amp; Talismans for Beginners</em>. Each stays with one kind of practice, so you can try it without taking on everything at once.',
               'Wicca is a religion with its own traditions and initiatory lines. Witchcraft is a broader word that many people use for magical practice with or without a religion. Titles here lean one way or the other, so read the subtitle before you choose. Once you know which direction interests you, the <a href="/shop/witchcraft-wicca-pagan-books/">witchcraft shelf</a> and the <a href="/reading-list/spellbooks-and-grimoires/">spellbooks and grimoires list</a> go further.']},
    {'key': 'vedic', 'slug': 'vedic-astrology-and-jyotish', 'h1': 'Vedic astrology and Jyotish', 'rule': _vedic,
     'title': 'Vedic Astrology and Jyotish Books',
     'sub': 'Sidereal charts, nakshatras and the astrology of India.',
     'desc': 'Books on Vedic astrology (Jyotish): fundamentals, nakshatras, divisional charts, and how it compares with Western astrology.',
     'intro': ['Books on Jyotish, the astrology of India, from first introductions to studies of the nakshatras and the divisional charts.'],
     'about_h': 'Vedic and Western astrology, and where to start',
     'about': ['Jyotish measures the zodiac against the fixed stars, while most Western astrology measures it from the spring equinox. The two zodiacs have drifted apart over the centuries, so the same birth can fall in different signs in each system. Vedic astrology also has tools of its own: the 27 nakshatras, or lunar mansions; the divisional charts, which split the chart for particular areas of life; and the dashas, planetary periods used for timing.',
               'For a first book, <em>Vedic Astrology for Beginners</em> by Pamela McDonough, <em>Beneath a Vedic Sky</em> by William Levacy and David Frawley&rsquo;s <em>Astrology of the Seers</em> explain the system from the ground up. Readers who know the basics can move to Komilla Sutton&rsquo;s <em>Essentials of Vedic Astrology</em> or Bepin Behari&rsquo;s handbooks on planets in the signs and houses.',
               'Two books here are devoted to the nakshatras, by Sutton and by Dennis Harness, and Sutton&rsquo;s <em>Shodasha Varga</em> covers the sixteen divisional charts. Ashish Gujral&rsquo;s <em>Vedic and Western Astrology: An Integrated Framework</em> sets the two systems side by side, which helps if you already read Western charts. The wider <a href="/shop/astrology-books/">astrology shelf</a> holds both traditions.']},
    {'key': 'diaspora', 'slug': 'vodou-hoodoo-and-afro-caribbean-traditions', 'h1': 'Vodou, hoodoo and Afro-Caribbean traditions', 'rule': _diaspora,
     'title': 'Vodou, Hoodoo, Santer\u00eda and Yoruba Tradition Books',
     'sub': 'Religions and folk magic from West Africa, the Caribbean and the American South.',
     'desc': 'Books on Haitian Vodou, hoodoo and conjure, Santer\u00eda, Yoruba religion and If\u00e1, including a few in Spanish.',
     'intro': ['Books on Haitian Vodou, hoodoo and conjure, Santer\u00eda, and the Yoruba and If\u00e1 traditions, from introductions to practitioner handbooks.'],
     'about_h': 'Related traditions, each with its own practice',
     'about': ['These traditions share West and Central African roots and centuries of contact across the Atlantic, but they are not one thing. Haitian Vodou centers on the lwa. Cuban Santer\u00eda, or Lucum\u00ed, and If\u00e1 center on the orishas and their diviners. Dominican 21 Divisions has its own mysteries. Hoodoo, also called conjure or rootwork, is an African American folk-magic practice of the southern United States, often worked with roots, herbs, oils and household items rather than as a religion.',
               'For Vodou, Kenaz Filan&rsquo;s <em>Haitian Vodou Handbook</em> and Mambo Chita Tann&rsquo;s <em>Haitian Vodou</em> are good starting points. For the orishas, there is the <em>Handbook of Yoruba Religious Concepts</em> by Baba Ifa Karade and a set of books on single orishas by Awo Fa&rsquo;lokun Fatunmbi, while Ocha&rsquo;ni Lele writes on Afro-Cuban divination with the dilogg\u00fan and obi. Hoodoo readers can start with Donyae Coles&rsquo;s small <em>Hoodoo: A Little Introduction</em> or Miss Aida&rsquo;s handbooks.',
               'A few titles are in Spanish, including <em>Santer\u00eda cubana</em> by Ra\u00fal Ca\u00f1izares. Many of the religious books are written by initiates, and they describe traditions that are learned in person from elders, so read them as background rather than as a course of initiation.']},
    {'key': 'pocket', 'slug': 'pocket-sized-books', 'h1': 'Pocket-sized books', 'rule': _pocket,
     'title': 'Pocket-Sized Spiritual Books and Mini Editions',
     'sub': 'Small books to carry, give or keep by the bed.',
     'desc': 'Pocket editions and mini books on mindfulness, Buddhism, tarot and more, small enough for a coat pocket and priced for gifts.',
     'intro': ['Small-format books marked pocket, mini or tiny on the cover, from the Shambhala Pocket Classics to little crystal and tarot guides.'],
     'about_h': 'What is on the pocket list',
     'about': ['The heart of this list is the Shambhala Pocket Classics, a series of small editions of spiritual texts and teachings. It includes the <em>Dhammapada</em>, <em>Pocket Thich Nhat Hanh</em>, <em>Pocket Pema Chodron</em>, <em>The Pocket Dalai Lama</em>, <em>Pocket Rumi</em>, <em>Art of War</em> and <em>Art of Peace</em> by Morihei Ueshiba. Each is short enough to read a few pages at a time.',
               'Around them are other small editions: gilded pocket editions of classics such as <em>Art of War</em> and the <em>Egyptian Book of the Dead</em>, pocket guides to the chakras, the tarot and manifestation, and Philip Permutt&rsquo;s little pocket books on crystals. Every book on this list says pocket, mini or tiny in its title, so the whole page is small editions.',
               'Prices run from {lo} to {hi}, which makes these easy add-ons to an order or small presents. If you are looking for a gift that looks more special on the outside, the <a href="/reading-list/gift-editions-and-boxed-sets/">gift editions and boxed sets list</a> has slipcased and deluxe editions.']},
    {'key': 'calendars', 'slug': 'wall-calendars-planners-and-almanacs', 'h1': None, 'rule': None,
     'title': None,
     'sub': 'Wall calendars, datebooks and almanacs for the coming year.',
     'desc': None,
     'intro': ['{year} wall calendars, datebooks, planners and almanacs, from art calendars to moon-phase and astrological editions.'],
     'about_h': 'Choosing a {year} calendar',
     'about': ['There are three kinds of item here. Wall calendars hang up and are mostly about the artwork: Amber Lotus publishes many of them, with themes from mushrooms and horses to Frida Kahlo, trees of life and Thich Nhat Hanh. Datebooks and planners are for writing: the <em>We&rsquo;Moon Datebook</em>, Llewellyn&rsquo;s <em>Witches&rsquo; Datebook</em> and the <em>Astrology Diary</em> by Ana Leo give each day or week a space for notes. Almanacs, such as Llewellyn&rsquo;s <em>Witches&rsquo; Spell-A-Day Almanac</em>, mix a calendar with daily spells, lore and advice.',
               'Moon-phase calendars are popular with gardeners and anyone who follows lunar cycles. <em>We&rsquo;Moon on the Wall</em> and the <em>Lunar Calendar</em> mark the phases, and Llewellyn&rsquo;s <em>Astrological Calendar</em> and <em>Astrological Pocket Planner</em> add planetary positions.',
               'This list always shows the coming year&rsquo;s editions, so from late summer it moves on to the next year. Stock changes through the season, and popular designs can sell out. The <a href="/shop/guided-journals-almanacs/">journals, almanacs and calendars shelf</a> also has undated journals and workbooks.']},
    {'key': 'manifest', 'slug': 'manifestation-and-the-law-of-attraction', 'h1': 'Manifestation and the law of attraction', 'rule': _manifest,
     'title': 'Manifestation and Law of Attraction Books',
     'sub': 'Books whose subject is manifesting: intention, visualization and the law of attraction.',
     'desc': 'Books about manifestation and the law of attraction: practical guides, the Abraham-Hicks teachings, witchcraft takes on manifesting, and journals.',
     'intro': ['Books whose subject is manifestation and the law of attraction, from step-by-step workbooks to the Abraham-Hicks teachings and witchcraft takes on the idea.'],
     'about_h': 'The different voices on manifestation',
     'about': ['The books on this list share an idea, that what you focus on and intend shapes what comes next, but they come from very different places. Some are practical self-help, with steps and exercises, such as Roxie Nafousi&rsquo;s <em>Manifest: 7 Steps to Living Your Best Life</em>, <em>Manifesting Made Easy</em> and <em>Law of Attraction, Plain and Simple</em>. Some come from spiritual teachers: Esther and Jerry Hicks wrote several law of attraction books based on the Abraham teachings, including <em>Vortex</em> and <em>Money, and the Law of Attraction</em>.',
               'Others come through magic and ritual. <em>Manifesting by the Moon</em> works with lunar cycles, <em>Witch&rsquo;s Guide to Manifestation</em> and <em>Wealth Witchery</em> use spells, and <em>Crystal Grids</em> uses stone layouts. <em>From Imagination to Reality</em> is about the law of assumption, the idea that you manifest by living in the state of what you want. Two titles are in Spanish, including <em>Secretos ancestrales de manifestaci&oacute;n</em>.',
               'For money specifically, look at <em>Money Loves Me</em>, <em>Creating Money</em> and <em>21 Days to Become a Money Magnet</em>. If you like to write things down, <em>Manifestation Journal Magick</em> and the <em>Positive Manifestation Journal</em> give you prompts and scripting exercises. Only books whose main title is about manifesting are listed. None of them is financial advice; they are about mindset and practice.']},
    {'key': 'afterlife', 'slug': 'death-dying-and-the-afterlife', 'h1': 'Death, dying and the afterlife', 'rule': _afterlife,
     'title': 'Books on Death, Dying, Grief and the Afterlife',
     'sub': 'Near-death accounts, grief books and teachings on what comes after.',
     'desc': 'Books on death and dying, near-death experiences, grief, reincarnation and the afterlife, from Buddhist and spiritual traditions.',
     'intro': ['Books on death, dying, grief, near-death experiences and the afterlife, from the Tibetan Book of the Dead to accounts by mediums and researchers.'],
     'about_h': 'Books for grief, for dying, and for curiosity',
     'about': ['People come to these books for different reasons, and the list falls roughly into three groups. For grief, Megan Devine&rsquo;s <em>It&rsquo;s OK That You&rsquo;re Not OK</em> and the workbook <em>Entering the Healing Ground</em> by Francis Weller speak to people living with loss. For the end of life, the <em>Tibetan Book of the Dead</em> appears in several translations, alongside Sogyal Rinpoche&rsquo;s <em>Tibetan Book of Living and Dying</em> and Thich Nhat Hanh&rsquo;s <em>No Death, No Fear</em>.',
               'A third group looks at what might come after. There are accounts of near-death experiences, including Anita Moorjani&rsquo;s <em>Dying to Be Me</em>, books on after-death communication from mediums, and studies such as <em>Near-Death Experience in Ancient Civilizations</em>. Books on reincarnation, by Thich Nhat Hanh and by older New Thought writers such as W. W. Atkinson, round out the list.',
               'If you are grieving and not sure where to begin, a short, gentle book is often easier than a long study. These are spiritual books and are not a substitute for medical or bereavement care.']},
    {'key': 'gift', 'slug': 'gift-editions-and-boxed-sets', 'h1': 'Books to give: gift editions and boxed sets', 'rule': _gift,
     'title': 'Spiritual Book Gifts: Deluxe, Gilded and Boxed Editions',
     'sub': 'Gift editions, deluxe and slipcased editions, and book-and-deck sets.',
     'desc': 'Gift-ready spiritual books: gift editions, deluxe and gilded editions, slipcased classics and boxed book-and-deck sets.',
     'intro': ['Editions made to be given: gift, deluxe, gilded and slipcased editions, and boxed sets that pair a book with a deck of cards.'],
     'about_h': 'What makes an edition a gift',
     'about': ['Some books are printed as presents. Publishers mark them as gift, deluxe or slipcase editions, often with a cloth cover, gilded page edges or a slipcase. On this list that includes Thich Nhat Hanh&rsquo;s <em>How to Love</em>, <em>How to Relax</em> and <em>How to Fight</em> in hardcover gift editions, a deluxe <em>Alchemist</em>, the <em>Prophet</em> in a deluxe hardbound edition, and slipcased editions of the <em>Tao Te Ching</em>, the <em>Book of Five Rings</em> and the <em>Egyptian Book of the Dead</em>.',
               'The other half of the list is boxed sets that pair a full book with a deck of cards, such as the <em>Guided Tarot Box Set</em>, the <em>New Mythic Tarot Deck and Book Set</em> and several oracle sets. They suit someone who wants to start tarot or oracle reading and would like the guidebook and the cards to match. The <em>Four Agreements Toltec Wisdom Collection</em> is a boxed set of three books.',
               'This list takes editions whose title says gift edition, deluxe, gilded, slipcase or silkbound, plus the book-and-deck sets. A plain hardcover is not enough on its own. For small, inexpensive presents, see the <a href="/reading-list/pocket-sized-books/">pocket-sized books</a>.']},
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
            P['year'] = y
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
        fmt = {'n': n, 'lo': _money(min(prices)), 'hi': _money(max(prices)),
               'year': P.get('year', target_year(today)), 'next': P.get('year', target_year(today)) + 1}
        intro = ''.join(f'<p class="intro">{p.format(**fmt)}</p>' for p in P['intro'])
        counts = collections.Counter(x['aisle'] for x in xs)
        shelves = [k for k, _ in counts.most_common() if k in S.AISLES][:3]   # the shelves most of these books sit on
        L.append({'path': P['path'], 'key': P['key'], 'title': f"{P['title']} ({n} books) | Namaste Books",
                  'desc': f"{P['desc']} {n} in stock at Namaste Books.", 'h1': P['h1'], 'sub': f'{n} books in stock. {P["sub"]}',
                  'filter': {'list': P['key']}, 'intro': intro, 'shelves': shelves, 'n': n,
                  'about_h': (P.get('about_h') or '').format(**fmt),
                  'about': [p.format(**fmt) for p in P.get('about', [])]})
    return L


def with_footer_links(S, entries, landings):
    """Add a 'Keep browsing' block under each new list: the shelves it draws from and the other reading lists."""
    old = existing_reading_lists(S, landings)
    for e in entries:
        shelves = ''.join(f'<a class="chip" href="/shop/{S.AISLES[k][2]}/">{_esc(S.AISLES[k][0])}</a>' for k in e['shelves'])
        lists = ''.join(f'<a class="chip" href="{o["path"]}">{_esc(o["h1"])}</a>' for o in old + entries if o['path'] != e['path'])
        about = ''
        if e.get('about'):
            about = (f'<section class="wrap lp-about"><h2>{_esc(e["about_h"])}</h2>'
                     + ''.join(f'<p class="intro">{p}</p>' for p in e['about']) + '</section>')
        e['extra'] = about + (f'<section class="wrap"><div class="sechead"><h2>Keep browsing</h2></div>'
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
