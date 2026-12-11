#!/usr/bin/env python3
"""One business, one person, everywhere: keep the Rezi Tarot entity identical
in the JSON-LD of every page.

* Business  @id https://rezitarot.com/#business  (ProfessionalService)
* Person    @id https://rezitarot.com/#rezi      (Rezi, founder of the business)
* WebSite   @id https://rezitarot.com/#website   (homepages only)

What it does to a page <head>:
* every full business node (not a bare {"@id": ...} reference) gets the shared
  CORE fields; its address, areaServed and description are left exactly as
  they are on the page (aggregateRating/review are dropped: self-serving);
* a page with no business node gets one (address/areaServed copied verbatim
  from the homepage node, so the Google Business Profile data never drifts);
* the Person node (AboutPage.mainEntity, or the homepage graph) is rebuilt
  from PERSON with the stable @id;
* on the two homepages the full price list (makesOffer) is written from
  OFFERS, and Person + WebSite nodes are added to the graph.

Idempotent. Used by tools/build_subpages.py; run directly for the homepages:

    python3 tools/entity_schema.py index.html cs/index.html

Change prices or contact details HERE, then re-run the builder and this
script, and update the visible copy + llms.txt/llms-full.txt to match.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)

SITE = "https://rezitarot.com/"
BUSINESS_ID = SITE + "#business"
PERSON_ID = SITE + "#rezi"
WEBSITE_ID = SITE + "#website"
HOMES = {SITE: "en", SITE + "cs/": "cs"}
INSTAGRAM = "https://instagram.com/psychicreziprague"
GOOGLE = "https://share.google/6CUglbdVbFQQhPnTe"  # already on the site (Google reviews link)

# Kept verbatim from the homepage JSON-LD. Do NOT edit: it mirrors the
# Google Business Profile area and must stay as it is.
ADDRESS = {"@type": "PostalAddress", "addressLocality": "Prague", "addressCountry": "CZ"}
AREA = [{"@type": "City", "name": "Prague"}, "Worldwide"]

CORE = {
    "name": "Rezi Tarot",
    "alternateName": ["Rezi in heels", "Rezi Tarot - Psychic Prague"],
    "slogan": "Tarot, in heels.",
    "url": SITE,
    "logo": SITE + "brand/rt-logo-ig-vino-krem.png",
    "image": SITE + "images/og.jpg",
    "telephone": "+420737079739",
    "email": "rezitarot@gmail.com",
    "sameAs": [INSTAGRAM, GOOGLE],
    "founder": {"@id": PERSON_ID},
    "foundingDate": "2005",
    "availableLanguage": ["Czech", "English"],
    "knowsLanguage": ["cs", "en"],
    "knowsAbout": ["Tarot reading", "Oracle cards", "Cartomancy", "Runes",
                   "Tarot readings for events", "Tarot rituals",
                   "Fortune telling", "Mariášky (Czech playing-card cartomancy)"],
    "priceRange": "290–2500 CZK",
    "currenciesAccepted": "CZK, EUR",
    "paymentAccepted": "QR code bank transfer, PayPal",
}

DESCRIPTION = {
    "en": "Tarot, in heels. Rezi reads tarot and oracle cards in Prague since 2005: online readings from €12 (private video readings €40), a Tête-à-Tête at café Alchymist, and the reading table for your event. English and Czech.",
    "cs": "Tarot v heels. Rezi vykládá tarot a orákulum v Praze od roku 2005: výklady online od 290 Kč (soukromé video 990 Kč), tête-à-tête v kavárně Alchymist a stůl s kartami na tvůj event. Česky i anglicky.",
}

PERSON = {
    "en": {
        "name": "Rezi",
        "jobTitle": "Tarot Reader & Psychic",
        "description": "Prague tarot and oracle reader since 2005. Tarot, in heels: private video readings, Tête-à-Tête sessions at café Alchymist and readings for events, in English and Czech. Works with tarot, oracle cards, runes and an old Slavic method of divination she came across by chance.",
        "url": SITE + "about/",
        "knowsAbout": ["Tarot", "Cartomancy", "Oracle cards", "Runes", "Slavic divination", "Rituals", "Psychic readings"],
    },
    "cs": {
        "name": "Rezi",
        "jobTitle": "Kartářka a věštkyně",
        "description": "Rezi je pražská kartářka, která vykládá tarot a orákulum od roku 2005. Online video výklady, tête-à-tête v Praze a eventy, česky i anglicky. Pracuje také se starou slovanskou věšteckou metodou, ke které se dostala náhodou.",
        "url": SITE + "cs/o-mne/",
        "knowsAbout": ["Tarot", "Kartomancie", "Orákula", "Runy", "Slovanské věštění", "Rituály", "Věštění"],
    },
}
PERSON_SHARED = {
    "image": SITE + "images/selected/rezi-portrait-960.webp",
    "worksFor": {"@id": BUSINESS_ID},
    "knowsLanguage": ["cs", "en"],
    "sameAs": [INSTAGRAM],
}

# name, description, CZK, EUR, page, per-hour?
OFFERS = {
    "en": [
        ("Tsa Tsa Card", "One card and a voice note within 24 hours.", 290, 12, "online-tarot-reading/", False),
        ("Quick Tea", "One question, one straight answer. The easy way in for a first reading.", 490, 20, "online-tarot-reading/", False),
        ("Private video reading (Spill the Tea, Red Flag or Green Light?, Temple Oracle, Boss Moves, Stay or Sashay?, No Filter)",
         "A private ~30-minute video reading made for you, cards on camera, sent as an unlisted YouTube link, usually within 10 days. English or Czech.", 990, 40, "online-tarot-reading/", False),
        ("Your 2027 Era", "Your 2027 month by month on private video. Videos go out towards the end of the year; Era readings run until Valentine’s Day.", 1490, 60, "online-tarot-reading/", False),
        ("Tête-à-Tête: private tarot reading in Prague, 60 minutes", "Face to face at café Alchymist, Holešovice, Prague. Tarot or oracle, English or Czech.", 1690, 70, "tarot-reading-prague/", False),
        ("Tête-à-Tête: private tarot reading in Prague, 30 minutes", "Face to face at café Alchymist, Holešovice, Prague. Tarot or oracle, English or Czech.", 990, 40, "tarot-reading-prague/", False),
        ("Tarot reader for events", "Brand launches, corporate parties, influencer events and weddings. Booked by the hour, English or Czech.", 2500, 100, "events/", True),
    ],
    "cs": [
        ("Tsa Tsa Card", "Jedna karta a hlasovka do 24 hodin.", 290, 12, "cs/vyklad-karet-online/", False),
        ("Quick Tea", "Jedna otázka, jedna přímá odpověď. Ideální první výklad.", 490, 20, "cs/vyklad-karet-online/", False),
        ("Soukromý video výklad (Spill the Tea, Red Flag or Green Light?, Temple Oracle, Boss Moves, Stay or Sashay?, No Filter)",
         "Soukromé cca 30minutové video jen pro tebe, karty na kameře, jako neveřejný odkaz na YouTube, obvykle do 10 dní. Česky, nebo anglicky.", 990, 40, "cs/vyklad-karet-online/", False),
        ("Your 2027 Era", "Tvůj rok 2027 měsíc po měsíci na soukromém videu. Videa posílám ke konci roku, Era výklady dělám do Valentýna.", 1490, 60, "cs/vyklad-karet-online/", False),
        ("Tête-à-tête: osobní výklad karet v Praze, 60 minut", "Tváří v tvář v kavárně Alchymist v Holešovicích. Tarot, nebo orákulum, česky i anglicky.", 1690, 70, "cs/vyklad-karet-praha/", False),
        ("Tête-à-tête: osobní výklad karet v Praze, 30 minut", "Tváří v tvář v kavárně Alchymist v Holešovicích. Tarot, nebo orákulum, česky i anglicky.", 990, 40, "cs/vyklad-karet-praha/", False),
        ("Kartářka a věštkyně na akce", "Launche značek, firemní večírky, influencer eventy a svatby. Na hodiny, česky i anglicky.", 2500, 100, "cs/vestkyne-na-akce/", True),
    ],
}


def offers(lang):
    out = []
    for name, desc, czk, eur, page, hourly in OFFERS[lang]:
        specs = []
        for price, cur in ((czk, "CZK"), (eur, "EUR")):
            spec = {"@type": "UnitPriceSpecification", "price": str(price), "priceCurrency": cur}
            if hourly:
                spec.update({"unitCode": "HUR", "unitText": "hour" if lang == "en" else "hodina"})
            specs.append(spec)
        out.append({
            "@type": "Offer",
            "price": str(czk),
            "priceCurrency": "CZK",
            "priceSpecification": specs,
            "url": SITE + page,
            "itemOffered": {"@type": "Service", "name": name, "description": desc,
                            "provider": {"@id": BUSINESS_ID}},
        })
    return out


def person(lang):
    p = {"@type": "Person", "@id": PERSON_ID}
    p.update(PERSON[lang])
    p.update(PERSON_SHARED)
    return p


def business(existing, lang, home):
    """Business node: CORE + whatever page-specific fields the page already had."""
    node = {"@type": "ProfessionalService", "@id": BUSINESS_ID}
    node.update(CORE)
    node["address"] = existing.get("address", ADDRESS)
    node["areaServed"] = existing.get("areaServed", AREA)
    node["description"] = existing.get("description", DESCRIPTION[lang])
    if home:
        node["makesOffer"] = offers(lang)
    elif "makesOffer" in existing:
        node["makesOffer"] = existing["makesOffer"]
    # aggregateRating / review are deliberately NOT carried over: reviews of
    # the business on its own site are "self-serving" for Google and the
    # quotes come from Google Maps. The reviews stay visible on the pages.
    return node


def website(lang):
    return {"@type": "WebSite", "@id": WEBSITE_ID, "url": SITE, "name": "Rezi Tarot",
            "inLanguage": ["en", "cs"], "publisher": {"@id": BUSINESS_ID}}


def dump(data):
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def _fix(obj, lang, home, state):
    """Walk a JSON-LD value, rewriting business and person nodes in place."""
    if isinstance(obj, list):
        return [_fix(v, lang, home, state) for v in obj]
    if not isinstance(obj, dict):
        return obj
    if obj.get("@id") == BUSINESS_ID and len(obj) > 1:
        state["business"] = True
        node = business(obj, lang, home)
        if "@context" in obj:
            node = {"@context": obj["@context"], **node}
        return node
    if obj.get("@type") == "Person" and obj.get("name") == "Rezi":
        state["person"] = True
        return person(lang)
    return {k: _fix(v, lang, home, state) for k, v in obj.items()}


def sync(head, lang, page_url=None):
    home = page_url in HOMES
    state = {"business": False, "person": False}
    out = head
    scripts = list(LD_RE.finditer(head))
    for m in reversed(scripts):
        raw = m.group(1)
        data = json.loads(raw)
        new = _fix(data, lang, home, state)
        if isinstance(new, dict) and "@context" not in new:
            new = {"@context": "https://schema.org", **new}
        if home and isinstance(new, dict) and isinstance(new.get("@graph"), list):
            g = new["@graph"]
            if not any(isinstance(n, dict) and n.get("@id") == PERSON_ID for n in g):
                g.insert(1, person(lang))
                state["person"] = True
            if not any(isinstance(n, dict) and n.get("@id") == WEBSITE_ID for n in g):
                g.insert(2, website(lang))
        if new != data:
            out = out[:m.start(1)] + dump(new) + out[m.end(1):]
    if not state["business"]:
        node = {"@context": "https://schema.org"}
        node.update(business({}, lang, False))
        tag = '<script type="application/ld+json">%s</script>\n' % dump(node)
        last = list(LD_RE.finditer(out))
        if last:
            end = last[-1].end()
            out = out[:end] + "\n" + tag.rstrip("\n") + out[end:]
        else:
            out = out.replace("</head>", tag + "</head>")
    return out


def sync_file(path):
    src = path.read_text(encoding="utf-8")
    m = re.search(r"<head>.*?</head>", src, re.S)
    head = m.group(0)
    lang = re.search(r'<html lang="([a-z]+)"', src).group(1)
    can = re.search(r'<link rel="canonical" href="([^"]+)"', head)
    new = sync(head, lang, can.group(1) if can else None)
    if new != head:
        path.write_text(src[:m.start()] + new + src[m.end():], encoding="utf-8")
        return True
    return False


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        print(("updated " if sync_file(ROOT / arg) else "unchanged ") + arg)
