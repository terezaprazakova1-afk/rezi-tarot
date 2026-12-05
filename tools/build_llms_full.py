#!/usr/bin/env python3
"""Write /llms-full.txt = /llms.txt + the "At a glance" fact boxes + every
visible FAQ on the site, so AI assistants get the same answers the pages show.

Run after tools/build_subpages.py (and after editing llms.txt):

    python3 tools/build_llms_full.py
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from faq_schema import FAQ_RE, text  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://rezitarot.com"

# page file, public URL path, heading
PAGES = [
    ("about/index.html", "/about/", "About Rezi"),
    ("index.html", "/", "Homepage (English)"),
    ("online-tarot-reading/index.html", "/online-tarot-reading/", "Online tarot reading"),
    ("tarot-reading-prague/index.html", "/tarot-reading-prague/", "Tarot reading in Prague"),
    ("fortune-teller-prague/index.html", "/fortune-teller-prague/", "Fortune teller in Prague: Czech cards, tarot and runes"),
    ("events/index.html", "/events/", "Tarot reader for events"),
    ("cs/o-mne/index.html", "/cs/o-mne/", "O mně"),
    ("cs/index.html", "/cs/", "Úvod (česky)"),
    ("cs/vyklad-karet-online/index.html", "/cs/vyklad-karet-online/", "Výklad karet online"),
    ("cs/vyklad-karet-praha/index.html", "/cs/vyklad-karet-praha/", "Kartářka Praha, výklad karet osobně"),
    ("cs/vedma-praha/index.html", "/cs/vedma-praha/", "Vědma Praha: mariášky, tarot a runy"),
    ("cs/vestkyne-na-akce/index.html", "/cs/vestkyne-na-akce/", "Kartářka a věštkyně na akce"),
]
DEFS_RE = re.compile(r'<dl class="n-defs">(.*?)</dl>', re.S)
DEF_RE = re.compile(r"<dt>(.*?)</dt><dd>(.*?)</dd>", re.S)
A_RE = re.compile(r'<a\b[^>]*\bhref="([^"]+)"[^>]*>(.*?)</a>', re.S)


def md_links(fragment, page_url):
    """Plain text like faq_schema.text(), but links kept as [text](absolute url)."""
    def link(m):
        href, label = m.group(1), text(m.group(2))
        if href.startswith("#"):
            href = SITE + page_url + href
        elif href.startswith("/"):
            href = SITE + href
        return f"[{label}]({href})"
    return text(A_RE.sub(link, fragment))


def main():
    out = [(ROOT / "llms.txt").read_text(encoding="utf-8").rstrip("\n"), ""]
    out.append("# Page by page")
    out.append("")
    out.append("The sections below repeat, word for word, the fact boxes and FAQs that are visible on each page. The answers are written in Rezi's own voice: \"I\" means Rezi.")
    for path, url, title in PAGES:
        src = (ROOT / path).read_text(encoding="utf-8")
        body = src[src.find("<body"):]
        facts = []
        if "/about/" in url or "/o-mne/" in url:
            m = DEFS_RE.search(body)
            if m:
                facts = [(text(a), text(b)) for a, b in DEF_RE.findall(m.group(1))]
        faq = [(text(q), md_links(a, url)) for q, a in FAQ_RE.findall(body)]
        if not facts and not faq:
            continue
        out += ["", f"## {title}", "", f"Source: {SITE}{url}", ""]
        for k, v in facts:
            out.append(f"- {k}: {v}")
        if facts and faq:
            out.append("")
        for q, a in faq:
            out += [f"### {q}", "", a, ""]
        while out and out[-1] == "":
            out.pop()
    (ROOT / "llms-full.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("wrote llms-full.txt")


if __name__ == "__main__":
    main()
