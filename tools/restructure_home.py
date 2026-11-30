#!/usr/bin/env python3
"""One-off (idempotent) homepage restructure: reorder sections to the new concept
(events -> workshops -> boudoir -> reviews -> readings) and point nav to the subpages."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent

CFG = {
 "en": dict(path="index.html",
   marks=["<!-- STICKY NAV -->","<!-- 01 GETTING READY -->","<!-- HOW I READ -->","<!-- 02 THE TABLE -->","<!-- 03 SEANCE -->","<!-- 04 THE DANCE FLOOR -->","<!-- 05 AFTER DARK -->","<!-- REVIEWS -->","<!-- 06 THE BOUDOIR -->","<!-- FAQ -->","<!-- FOOTER -->"],
   nav=[("The Boudoir","/boudoir/"),("Workshops","/workshops/"),("Events","/events/"),("Readings","/online-tarot-reading/"),("About","/about/"),("Journal","/blog.html")],
   extra=[("FAQ","#faq")], lang=("CZ","Česky","/cs/"), book=("Book me","/events/"), menu_label="Main", mobile_label="Mobile",
   hero_old='<a class="n-cta n-up3" href="#table" style="color:#f6eee3">Book a reading <span aria-hidden="true" style="display:inline-block;width:48px;height:1px;background:#e9b8a6"></span></a>',
   hero_new='<div class="n-up3" style="display:flex;flex-wrap:wrap;align-items:center;gap:8px 32px"><a class="n-cta" href="#afterdark" style="color:#f6eee3">Book me for your event <span aria-hidden="true" style="display:inline-block;width:48px;height:1px;background:#e9b8a6"></span></a><a href="#table" style="display:inline-flex;align-items:center;min-height:44px;font-size:12px;letter-spacing:.24em;text-transform:uppercase;color:rgba(246,238,227,.7);text-decoration:underline;text-underline-offset:5px">Or book a reading</a></div>',
   foot_old='<a href="/online-tarot-reading/" style="color:rgba(246,238,227,.7);text-decoration:none">Online readings</a>',
   foot_new='<a href="/boudoir/" style="color:rgba(246,238,227,.7);text-decoration:none">The Boudoir</a> · <a href="/workshops/" style="color:rgba(246,238,227,.7);text-decoration:none">Workshops</a> · <a href="/online-tarot-reading/" style="color:rgba(246,238,227,.7);text-decoration:none">Online readings</a>'),
 "cs": dict(path="cs/index.html",
   marks=["<!-- NAV -->","<!-- 01 -->","<!-- JAK ČTU -->","<!-- 02 VÝKLADY -->","<!-- 03 SÉANCE -->","<!-- 04 PARKET -->","<!-- 05 PO SETMĚNÍ -->","<!-- RECENZE -->","<!-- 06 BUDOÁR -->","<!-- OTÁZKY -->","<!-- PATIČKA -->"],
   nav=[("Budoár","/cs/budoar/"),("Workshopy","/cs/workshopy/"),("Eventy","/cs/vestkyne-na-akce/"),("Výklady","/cs/vyklad-karet-online/"),("O mně","/cs/o-mne/"),("Journal","/cs/blog.html")],
   extra=[("Otázky","#faq")], lang=("EN","English","/"), book=("Pozvi mě","/cs/vestkyne-na-akce/"), menu_label="Hlavní menu", mobile_label="Mobilní menu",
   hero_old='<a class="n-cta n-up3" href="#table" style="color:#f6eee3">Vyber si výklad <span aria-hidden="true" style="display:inline-block;width:48px;height:1px;background:#e9b8a6"></span></a>',
   hero_new='<div class="n-up3" style="display:flex;flex-wrap:wrap;align-items:center;gap:8px 32px"><a class="n-cta" href="#afterdark" style="color:#f6eee3">Pozvi mě na event <span aria-hidden="true" style="display:inline-block;width:48px;height:1px;background:#e9b8a6"></span></a><a href="#table" style="display:inline-flex;align-items:center;min-height:44px;font-size:12px;letter-spacing:.24em;text-transform:uppercase;color:rgba(246,238,227,.7);text-decoration:underline;text-underline-offset:5px">Nebo si vyber výklad</a></div>',
   foot_old='<a href="/cs/vyklad-karet-online/" style="color:rgba(246,238,227,.7);text-decoration:none">Výklad online</a>',
   foot_new='<a href="/cs/budoar/" style="color:rgba(246,238,227,.7);text-decoration:none">Budoár</a> · <a href="/cs/workshopy/" style="color:rgba(246,238,227,.7);text-decoration:none">Workshopy</a> · <a href="/cs/vyklad-karet-online/" style="color:rgba(246,238,227,.7);text-decoration:none">Výklad online</a>'),
}
# new order by index into marks: hero, afterdark, floor, boudoir, reviews, manifesto, table, seance, faq
ORDER = [1, 6, 5, 8, 7, 2, 3, 4, 9]
NUM = {6: "02", 5: "03", 8: "04", 3: "05", 4: "06"}
KICK = re.compile(r'(margin-right:12px">)(0\d)(</span>)')

def run(lang):
    c = CFG[lang]; p = ROOT / c["path"]; s = p.read_text(encoding="utf-8")
    if "<!-- restructured -->" in s:
        print(p, "already restructured"); return
    pos = [s.index(m) for m in c["marks"]]
    pre, post = s[:pos[0]], s[pos[-1]:]
    blocks = [s[pos[i]:pos[i+1]] for i in range(len(pos)-1)]
    nav = blocks[0]
    # desktop nav
    dl = "\n".join(f'<a class="n-link" href="{h}">{t}</a>' for t, h in c["nav"])
    nav = re.sub(r'(<nav aria-label="[^"]*" class="n-navlinks"[^>]*>\n).*?(\n</nav>)',
                 lambda m: m.group(1) + dl + f'\n<a class="n-link" href="{c["lang"][2]}">{c["lang"][0]}</a>\n<a class="n-pill" href="{c["book"][1]}">{c["book"][0]}</a>' + m.group(2), nav, count=1, flags=re.S)
    nav = re.sub(r'(<div class="n-burger"[^>]*>\n<a class="n-pill" href=")[^"]*(" style="padding:0 18px">)[^<]*(</a>)',
                 lambda m: m.group(1) + c["book"][1] + m.group(2) + c["book"][0] + m.group(3), nav, count=1)
    ms = "font-family:'Gloock',Georgia,serif;font-size:32px;padding:10px 0"
    ml = "\n".join(f'<a href="{h}" style="text-decoration:none;color:#f6eee3;{ms}">{t}</a>' for t, h in c["nav"] + c["extra"])
    nav = re.sub(r'(<nav id="n-menu"[^>]*>\n).*?(\n<a href="[^"]*" style="text-decoration:none;color:#e9b8a6)',
                 lambda m: m.group(1) + ml + m.group(2), nav, count=1, flags=re.S)
    out = [nav]
    for i in ORDER:
        b = blocks[i]
        if i in NUM:
            b = KICK.sub(lambda m: m.group(1) + NUM[i] + m.group(3), b, count=1)
        out.append(b)
    body = "".join(out)
    if c["hero_old"]:
        assert c["hero_old"] in body; body = body.replace(c["hero_old"], c["hero_new"])
    assert c["foot_old"] in post; post = post.replace(c["foot_old"], c["foot_new"], 1)
    post = re.sub(r'(<a class="n-float n-pill" href=")[^"]*(" style="[^"]*">)[^<]*(</a>)',
                  lambda m: m.group(1) + c["book"][1] + m.group(2) + c["book"][0] + m.group(3), post, count=1)
    s = pre.replace("<!-- night-out -->", "<!-- night-out --><!-- restructured -->", 1) + body + post
    p.write_text(s, encoding="utf-8"); print("restructured", p)

for l in ("en", "cs"):
    run(l)
