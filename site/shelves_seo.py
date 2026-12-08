"""Shelf and reading-list SEO for namastebooks.com: retitled shelf pages, hand-written shelf copy, reading-list links.

Sahil, Dec 7, 2026 (BOOKS:seo-plan). Product pages now canonical to namastebookshop.com, so the shelf, reading-list
and author pages are what namastebooks.com can rank for. Copy is written for this site only (sister-site rule:
original wording, no doorway pages). Facts come from the shelf definitions in sitecopy.py and the books on the shelf;
notable titles are picked at build time from the books actually in stock and linked.

Placeholders in 'copy' are filled by the build:
  {n}        books in stock on the shelf
  {notable}  3-5 linked in-stock titles (best-seller order, with a cover)
  {beginner} linked in-stock beginner titles, or '' when the shelf has none
  {lists}    linked reading lists related to the shelf, or ''
"""

SHELVES = {
 'tarot': {
   'title': 'Tarot Books for Beginners & Experienced Readers',
   'h1': 'Tarot Books',
   'meta': 'Tarot books on card meanings, spreads, tarot history and reading for yourself or others, from first-deck guides to advanced references.',
   'lists': ['learning-tarot'],
   'copy': [
     '<p>The tarot shelf holds {n} books about the 78-card deck: what each card shows, how to lay out a spread, and where the tarot came from. Some are written for someone who has just bought a first deck. Others are long references that experienced readers keep on the table while they read.</p>',
     '<p>A good place to begin is a guide that walks through the Major Arcana and then the four suits of the Minor Arcana, with a few simple spreads to try. From there, readers often move on to books about spreads, reversals, or reading for other people, and to histories of the Rider-Waite-Smith, Thoth and Marseille traditions. Our <a href="/reading-list/learning-tarot/">Learning tarot</a> reading list gathers the titles that teach the cards from the start.</p>',
     '<p>{notable}</p>',
     '<p>If you are choosing a deck as well as a book, the <a href="/shop/book-and-deck-sets/">Book &amp; Deck Sets</a> shelf has boxed sets where a full book comes with its own cards. For oracle cards, runes and other ways of asking questions, see <a href="/shop/divination-psychic-books/">Runes, Pendulums &amp; Psychic Arts</a>.</p>'],
 },
 'astrology': {
   'title': 'Astrology Books: Birth Charts, Signs & Transits',
   'h1': 'Astrology Books',
   'meta': 'Astrology books on birth charts, the signs, houses, planets, transits and Vedic astrology, including beginner guides and reference handbooks.',
   'lists': ['moon-books'],
   'copy': [
     '<p>There are {n} books on the astrology shelf, covering Western and Vedic astrology: how to read a birth chart, what the signs, houses and planets mean, and how transits and progressions are used to look at timing.</p>',
     '<p>Newcomers usually start with a book that explains the twelve signs and the planets, then learn to put them together in a chart. More advanced readers look for books on aspects, synastry (comparing two charts), horary questions, or the lunar nodes. The shelf also has birthday books and astrological calendars that follow the moon through the year; our <a href="/reading-list/moon-books/">Books about the moon</a> list collects moon titles from every shelf.</p>',
     '<p>{notable}</p>',
     '<p>Numerology sits here too, since many readers study it alongside charts. For Chinese astrology and the Chinese calendar, see the <a href="/shop/feng-shui-chinese-wisdom-books/">Taoism, Feng Shui &amp; Chinese Wisdom</a> shelf.</p>'],
 },
 'divination': {
   'title': 'Divination Books: Runes, Pendulums, I Ching & More',
   'h1': 'Runes, Pendulums &amp; Psychic Arts',
   'meta': 'Divination books on runes, pendulums, the I Ching, numerology, palmistry, Lenormand and developing intuition.',
   'lists': [],
   'copy': [
     '<p>This shelf brings together {n} books on ways of divining other than tarot: casting runes, using a pendulum, reading the I Ching, numerology, palmistry, tea leaves, Lenormand cards, and books on developing psychic ability and intuition.</p>',
     '<p>Each method has its own history and its own set of symbols. Rune books usually cover the Elder Futhark, its meanings and casting layouts. I Ching books translate and comment on the 64 hexagrams. Palmistry books map the lines and mounts of the hand, and Lenormand books give keywords and combinations for the 36 cards. Books on psychic development tend to focus on exercises for noticing impressions, dreams and hunches.</p>',
     '<p>{notable}</p>',
     '<p>For tarot, see the <a href="/shop/tarot-books/">Tarot Books</a> shelf. Dream interpretation is on <a href="/shop/dream-books/">Dreams &amp; Astral Travel</a>, and numerology that is used with astrology is on <a href="/shop/astrology-books/">Astrology</a>.</p>'],
 },
 'crystals': {
   'title': 'Crystal Books for Beginners & Collectors',
   'h1': 'Crystal Books',
   'meta': 'Crystal books for beginners and collectors: stone references, crystal healing guides and lore about gems and minerals.',
   'lists': [],
   'copy': [
     '<p>The crystals and stones shelf has {n} books: illustrated references that list stones one by one, guides for beginners, and books on the lore and traditional uses of gems and minerals.</p>',
     '<p>Reference books usually give each stone’s colour, mineral family and traditional associations, often with photographs, which makes them handy next to a collection. Beginner books explain how people choose, cleanse and arrange stones, and how crystals are used in meditation. Other titles look at crystals through folklore, history or the earth sciences.</p>',
     '<p>{notable}</p>',
     '<p>Books that use stones in spells or seasonal ritual are also on <a href="/shop/witchcraft-wicca-pagan-books/">Witchcraft, Wicca &amp; Paganism</a>. For the crystal and gemstone specimens themselves, visit Namaste Bookshop at 2 West 14th Street; this site lists books.</p>'],
 },
 'dreams': {
   'title': 'Dream Books: Dream Dictionaries & Lucid Dreaming',
   'h1': 'Dreams &amp; Astral Travel',
   'meta': 'Dream dictionaries, books on lucid dreaming, dreamwork and astral projection, for readers curious about the meaning of dreams.',
   'lists': [],
   'copy': [
     '<p>There are {n} books on the dreams and astral travel shelf: dream dictionaries that list symbols and their traditional interpretations, guides to keeping a dream journal, books on lucid dreaming, and accounts of astral projection and out-of-body experience.</p>',
     '<p>A dream dictionary is a reference you dip into after waking, looking up a place, animal or feeling from the night. Dreamwork books take a different approach, suggesting ways to revisit a dream through writing, drawing or conversation. Lucid dreaming guides describe techniques for becoming aware inside a dream, and astral travel books describe the experience of feeling apart from the body.</p>',
     '<p>{notable}</p>',
     '<p>Buddhist dream yoga is on the <a href="/shop/buddhism-meditation-books/">Buddhism &amp; Zen</a> shelf, and books on symbols more broadly are on <a href="/shop/esoteric-occult-books/">Esoteric, Occult &amp; Mystery Schools</a>.</p>'],
 },
 'angels': {
   'title': 'Angel & Spirit Guide Books',
   'h1': 'Angels &amp; Spirit Guides',
   'meta': 'Books about angels, archangels, spirit guides and ascended masters, from angel reference books to daily message books.',
   'lists': [],
   'copy': [
     '<p>This shelf has {n} books about angels, archangels, spirit guides and the ascended masters. It includes reference books that describe the archangels one by one, books of short daily messages, and guides to noticing and working with angelic help.</p>',
     '<p>Angels appear in Jewish, Christian and Islamic tradition, and many books here retell those stories and describe the roles given to Michael, Gabriel, Raphael, Uriel and others. Modern angel books often focus on personal practice: asking for guidance, reading signs, or using angel oracle cards. Books on spirit guides and ascended masters come from the spiritualist and New Thought traditions.</p>',
     '<p>{notable}</p>',
     '<p>Oracle decks that come with a guidebook are on <a href="/shop/book-and-deck-sets/">Book &amp; Deck Sets</a>, and angel numbers are also covered on <a href="/shop/divination-psychic-books/">Runes, Pendulums &amp; Psychic Arts</a>.</p>'],
 },
 'energy': {
   'title': 'Chakra, Reiki & Energy Healing Books',
   'h1': 'Chakras, Reiki &amp; Energy Work',
   'meta': 'Books on the chakra system, Reiki manuals, auras, qigong and sound healing, for beginners and practitioners.',
   'lists': ['chakra-books'],
   'copy': [
     '<p>The energy shelf holds {n} books on the chakra system, Reiki, auras, qigong, sound and other forms of energy work.</p>',
     '<p>Chakra books describe the seven main chakras, their traditional colours and symbols, and practices such as meditation, visualisation or sound for each one. Our <a href="/reading-list/chakra-books/">Understanding the chakras</a> reading list gathers these titles. Reiki manuals explain the history of Reiki, the hand positions and the symbols taught at each level; many are written as companions to a Reiki class rather than as a substitute for one. Qigong books describe moving and breathing exercises from Chinese tradition.</p>',
     '<p>{notable}</p>',
     '<p>Hands-on massage and physical health programs are on <a href="/shop/bodywork-health-nutrition-books/">Bodywork, Health &amp; Nutrition</a>. Yoga philosophy is on <a href="/shop/hinduism-yoga-vedanta-books/">Hinduism, Yoga &amp; Vedanta</a>.</p>'],
 },
 'herbs': {
   'title': 'Herbal, Ayurveda & Aromatherapy Books',
   'h1': 'Herbs, Ayurveda &amp; Plant Lore',
   'meta': 'Herbals, books on Ayurveda, aromatherapy and incense, and the folklore of plants, for readers interested in traditional plant knowledge.',
   'lists': [],
   'copy': [
     '<p>There are {n} books on the herbs, Ayurveda and plant lore shelf: herbals that describe plants one by one, books on Ayurveda, guides to essential oils and aromatherapy, books about incense, and folklore about plants and trees.</p>',
     '<p>Herbals often combine botanical descriptions with traditional uses and history. Ayurveda books explain the doshas and the diet and daily routine of that Indian tradition. Aromatherapy books cover essential oils, how they are extracted and how they are used. Plant folklore books look at the stories, customs and seasonal traditions attached to herbs and trees.</p>',
     '<p>{notable}</p>',
     '<p>Herbal magic and kitchen witchcraft are on <a href="/shop/witchcraft-wicca-pagan-books/">Witchcraft, Wicca &amp; Paganism</a>. Nutrition and bodywork are on <a href="/shop/bodywork-health-nutrition-books/">Bodywork, Health &amp; Nutrition</a>.</p>'],
 },
 'shamanism': {
   'title': 'Shamanism Books: Journeying & Power Animals',
   'h1': 'Shamanism &amp; Earth Traditions',
   'meta': 'Shamanism books on shamanic journeying, power animals, core shamanism and Toltec and indigenous earth traditions.',
   'lists': [],
   'copy': [
     '<p>The shamanism shelf has {n} books on shamanic practice and earth-based traditions: journeying to the spirit world, power animals, drumming, and teachings from Toltec, Celtic, Norse and other traditions.</p>',
     '<p>Introductory books usually explain what shamanism is across cultures and describe the shamanic journey, often with a drum or rattle. Others are written by practitioners about their own teachers and training, or present the cosmology of a particular people. Toltec books, including the teachings popularised by don Miguel Ruiz, sit here when they are about shamanic practice rather than general self-help.</p>',
     '<p>{notable}</p>',
     '<p>Books on pagan practice and the wheel of the year are on <a href="/shop/witchcraft-wicca-pagan-books/">Witchcraft, Wicca &amp; Paganism</a>, and nature writing is on <a href="/shop/nature-environment-books/">Nature &amp; Environment</a>.</p>'],
 },
 'witchcraft': {
   'title': 'Witchcraft, Wicca & Pagan Books',
   'h1': 'Witchcraft, Wicca &amp; Paganism',
   'meta': 'Witchcraft, Wicca and pagan books: spellbooks, the wheel of the year, folk magic and modern pagan practice, for beginners and long-time practitioners.',
   'lists': ['spellbooks-and-grimoires'],
   'copy': [
     '<p>There are {n} books on the witchcraft, Wicca and pagan shelf: spellbooks, books on the wheel of the year and its sabbats, folk magic, and introductions to Wicca and modern paganism.</p>',
     '<p>Beginner books explain the basics of Wiccan practice, casting a circle, and working with the seasons. Spellbooks collect spells, charms and workings for everyday aims, and our <a href="/reading-list/spellbooks-and-grimoires/">Spellbooks and grimoires</a> reading list gathers them. Other titles look at the history of witchcraft, folk traditions of particular regions, or the lives of well-known witches and pagans.</p>',
     '<p>{notable}</p>',
     '<p>Ceremonial magic, Hermeticism and older grimoires such as the Key of Solomon are on <a href="/shop/esoteric-occult-books/">Esoteric, Occult &amp; Mystery Schools</a>.</p>'],
 },
 'buddhism': {
   'title': 'Buddhism & Zen Books',
   'h1': 'Buddhism &amp; Zen',
   'meta': 'Buddhism and Zen books: dharma teachings, sutras, Tibetan and Theravada traditions, and books by teachers such as Thich Nhat Hanh.',
   'lists': ['tao-and-zen', 'meditation-to-start'],
   'copy': [
     '<p>The Buddhism and Zen shelf holds {n} books: translations of sutras and classic texts, commentaries, and books by modern teachers from the Zen, Tibetan and Theravada traditions.</p>',
     '<p>Readers new to Buddhism often start with a clear introduction to the Buddha’s life and the Four Noble Truths, or with a short book of teachings by a contemporary teacher. For Zen, there are koan collections and talks on sitting practice; for Tibetan Buddhism, books on meditation, compassion and texts such as the Tibetan Book of the Dead. Our <a href="/reading-list/tao-and-zen/">The Tao and Zen</a> reading list gathers Taoist and Zen titles together.</p>',
     '<p>{notable}</p>',
     '<p>Mindfulness books that are not tied to one tradition are on <a href="/shop/meditation-mindfulness-books/">Meditation &amp; Mindfulness</a>.</p>'],
 },
 'meditation': {
   'title': 'Meditation & Mindfulness Books for Beginners',
   'h1': 'Meditation &amp; Mindfulness',
   'meta': 'Meditation and mindfulness books for beginners: guides to sitting, breathing and paying attention that are not tied to one religion.',
   'lists': ['meditation-to-start'],
   'copy': [
     '<p>This shelf has {n} books on meditation and mindfulness that are not filed under one religion: guides to sitting, breathing, body scans and paying attention in daily life.</p>',
     '<p>Beginner books usually explain how to set up a short daily sit, what to do with a wandering mind, and how to bring attention back. Others offer guided meditations in writing, short practices for stress, or reflections on mindfulness at work and in relationships. Our <a href="/reading-list/meditation-to-start/">Starting to meditate</a> reading list gathers beginner-friendly titles from several shelves.</p>',
     '<p>{notable}</p>',
     '<p>Meditation taught within Buddhism is on <a href="/shop/buddhism-meditation-books/">Buddhism &amp; Zen</a>, and within the yoga tradition on <a href="/shop/hinduism-yoga-vedanta-books/">Hinduism, Yoga &amp; Vedanta</a>.</p>'],
 },
 'hindu-yoga': {
   'title': 'Hinduism, Yoga & Vedanta Books',
   'h1': 'Hinduism, Yoga &amp; Vedanta',
   'meta': 'Books on Hinduism, yoga philosophy and Vedanta: the Bhagavad Gita and Upanishads, Patanjali’s Yoga Sutras, tantra and Indian teachers.',
   'lists': ['bhagavad-gita'],
   'copy': [
     '<p>There are {n} books on the Hinduism, yoga and Vedanta shelf: translations of the Bhagavad Gita and the Upanishads, commentaries on Patanjali’s Yoga Sutras, books on yoga philosophy and tantra, and works by Indian teachers.</p>',
     '<p>The Gita is here in many translations and commentaries, each with its own voice; our <a href="/reading-list/bhagavad-gita/">Bhagavad Gita editions and commentaries</a> reading list puts them side by side. Yoga books on this shelf are about the philosophy and practice of yoga rather than exercise routines alone, and include books on yoga nidra and pranayama. Vedanta titles cover the non-dual teachings of Advaita and the teachers who passed them on.</p>',
     '<p>{notable}</p>',
     '<p>Chakra and energy-work manuals are on <a href="/shop/chakra-reiki-energy-books/">Chakras, Reiki &amp; Energy Work</a>.</p>'],
 },
 'feng-shui': {
   'title': 'Taoism, Feng Shui & Chinese Wisdom Books',
   'h1': 'Taoism, Feng Shui &amp; Chinese Wisdom',
   'meta': 'Books on the Tao Te Ching, Taoist thought, feng shui, and classical Chinese and Japanese strategy.',
   'lists': ['tao-and-zen'],
   'copy': [
     '<p>This small shelf holds {n} books on Taoism, feng shui and classical Chinese thought, including translations of the Tao Te Ching and practical guides to arranging a home.</p>',
     '<p>Feng shui books explain the flow of qi in a space and how rooms, furniture and entrances are placed, often with floor plans and the bagua map. Taoist books include translations of Lao Tzu and Chuang Tzu and modern commentaries on living simply and in accord with nature. Our <a href="/reading-list/tao-and-zen/">The Tao and Zen</a> reading list gathers Tao and Zen titles from across the site.</p>',
     '<p>{notable}</p>',
     '<p>Military and strategic classics are on <a href="/shop/strategy-leadership-books/">Strategy &amp; Leadership</a> when they are about strategy rather than Taoist thought.</p>'],
 },
 'esoteric': {
   'title': 'Esoteric, Occult & Hermetic Books',
   'h1': 'Esoteric, Occult &amp; Mystery Schools',
   'meta': 'Esoteric and occult books on Hermeticism, Kabbalah, alchemy, ceremonial magic and the Western mystery schools.',
   'lists': ['spellbooks-and-grimoires'],
   'copy': [
     '<p>The esoteric shelf has {n} books on the Western mystery traditions: Hermeticism, Kabbalah, alchemy, ceremonial and Enochian magic, Rosicrucianism, Theosophy, and the teachings of orders such as the Golden Dawn.</p>',
     '<p>Some books are historical editions of classic texts, such as the Hermetic writings or grimoires. Others are modern introductions that explain the Tree of Life, alchemical symbolism or ritual technique step by step. Readers often use these books alongside tarot, since many decks draw on Kabbalistic and Hermetic correspondences.</p>',
     '<p>{notable}</p>',
     '<p>Practical spellbooks and pagan practice are on <a href="/shop/witchcraft-wicca-pagan-books/">Witchcraft, Wicca &amp; Paganism</a>; our <a href="/reading-list/spellbooks-and-grimoires/">Spellbooks and grimoires</a> list crosses both shelves.</p>'],
 },
 'religions': {
   'title': 'World Religions & Mystics Books',
   'h1': 'World Religions &amp; Mystics',
   'meta': 'Books on Christianity, Islam, Judaism, Sufism, Sikh and Jain traditions, mystics and African diaspora religions.',
   'lists': [],
   'copy': [
     '<p>There are {n} books on the world religions and mystics shelf, covering Christianity, Islam, Judaism, Sufism, Sikh and Jain traditions, and African diaspora religions such as Vodou and Santería.</p>',
     '<p>The shelf includes sacred texts in translation, lives of saints and mystics, and books on contemplative prayer and mysticism across traditions. Sufi poetry and teaching, Christian mystics such as Meister Eckhart and Teresa of Ávila, and Jewish mystical texts are all here when they are not filed on a more specific shelf.</p>',
     '<p>{notable}</p>',
     '<p>Buddhist texts are on <a href="/shop/buddhism-meditation-books/">Buddhism &amp; Zen</a>, and Hindu texts on <a href="/shop/hinduism-yoga-vedanta-books/">Hinduism, Yoga &amp; Vedanta</a>. Kabbalah as a Western esoteric study is on <a href="/shop/esoteric-occult-books/">Esoteric, Occult &amp; Mystery Schools</a>.</p>'],
 },
 'mythology': {
   'title': 'Mythology Books: Myths, Legends & Sacred Stories',
   'h1': 'Myths &amp; Sacred Stories',
   'meta': 'Mythology books: retellings of Greek, Norse, Egyptian, Celtic and world myths, legends and folk tales.',
   'lists': [],
   'copy': [
     '<p>The myths and sacred stories shelf holds {n} books of retold myths, legends and folk tales from many cultures, including Greek, Roman, Norse, Egyptian, Celtic, Indian and Native American traditions.</p>',
     '<p>These are books to read for the stories themselves: collections of myths, retellings for adults, and books that compare stories across cultures. Practice manuals that use mythic figures in ritual or divination stay on the tradition shelves, so this shelf stays focused on storytelling.</p>',
     '<p>{notable}</p>',
     '<p>Tarot and oracle decks illustrated with mythic figures are on <a href="/shop/tarot-books/">Tarot Books</a> and <a href="/shop/book-and-deck-sets/">Book &amp; Deck Sets</a>.</p>'],
 },
 'self-help': {
   'title': 'Self-Help & Personal Growth Books',
   'h1': 'Self-Help &amp; Personal Growth',
   'meta': 'Self-help and personal growth books on habits, manifesting, grief, confidence and relationships.',
   'lists': [],
   'copy': [
     '<p>There are {n} books on the self-help and personal growth shelf: practical books on habits, confidence, manifesting, grief, and relationships, many with exercises or prompts.</p>',
     '<p>Some titles are step-by-step programs; others are collections of short reflections to read a page a day. Books about manifesting and the law of attraction are here when they are written as personal-growth guides. Books that are mainly spiritual teaching stay with their tradition.</p>',
     '<p>{notable}</p>',
     '<p>Guided journals with prompts are on <a href="/shop/guided-journals-almanacs/">Journals, Almanacs &amp; Calendars</a>, and spiritual philosophy is on <a href="/shop/spirituality-philosophy-books/">Spirituality &amp; Philosophy</a>.</p>'],
 },
 'spirit': {
   'title': 'Spirituality & Philosophy Books',
   'h1': 'Spirituality &amp; Philosophy',
   'meta': 'Spirituality and philosophy books on awakening, consciousness, the Stoics, and philosophy that is not tied to one tradition.',
   'lists': [],
   'copy': [
     '<p>This is the largest shelf on the site, with {n} books on general spirituality and philosophy: awakening and consciousness, non-duality, the Stoics and other classical philosophers, and intellectual biography.</p>',
     '<p>Books here are not teachings of a single religion. They include modern spiritual teachers writing about presence and awareness, translations of Plato, Aristotle and the Stoics, and books that bring science and spirituality into conversation. Readers browsing for a particular tradition will find it on its own shelf.</p>',
     '<p>{notable}</p>',
     '<p>See <a href="/shop/buddhism-meditation-books/">Buddhism &amp; Zen</a>, <a href="/shop/hinduism-yoga-vedanta-books/">Hinduism, Yoga &amp; Vedanta</a> and <a href="/shop/world-religion-books/">World Religions &amp; Mystics</a> for tradition-based teachings.</p>'],
 },
 'art-design': {
   'title': 'Art & Design Books',
   'h1': 'Art &amp; Design Books',
   'meta': 'Art and design books: visual references for pattern, paper, colour and design.',
   'lists': [],
   'copy': [
     '<p>The art and design shelf has {n} books of visual reference: pattern, paper arts, colour, illustration and design.</p>',
     '<p>These are books to look through as much as to read, with photographs and artwork on most pages. They are shelved apart from the spiritual practice books, although some share themes such as sacred geometry or traditional crafts.</p>',
     '<p>{notable}</p>',
     '<p>For books about sacred art within a tradition, see <a href="/shop/buddhism-meditation-books/">Buddhism &amp; Zen</a> or <a href="/shop/hinduism-yoga-vedanta-books/">Hinduism, Yoga &amp; Vedanta</a>.</p>',
     '<p>Use the “Kind of book” filter above the grid to narrow the shelf, or search for an artist, a pattern or a technique. Every book listed is in stock, and the list is refreshed from the Namaste Bookshop catalog each morning.</p>',],
 },
 'body-wellness': {
   'title': 'Bodywork, Health & Nutrition Books',
   'h1': 'Bodywork, Health &amp; Nutrition',
   'meta': 'Books on massage and bodywork, nutrition and physical health programs.',
   'lists': [],
   'copy': [
     '<p>There are {n} books on the bodywork, health and nutrition shelf: hands-on massage and bodywork manuals, nutrition guides and other physical health programs.</p>',
     '<p>Bodywork books often show techniques with photographs or drawings, covering Swedish massage, reflexology, acupressure and similar methods. Nutrition books cover food, diet and healthy eating. Energy-healing manuals stay on the energy shelf, and herbals stay with herbs.</p>',
     '<p>{notable}</p>',
     '<p>See <a href="/shop/chakra-reiki-energy-books/">Chakras, Reiki &amp; Energy Work</a> for energy healing and <a href="/shop/herbal-aromatherapy-books/">Herbs, Ayurveda &amp; Plant Lore</a> for herbals.</p>'],
 },
 'fiction': {
   'title': 'Fiction & Literature Books',
   'h1': 'Fiction &amp; Literature',
   'meta': 'Fiction and literature: novels, short stories and literary classics with spiritual or philosophical themes.',
   'lists': [],
   'copy': [
     '<p>The fiction shelf holds {n} novels, short story collections and works of literature, many of them with spiritual, philosophical or mythic themes.</p>',
     '<p>These are books to read for the story. They include modern novels, classics in translation and collections of tales. Spiritual practice manuals are kept on the tradition shelves, so this shelf is for literature.</p>',
     '<p>{notable}</p>',
     '<p>Poetry is on <a href="/shop/poetry-books/">Poetry</a>, and retellings of myths are on <a href="/shop/myths-and-sacred-stories/">Myths &amp; Sacred Stories</a>.</p>',
     '<p>Use the search box above the grid to find a novel by title or author. Every title shown is in stock; you can order online for shipping from New York City, or choose Pickup at checkout and collect it at Namaste Bookshop, 2 West 14th Street.</p>',],
 },
 'nature-environment': {
   'title': 'Nature & Environment Books',
   'h1': 'Nature &amp; Environment',
   'meta': 'Nature and environment books on climate, ecosystems and community responses to the living world.',
   'lists': [],
   'copy': [
     '<p>This shelf has {n} books about nature and the environment: climate, ecosystems, and how communities respond to the living world.</p>',
     '<p>The books here range from nature writing and essays to books on ecology and environmental thought. A mindfulness book that only mentions the planet stays with its tradition.</p>',
     '<p>{notable}</p>',
     '<p>Earth-based spiritual traditions are on <a href="/shop/shamanism-books/">Shamanism &amp; Earth Traditions</a>, and plant folklore is on <a href="/shop/herbal-aromatherapy-books/">Herbs, Ayurveda &amp; Plant Lore</a>.</p>',
     '<p>The shelf is small, so everything on it is shown on this page. Every title is in stock; order online for shipping from New York City, or choose Pickup at checkout and collect it at Namaste Bookshop, 2 West 14th Street.</p>',],
 },
 'poetry': {
   'title': 'Poetry Books: Spiritual & Mystical Verse',
   'h1': 'Poetry',
   'meta': 'Poetry books, including spiritual and mystical verse, classic poets and modern collections.',
   'lists': [],
   'copy': [
     '<p>The poetry shelf holds {n} books of poems and verse, including spiritual and mystical poetry, translations of classic poets, and modern collections.</p>',
     '<p>Readers come here for poets such as Rumi, Hafez and Kabir in translation, for devotional verse, and for contemporary poetry collections. A book of poems is not filed as energy work just because a line mentions energy.</p>',
     '<p>{notable}</p>',
     '<p>Prose fiction is on <a href="/shop/fiction-literature-books/">Fiction &amp; Literature</a>.</p>',
     '<p>Translations sit beside books written in English, so the same poet can appear in more than one edition. Use the author menu above the grid to see all the books by one poet. Every title shown is in stock.</p>',],
 },
 'sexuality-relationships': {
   'title': 'Sexuality & Relationships Books',
   'h1': 'Sexuality &amp; Relationships',
   'meta': 'Books on sexuality, intimacy and relationships, including translated classics such as the Kama Sutra.',
   'lists': [],
   'copy': [
     '<p>There are {n} books on the sexuality and relationships shelf, covering sexuality, intimacy and relationships, including translated classics and books on sacred sexuality.</p>',
     '<p>The shelf includes historical texts in translation and modern books on intimacy, communication and connection between partners. Practical books about habits, grief or self-improvement stay on the self-help shelf.</p>',
     '<p>{notable}</p>',
     '<p>See <a href="/shop/self-help-personal-growth-books/">Self-Help &amp; Personal Growth</a> for general relationship self-help.</p>',
     '<p>The shelf is small, so all of its books are shown on this page. Every title is in stock; order online for shipping from New York City, or choose Pickup at checkout and collect it at Namaste Bookshop, 2 West 14th Street.</p>',],
 },
 'history-culture-travel': {
   'title': 'History, Culture & Travel Books',
   'h1': 'History, Culture &amp; Travel',
   'meta': 'History, culture and travel books: histories, city portraits and cultural travel writing.',
   'lists': [],
   'copy': [
     '<p>The history, culture and travel shelf has {n} books: histories, portraits of cities and regions, and travel writing about cultures and places.</p>',
     '<p>These books look at the past and at places around the world, often with a cultural or spiritual thread. A scripture or practice manual stays with its tradition, so this shelf stays focused on history and travel.</p>',
     '<p>{notable}</p>',
     '<p>Biographies and memoirs are on <a href="/shop/biography-memoir-essays-books/">Biography, Memoir &amp; Essays</a>.</p>',
     '<p>Use the search box above the grid to look for a country, a city or a period. Every title shown is in stock; order online for shipping from New York City, or choose Pickup at checkout and collect it at Namaste Bookshop, 2 West 14th Street.</p>',],
 },
 'strategy-leadership': {
   'title': 'Strategy & Leadership Books',
   'h1': 'Strategy &amp; Leadership',
   'meta': 'Strategy and leadership books, including classical texts on military strategy and strategic thinking.',
   'lists': [],
   'copy': [
     '<p>This shelf holds {n} books on strategy and leadership, including classical texts on military strategy and modern books on strategic thinking.</p>',
     '<p>Classics such as Sun Tzu’s The Art of War appear here in translation and commentary, alongside books that apply strategic ideas to leadership and decision-making. A self-help book or a religious practice manual stays on its own shelf. Readers come here for classics of strategy, for books on planning and negotiation, and for titles on how leaders make decisions under pressure.</p>',
     '<p>{notable}</p>',
     '<p>Taoist philosophy is on <a href="/shop/feng-shui-chinese-wisdom-books/">Taoism, Feng Shui &amp; Chinese Wisdom</a>.</p>'],
 },
 'memoir-essays': {
   'title': 'Biography, Memoir & Essays',
   'h1': 'Biography, Memoir &amp; Essays',
   'meta': 'Biographies, memoirs and essay collections, including lives of spiritual teachers and seekers.',
   'lists': [],
   'copy': [
     '<p>There are {n} books on the biography, memoir and essays shelf: biographies, memoirs and essay collections that are not teachings of one tradition.</p>',
     '<p>Many are life stories of spiritual teachers, seekers and unusual lives, told by the person or by a biographer. Essay collections gather shorter pieces on a theme. A biography that is mainly about philosophy stays on the philosophy shelf.</p>',
     '<p>{notable}</p>',
     '<p>History and travel writing is on <a href="/shop/history-culture-travel-books/">History, Culture &amp; Travel</a>.</p>',
     '<p>If you are looking for a particular writer, the author menu above the grid and the <a href="/authors/">Authors A to Z</a> directory list every author with several books in stock. Every title shown is in stock, and the list refreshes from the Namaste Bookshop catalog each morning.</p>',],
 },
 'spanish': {
   'title': 'Libros en Español: Espiritualidad, Tarot y Metafísica',
   'h1': 'Libros en Español',
   'meta': 'Libros en español sobre espiritualidad, tarot, astrología, metafísica y crecimiento personal, disponibles en Namaste Books.',
   'lists': [],
   'lang': 'es',
   'copy': [
     '<p>Nuestra sección en español reúne {n} libros en español sobre los mismos temas que el resto del sitio: espiritualidad, tarot, astrología, metafísica, meditación y crecimiento personal. Muchos son ediciones en español de obras conocidas en inglés.</p>',
     '<p>Aquí encontrarás guías para principiantes, diarios guiados, traducciones de maestros espirituales y libros de práctica. El buscador del sitio también encuentra estos títulos por autor o por título.</p>',
     '<p>{notable}</p>',
     '<p>Para explorar por tema en inglés, visita <a href="/shelves/">todas las estanterías</a>.</p>',
     '<p>Si buscas un autor concreto, usa el menú de autores encima de la cuadrícula o el directorio de <a href="/authors/">autores de la A a la Z</a>. Todos los títulos que aparecen están disponibles; puedes pedirlos en línea con envío desde Nueva York o elegir Pickup al pagar y recogerlos en Namaste Bookshop, 2 West 14th Street.</p>',],
 },
 'journals': {
   'title': 'Guided Journals, Almanacs & Calendars',
   'h1': 'Journals, Almanacs &amp; Calendars',
   'meta': 'Guided journals, workbooks, yearly almanacs and wall calendars from book publishers.',
   'lists': ['moon-books'],
   'copy': [
     '<p>This shelf has {n} guided journals, workbooks, yearly almanacs and wall calendars from book publishers: books meant to be written in, read through or hung up for the year.</p>',
     '<p>Guided journals have prompts for reflection, gratitude or shadow work. Almanacs collect moon phases, planting dates, astrology and folklore for each year, and wall calendars bring artwork and short texts for each month. Moon-phase calendars are also on our <a href="/reading-list/moon-books/">Books about the moon</a> reading list.</p>',
     '<p>{notable}</p>',
     '<p>Blank notebooks are not listed on this site.</p>'],
 },
 'sets': {
   'title': 'Book & Deck Sets: Tarot & Oracle Kits',
   'h1': 'Book &amp; Deck Sets',
   'meta': 'Boxed sets where a full book comes with its own tarot or oracle deck.',
   'lists': ['learning-tarot'],
   'copy': [
     '<p>The book and deck sets shelf has {n} boxed sets where a full book comes with its own deck of tarot or oracle cards.</p>',
     '<p>These sets suit someone who wants a deck and a guide written for it together. The book usually explains each card, suggests spreads and gives background on the deck’s theme, whether that is mythology, angels, animals or another tradition. Because the cards and the book were made to work together, a set can be an easier first purchase than a deck and a separate guide.</p>',
     '<p>{notable}</p>',
     '<p>Books about tarot without a deck are on <a href="/shop/tarot-books/">Tarot Books</a>, including our <a href="/reading-list/learning-tarot/">Learning tarot</a> reading list.</p>'],
 },
}

READING_LISTS = {
 'learning-tarot': {'shelves': ['tarot', 'sets']},
 'meditation-to-start': {'shelves': ['meditation', 'buddhism']},
 'bhagavad-gita': {'shelves': ['hindu-yoga']},
 'spellbooks-and-grimoires': {'shelves': ['witchcraft', 'esoteric']},
 'moon-books': {'shelves': ['astrology', 'journals']},
 'tao-and-zen': {'shelves': ['feng-shui', 'buddhism']},
 'chakra-books': {'shelves': ['energy']},
}
