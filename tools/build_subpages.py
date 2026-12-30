#!/usr/bin/env python3
"""Render the rezitarot.com subpages in the "The Night Out" design system.

Each subpage = its own existing <head> (kept, lightly normalised)
             + shared header partial (EN/CZ)
             + page content fragment from tools/pages/<lang>/<name>.html
             + shared closing CTA band (per-page copy, defined below)
             + shared footer partial (EN/CZ).

Idempotent: re-running produces byte-identical output. The <head> is read
from the page on disk every time and only normalised (old stylesheets
removed, /assets/nightout.css ensured, theme-color fixed).

Usage:  python3 tools/build_subpages.py          (from anywhere)
"""
import html
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import faq_schema  # noqa: E402  (FAQPage JSON-LD mirrors the visible FAQ)
import entity_schema  # noqa: E402  (one business + person entity on every page)

ROOT = pathlib.Path(__file__).resolve().parent.parent
FRAGMENTS = ROOT / "tools" / "pages"

PHONE_DISPLAY = "+420 737 079 739"
EMAIL = "rezitarot@gmail.com"
INSTAGRAM = "https://instagram.com/psychicreziprague"

WA = {
    "en": "https://wa.me/420737079739?text=Hi%20Rezi%21%20I%27d%20like%20to%20book%20a%20tarot%20reading%20with%20you.%20When%20are%20you%20available%3F",
    "en_online": "https://wa.me/420737079739?text=Hi%20Rezi%2C%20I%27d%20like%20an%20online%20video%20reading",
    "en_tete": "https://wa.me/420737079739?text=Hi%20Rezi%2C%20I%27d%20like%20an%20in-person%20tarot%20reading%20in%20Prague.%20My%20dates%3A%20",
    "en_ritual": "https://wa.me/420737079739?text=Hi%20Rezi%21%20I%27d%20like%20to%20book%20a%20tarot%20ritual.%20When%20are%20you%20available%3F",
    "cs": "https://wa.me/420737079739?text=Ahoj%20Rezi%2C%20chci%20v%C3%BDklad",
    "en_cards": "https://wa.me/420737079739?text=Hi%20Rezi%2C%20I%27d%20love%20a%20reading",
    "cs_mariasky": "https://wa.me/420737079739?text=Ahoj%20Rezi%2C%20chci%20v%C3%BDklad",
    "cs_tete": "https://wa.me/420737079739?text=Ahoj%20Rezi%2C%20chci%20osobn%C3%AD%20v%C3%BDklad%20karet%20v%20Praze.%20Hod%C3%AD%20se%20mi%3A%20",
    "cs_ritual": "https://wa.me/420737079739?text=Ahoj%20Rezi%2C%20chci%20tarotov%C3%BD%20ritu%C3%A1l",
    "en_event": "https://wa.me/420737079739?text=Hi%20Rezi%2C%20we%27d%20love%20you%20at%20our%20event.%20Date%3A%20",
    "cs_event": "https://wa.me/420737079739?text=Ahoj%20Rezi%2C%20chceme%20t%C4%9B%20na%20event.%20Datum%3A%20",
}
MAIL_EVENT = {  # pre-filled enquiry, same points as the old form
    "en": "mailto:rezitarot@gmail.com?subject=Enquiry%3A%20tarot%20reader%20for%20an%20event&body=Hi%20Rezi%2C%0AI%E2%80%99d%20like%20to%20book%20you%20for%20an%20event.%0A%0ADate%3A%20%0APlace%20%28venue%2C%20city%29%3A%20%0ANumber%20of%20guests%3A%20%0ADress%20code%3A%20%0AOur%20ideas%3A%20%0A%0AThank%20you%21",
    "cs": "mailto:rezitarot@gmail.com?subject=Popt%C3%A1vka%3A%20kart%C3%A1%C5%99ka%20na%20event&body=Ahoj%20Rezi%2C%0Achci%20t%C4%9B%20pozvat%20na%20event.%0A%0ADatum%3A%20%0AM%C3%ADsto%20%28podnik%2C%20m%C4%9Bsto%29%3A%20%0APo%C4%8Det%20host%C5%AF%3A%20%0ADress%20code%3A%20%0ANa%C5%A1e%20p%C5%99edstava%3A%20%0A%0AD%C3%ADky%21",
}

# ---------------------------------------------------------------- navigation
NAV = {
    "en": [
        ("readings", "Online", "/online-tarot-reading/"),
        ("tete", "In person", "/tarot-reading-prague/"),
        ("events", "Events", "/events/"),
        ("boudoir", "Boudoir", "/boudoir/"),
        ("about", "About", "/about/"),
    ],
    "cs": [
        ("readings", "Online", "/cs/vyklad-karet-online/"),
        ("tete", "Osobně v Praze", "/cs/vyklad-karet-praha/"),
        ("events", "Eventy", "/cs/vestkyne-na-akce/"),
        ("boudoir", "Budoár", "/cs/budoar/"),
        ("about", "O mně", "/cs/o-mne/"),
    ],
}
FOOTER_NAV = {
    "en": [
        ("readings", "Online readings", "/online-tarot-reading/"),
        ("tete", "Tarot in Prague", "/tarot-reading-prague/"),
        ("fortune", "Fortune teller in Prague", "/fortune-teller-prague/"),
        ("events", "Events", "/events/"),
        ("boudoir", "The Boudoir", "/boudoir/"),
        ("about", "About", "/about/"),
        ("journal", "Journal", "/blog.html"),
    ],
    "cs": [
        ("readings", "Výklad online", "/cs/vyklad-karet-online/"),
        ("tete", "Osobní výklad karet v Praze", "/cs/vyklad-karet-praha/"),
        ("fortune", "Vědma a mariášky", "/cs/vedma-praha/"),
        ("events", "Eventy", "/cs/vestkyne-na-akce/"),
        ("boudoir", "Budoár", "/cs/budoar/"),
        ("about", "O mně", "/cs/o-mne/"),
        ("journal", "Journal", "/cs/blog.html"),
    ],
}
# which header item lights up for pages that are not themselves in the header
NAV_PARENT = {"fortune": "tete"}
UI = {
    "en": dict(home="/", book="Message me", book_href="#book",
               skip="Skip to content", main_label="Main", mobile_label="Mobile",
               open="Open menu", close="Close menu", lang_short="CZ", lang_long="Česky",
               lang_code="cs", pages_label="Pages", place="Prague · since 2005",
               legal="Guidance and reflection, not medical, legal or financial advice.",
               rights="© Rezi Tarot"),
    "cs": dict(home="/cs/", book="Napiš mi", book_href="#book",
               skip="Přeskočit na obsah", main_label="Hlavní menu", mobile_label="Mobilní menu",
               open="Otevřít menu", close="Zavřít menu", lang_short="EN", lang_long="English",
               lang_code="en", pages_label="Stránky", place="Praha · od roku 2005",
               legal="Inspirace a sebereflexe. Ne lékařská, právní ani finanční rada.",
               rights="© Rezi Tarot"),
}

# ---------------------------------------------------------------- pages
# out path, lang, active nav key, fragment, closing-CTA copy
PAGES = [
    dict(out="about/index.html", lang="en", nav="about", frag="en/about.html", cta=dict(
        kicker="Your move", title="Pull up <em>a chair.</em>",
        text="WhatsApp for readings, email for events. Tell me what’s on your mind and I’ll take it from there.",
        primary=("Book via WhatsApp", WA["en"]), secondary=("See every reading", "/online-tarot-reading/#readings"))),
    dict(out="online-tarot-reading/index.html", lang="en", nav="readings", frag="en/online.html", cta=dict(
        kicker="Ready when you are", title="Your cards are <em>waiting.</em>",
        text="Tell me what’s on your mind and I’ll record a private video reading just for you. Pay by QR code or PayPal. Gift vouchers for every reading.",
        primary=("Book via WhatsApp", WA["en_online"]), secondary=("See every reading", "/online-tarot-reading/#readings"))),
    dict(out="tarot-reading-prague/index.html", lang="en", nav="tete", frag="en/prague.html", cta=dict(
        kicker="Lunchtime or evening, a few spots a month", title="Pull up <em>a chair.</em>",
        text="Send me your Prague dates on WhatsApp and I’ll confirm personally. English or Czech, tarot or oracle, your questions or none at all.",
        primary=("Book an in-person reading", WA["en_tete"]), secondary=("Or read online", "/online-tarot-reading/"))),
    dict(out="events/index.html", lang="en", nav="events", frag="en/events.html", cta=dict(
        kicker="Your move", title="Tell me about <em>your night.</em>",
        text="Email or WhatsApp, whichever is quicker for you. Send me the date, the place and the vibe, and I’ll tell you straight what’s free.",
        primary=("Book Rezi for your event", MAIL_EVENT["en"]), secondary=("Quick question? WhatsApp", WA["en_event"]))),
    dict(out="blog.html", lang="en", nav="journal", frag="en/blog.html", cta=dict(
        kicker="Your move", title="Words are lovely. <em>Cards are better.</em>",
        text="Pick a reading and hear what the cards have been saving for you.",
        primary=("Book via WhatsApp", WA["en"]), secondary=("See every reading", "/online-tarot-reading/#readings"))),
    dict(out="cs/o-mne/index.html", lang="cs", nav="about", frag="cs/o-mne.html", cta=dict(
        kicker="Začni", title="Karty už <em>čekají.</em>",
        text="Napiš mi. Domluvíme výklad, nebo stůl s kartami na tvůj event.",
        primary=("Napiš mi na WhatsApp", WA["cs"]), secondary=("Vyber si výklad", "/cs/vyklad-karet-online/#readings"))),
    dict(out="cs/vyklad-karet-online/index.html", lang="cs", nav="readings", frag="cs/online.html", cta=dict(
        kicker="Až budeš ready", title="Karty už <em>čekají.</em>",
        text="Napiš mi, co se děje, a já ti natočím soukromé video jen pro tebe. Zaplatíš QR kódem, nebo PayPalem. Ke každému výkladu i dárkový poukaz.",
        primary=("Napiš mi na WhatsApp", WA["cs"]), secondary=("Celé menu výkladů", "/cs/vyklad-karet-online/#readings"))),
    dict(out="cs/vyklad-karet-praha/index.html", lang="cs", nav="tete", frag="cs/praha.html", cta=dict(
        kicker="Přes oběd i večer, jen pár termínů", title="Přisedni si <em>ke stolu.</em>",
        text="Napiš mi na WhatsApp, kdy se ti to hodí, a termín ti potvrdím osobně. Česky, nebo anglicky. Tarot, nebo orákulum.",
        primary=("Objednat osobní výklad", WA["cs_tete"]), secondary=("Radši online", "/cs/vyklad-karet-online/"))),
    dict(out="cs/vestkyne-na-akce/index.html", lang="cs", nav="events", frag="cs/akce.html", cta=dict(
        kicker="Začni", title="Pověz mi o <em>svém eventu.</em>",
        text="Pošli mi datum, místo a svoji představu a hned ti řeknu, jestli mám volno.",
        primary=("Chci Rezi na event", MAIL_EVENT["cs"]), secondary=("Rychle přes WhatsApp", WA["cs_event"]))),
    dict(out="cs/blog.html", lang="cs", nav="journal", frag="cs/blog.html", cta=dict(
        kicker="Začni", title="Slova jsou krásná. <em>Karty jsou lepší.</em>",
        text="Dej si výklad a poslechni si, co pro tebe karty schovávají.",
        primary=("Napiš mi na WhatsApp", WA["cs"]), secondary=("Vyber si výklad", "/cs/vyklad-karet-online/#readings"))),
    dict(out="boudoir/index.html", lang="en", nav="boudoir", frag="en/boudoir.html", cta=dict(
        kicker="While the doors are closed", title="Start with <em>the cards.</em>",
        text="The Boudoir opens soon. Until then, the best ritual is a good reading: pick one and I’ll tell you which little tool goes with it.",
        primary=("Book a reading", "/online-tarot-reading/#readings"), secondary=("Join the waitlist", "#waitlist"))),
    dict(out="workshops/index.html", lang="en", nav="workshops", frag="en/workshops.html", cta=dict(
        kicker="First one on Valentine’s Day", title="Put me on <em>the list.</em>",
        text="Details very soon. Message me on WhatsApp and you’ll be the first to know when the date and the place are set.",
        primary=("Put me on the list", "https://wa.me/420737079739?text=Hi%20Rezi%2C%20put%20me%20on%20the%20High%20Heels%20Oracle%20list"), secondary=("Book me for an event", "/events/"))),
    dict(out="cs/budoar/index.html", lang="cs", nav="boudoir", frag="cs/budoar.html", cta=dict(
        kicker="Než se dveře otevřou", title="Začni <em>u karet.</em>",
        text="Budoár brzy otevírám. Do té doby je nejlepší rituál dobrý výklad: vyber si ho a já ti řeknu, která drobnost k němu sedí.",
        primary=("Chci výklad", "/cs/vyklad-karet-online/#readings"), secondary=("Na guest list", "#waitlist"))),
    dict(out="cs/workshopy/index.html", lang="cs", nav="workshops", frag="cs/workshopy.html", cta=dict(
        kicker="Ten první už na Valentýna", title="Zapiš se <em>na waitlist.</em>",
        text="Detaily brzy. Napiš mi na WhatsApp a dozvíš se mezi prvními, kdy a kde to bude.",
        primary=("Zapiš mě na waitlist", "https://wa.me/420737079739?text=Ahoj%20Rezi%2C%20zapi%C5%A1%20m%C4%9B%20na%20High%20Heels%20Oracle"), secondary=("Pozvi mě na event", "/cs/vestkyne-na-akce/"))),
    dict(out="fortune-teller-prague/index.html", lang="en", nav="fortune", frag="en/fortune-teller.html", cta=dict(
        kicker="Your move", title="Let the cards <em>speak.</em>",
        text="Message me on WhatsApp: online or at my table in Prague, in English or Czech. I’ll pick the cards your question needs.",
        primary=("Book a reading", WA["en_cards"]), secondary=("See every reading", "/online-tarot-reading/#readings"))),
    dict(out="cs/vedma-praha/index.html", lang="cs", nav="fortune", frag="cs/vedma.html", cta=dict(
        kicker="Začni", title="Nech karty <em>mluvit.</em>",
        text="Napiš mi na WhatsApp: online, nebo u mého stolu v Praze, česky i anglicky. Karty vyberu podle toho, co tvoje otázka potřebuje.",
        primary=("Chci výklad", WA["cs_mariasky"]), secondary=("Celé menu výkladů", "/cs/vyklad-karet-online/#readings"))),
    # journal articles
    dict(out="cs/zapisnik/kolik-stoji-kartarka-na-firemni-akci/index.html", lang="cs", nav="journal", frag="cs/journal-cost.html", cta=dict(
        title="Pověz mi o <em>svém eventu.</em>",
        text="Pošli mi datum, místo a svoji představu a hned ti řeknu, jestli mám volno.",
        primary=("Chci Rezi na event", MAIL_EVENT["cs"]), secondary=("Rychle přes WhatsApp", WA["cs_event"]))),
    dict(out="cs/zapisnik/tarot-na-svatbe/index.html", lang="cs", nav="journal", frag="cs/journal-wedding.html", cta=dict(
        title="Pověz mi o <em>svém eventu.</em>",
        text="Pošli mi datum, místo a svoji představu a hned ti řeknu, jestli mám volno.",
        primary=("Chci Rezi na event", MAIL_EVENT["cs"]), secondary=("Rychle přes WhatsApp", WA["cs_event"]))),
    dict(out="cs/zapisnik/prvni-vyklad-karet/index.html", lang="cs", nav="journal", frag="cs/journal-first-reading.html", cta=dict(
        title="Karty už <em>čekají.</em>",
        text="Vyber si výklad, nebo mi napiš, co se děje.",
        primary=("Napiš mi na WhatsApp", WA["cs"]), secondary=("Vyber si výklad", "/cs/vyklad-karet-online/#readings"))),
    dict(out="cs/zapisnik/ruzovy-ritual-sebelasky/index.html", lang="cs", nav="journal", frag="cs/journal-rose-ritual.html", cta=dict(
        title="Karty už <em>čekají.</em>",
        text="Vyber si výklad, nebo mi napiš, co se děje.",
        primary=("Napiš mi na WhatsApp", WA["cs"]), secondary=("Vyber si výklad", "/cs/vyklad-karet-online/#readings"))),
    dict(out="cs/zapisnik/5-bylinek-pro-moderni-mysticku/index.html", lang="cs", nav="journal", frag="cs/journal-five-herbs.html", cta=dict(
        title="Karty už <em>čekají.</em>",
        text="Vyber si výklad, nebo mi napiš, co se děje.",
        primary=("Napiš mi na WhatsApp", WA["cs"]), secondary=("Vyber si výklad", "/cs/vyklad-karet-online/#readings"))),
    dict(out="journal/tarot-reader-corporate-event-cost/index.html", lang="en", nav="journal", frag="en/journal-cost.html", cta=dict(
        title="Tell me about <em>your event.</em>",
        text="Send me the date, the place and your ideas, and I’ll tell you straight if I’m free.",
        primary=("Book Rezi for your event", MAIL_EVENT["en"]), secondary=("Quick question? WhatsApp", WA["en_event"]))),
    dict(out="journal/tarot-reader-at-a-wedding/index.html", lang="en", nav="journal", frag="en/journal-wedding.html", cta=dict(
        title="Tell me about <em>your event.</em>",
        text="Send me the date, the place and your ideas, and I’ll tell you straight if I’m free.",
        primary=("Book Rezi for your event", MAIL_EVENT["en"]), secondary=("Quick question? WhatsApp", WA["en_event"]))),
    dict(out="journal/first-tarot-reading-prague/index.html", lang="en", nav="journal", frag="en/journal-first-reading.html", cta=dict(
        title="Your cards are <em>waiting.</em>",
        text="Pick a reading, or tell me what’s going on.",
        primary=("Book via WhatsApp", WA["en"]), secondary=("See every reading", "/online-tarot-reading/#readings"))),
    dict(out="journal/friday-rose-ritual/index.html", lang="en", nav="journal", frag="en/journal-rose-ritual.html", cta=dict(
        title="Your cards are <em>waiting.</em>",
        text="Pick a reading, or tell me what’s going on.",
        primary=("Book via WhatsApp", WA["en"]), secondary=("See every reading", "/online-tarot-reading/#readings"))),
    dict(out="journal/five-herbs-modern-mystic/index.html", lang="en", nav="journal", frag="en/journal-five-herbs.html", cta=dict(
        title="Your cards are <em>waiting.</em>",
        text="Pick a reading, or tell me what’s going on.",
        primary=("Book via WhatsApp", WA["en"]), secondary=("See every reading", "/online-tarot-reading/#readings"))),
]

NIGHTOUT_CSS = '<link rel="stylesheet" href="/assets/nightout.css?v=3">'


# ---------------------------------------------------------------- helpers
def esc(s):
    return html.escape(s, quote=True)


def counterpart(head, lang):
    """Path of the other-language version, from the page's hreflang alternates."""
    other = "cs" if lang == "en" else "en"
    m = re.search(r'<link rel="alternate" hreflang="%s" href="([^"]+)"' % other, head)
    if not m:
        return UI[lang]["home"] if lang == "en" else "/"
    return re.sub(r"^https?://[^/]+", "", m.group(1)) or "/"


def normalise_head(head):
    lines = head.split("\n")
    out = []
    for ln in lines:
        if re.search(r'href="/assets/(site|signature)\.css"', ln):
            continue
        out.append(ln)
    head = "\n".join(out)
    head = re.sub(r'<meta name="theme-color" content="[^"]*">', '<meta name="theme-color" content="#0d0607">', head)
    if NIGHTOUT_CSS not in head:
        anchor = re.search(r'<link rel="preload" href="/fonts/IBMPlexSans-Light\.woff2"[^>]*>', head)
        if not anchor:
            anchor = re.search(r'<link rel="preload" href="/fonts/gloock-latin-400-normal\.woff2"[^>]*>', head)
        if anchor:
            head = head[:anchor.end()] + "\n" + NIGHTOUT_CSS + head[anchor.end():]
        else:
            head = head.replace("</head>", NIGHTOUT_CSS + "\n</head>")
    if "gloock-latin-400-normal.woff2" not in head:
        head = head.replace(NIGHTOUT_CSS, '<link rel="preload" href="/fonts/gloock-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>\n' + NIGHTOUT_CSS)
    if 'name="twitter:card"' not in head:
        head = re.sub(r'(<meta property="og:image:height" content="[^"]*">)', r'\1\n<meta name="twitter:card" content="summary_large_image">', head, count=1)
    head = re.sub(r"\n{3,}", "\n\n", head)
    head = re.sub(r"\n\s*\n(?=</head>)", "\n", head)
    return head


# ---------------------------------------------------------------- partials
def header(lang, active, lang_href):
    t = UI[lang]
    active = NAV_PARENT.get(active, active)
    links = []
    for key, label, href in NAV[lang]:
        cur = ' aria-current="page"' if key == active else ""
        links.append(f'<a class="n-link" href="{href}"{cur}>{label}</a>')
    other = t["lang_code"]
    mobile = []
    for key, label, href in NAV[lang]:
        cur = ' aria-current="page"' if key == active else ""
        mobile.append(f'<a href="{href}"{cur}>{label}</a>')
    return f"""<a class="n-skip" href="#main">{t['skip']}</a>
<header class="n-header">
<div class="n-header__bar">
<a class="n-brand" href="{t['home']}" aria-label="Rezi in heels, home"><span class="n-brand__word">REZI</span><span class="n-brand__tag">in heels</span></a>
<nav class="n-navlinks" aria-label="{t['main_label']}">
{chr(10).join(links)}
<a class="n-link" href="{lang_href}" lang="{other}" hreflang="{other}">{t['lang_short']}</a>
<a class="n-pill" href="{t['book_href']}">{t['book']}</a>
</nav>
<div class="n-burger">
<a class="n-pill" href="{t['book_href']}">{t['book']}</a>
<button type="button" id="n-burger" class="n-burger__btn" aria-controls="n-menu" aria-expanded="false" aria-label="{t['open']}" data-open="{t['open']}" data-close="{t['close']}"><span></span><span></span></button>
</div>
</div>
<nav id="n-menu" class="n-menu" aria-label="{t['mobile_label']}" hidden>
{chr(10).join(mobile)}
<a class="n-menu__lang" href="{lang_href}" lang="{other}" hreflang="{other}">{t['lang_long']}</a>
</nav>
</header>"""


def closing_cta(lang, cta):
    t = UI[lang]
    wa = WA[lang]
    p_label, p_href = cta["primary"]
    s_label, s_href = cta["secondary"]
    lbl = {"en": ("WhatsApp", "Email", "Instagram"), "cs": ("WhatsApp", "E-mail", "Instagram")}[lang]
    return f"""<section class="n-sec n-wine n-final" id="book" aria-labelledby="book-h">
<div class="n-wrap n-wrap--wide n-stack n-stack--xl">
<div class="n-split n-split--end">
<div class="n-final__head n-split__text">
<h2 class="n-h2" id="book-h">{cta['title']}</h2>
</div>
<div class="n-stack n-final__aside">
<p class="n-lead">{cta['text']}</p>
<div class="n-actions"><a class="n-pill n-pill--lg" href="{esc(p_href)}">{p_label}</a><a class="n-cta" href="{esc(s_href)}">{s_label}</a></div>
</div>
</div>
<div class="n-contacts">
<a href="{esc(wa)}"><span>{lbl[0]}</span><b>{PHONE_DISPLAY}</b></a>
<a href="mailto:{EMAIL}"><span>{lbl[1]}</span><b>{EMAIL}</b></a>
<a href="{INSTAGRAM}"><span>{lbl[2]}</span><b>@psychicreziprague</b></a>
</div>
</div>
</section>"""


def footer(lang, active, lang_href):
    t = UI[lang]
    other = t["lang_code"]
    links = []
    for key, label, href in FOOTER_NAV[lang]:
        cur = ' aria-current="page"' if key == active else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    home_label = "Home" if lang == "en" else "Úvod"
    return f"""<footer class="n-footer">
<div class="n-footer__in">
<p class="n-footer__mark" aria-hidden="true">Rezi<span>in heels.</span></p>
<nav class="n-footer__nav" aria-label="{t['pages_label']}">
<a href="{t['home']}">{home_label}</a>
{chr(10).join(links)}
</nav>
<div class="n-footer__row">
<div class="n-footer__contacts"><a href="{esc(WA[lang])}">WhatsApp {PHONE_DISPLAY}</a><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{INSTAGRAM}">Instagram @psychicreziprague</a></div>
<div class="n-footer__contacts"><span class="n-footer__place">{t['place']}</span><a href="{lang_href}" lang="{other}" hreflang="{other}">{t['lang_long']}</a></div>
</div>
<p class="n-footer__legal">{t['rights']} · {t['legal']}</p>
</div>
</footer>"""


# ---------------------------------------------------------------- build
def build(page):
    path = ROOT / page["out"]
    src = path.read_text(encoding="utf-8")
    m = re.search(r"<head>.*?</head>", src, re.S)
    if not m:
        raise SystemExit(f"no <head> in {path}")
    head = normalise_head(m.group(0))
    lang = page["lang"]
    lang_href = counterpart(head, lang)
    frag = (FRAGMENTS / page["frag"]).read_text(encoding="utf-8").strip("\n")
    body = "\n".join([
        f'<body class="n-body">',
        header(lang, page["nav"], lang_href),
        '<main id="main">',
        frag,
        closing_cta(lang, page["cta"]),
        "</main>",
        footer(lang, page["nav"], lang_href),
        '<script src="/assets/nightout.js" defer></script>',
        "</body>",
    ])
    can = re.search(r'<link rel="canonical" href="([^"]+)"', head)
    head = faq_schema.sync(head, body, can.group(1) if can else None)
    head = entity_schema.sync(head, lang, can.group(1) if can else None)
    out = f'<!DOCTYPE html>\n<!-- night-out subpage: generated by tools/build_subpages.py, edit tools/pages/{page["frag"]} -->\n<html lang="{lang}">\n{head}\n{body}\n</html>\n'
    changed = out != src
    if changed:
        path.write_text(out, encoding="utf-8")
    return changed


def main():
    only = set(sys.argv[1:])
    n = 0
    for p in PAGES:
        if only and p["out"] not in only:
            continue
        if build(p):
            n += 1
            print("updated", p["out"])
    print(f"{n} page(s) changed")


if __name__ == "__main__":
    main()
