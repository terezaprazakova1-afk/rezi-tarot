#!/usr/bin/env python3
"""Idempotent: homepage order readings-first (readings -> tete-a-tete -> events -> boudoir -> workshops)."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = {
 "en": dict(path="index.html",
   m=dict(nav="<!-- STICKY NAV -->",hero="<!-- 01 GETTING READY -->",how="<!-- HOW I READ -->",table="<!-- 02 THE TABLE -->",seance="<!-- 03 SEANCE -->",floor="<!-- 04 THE DANCE FLOOR -->",after="<!-- 05 AFTER DARK -->",reviews="<!-- REVIEWS -->",boudoir="<!-- 06 THE BOUDOIR -->",faq="<!-- FAQ -->",foot="<!-- FOOTER -->"),
   nav=[("Readings","/online-tarot-reading/"),("Events","/events/"),("The Boudoir","/boudoir/"),("Workshops","/workshops/"),("About","/about/"),("Journal","/blog.html")],
   extra=[("FAQ","#faq")], book=("Book","/#table"), float_label="Book a reading",
   hero=('<a class="n-cta" href="#table" style="color:#f6eee3">Book a reading <span aria-hidden="true" style="display:inline-block;width:48px;height:1px;background:#e9b8a6"></span></a>','#afterdark','Or book me for your event')),
 "cs": dict(path="cs/index.html",
   m=dict(nav="<!-- NAV -->",hero="<!-- 01 -->",how="<!-- JAK ČTU -->",table="<!-- 02 VÝKLADY -->",seance="<!-- 03 SÉANCE -->",floor="<!-- 04 PARKET -->",after="<!-- 05 PO SETMĚNÍ -->",reviews="<!-- RECENZE -->",boudoir="<!-- 06 BUDOÁR -->",faq="<!-- OTÁZKY -->",foot="<!-- PATIČKA -->"),
   nav=[("Výklady","/cs/vyklad-karet-online/"),("Eventy","/cs/vestkyne-na-akce/"),("Budoár","/cs/budoar/"),("Workshopy","/cs/workshopy/"),("O mně","/cs/o-mne/"),("Journal","/cs/blog.html")],
   extra=[("Otázky","#faq")], book=("Chci výklad","/cs/#table"), float_label="Chci výklad",
   hero=('<a class="n-cta" href="#table" style="color:#f6eee3">Vyber si výklad <span aria-hidden="true" style="display:inline-block;width:48px;height:1px;background:#e9b8a6"></span></a>','#afterdark','Nebo mě pozvi na event')),
}
ORDER = ["hero","how","table","reviews","seance","after","boudoir","floor","faq"]
NUM = {"table":"02","seance":"03","after":"04","boudoir":"05","floor":"06"}
KICK = re.compile(r'(margin-right:12px">)(0\d)(</span>)')
for lang,c in CFG.items():
    p = ROOT/c["path"]; s = p.read_text(encoding="utf-8")
    pos = sorted((s.index(v),k) for k,v in c["m"].items())
    start, end = pos[0][0], c["m"]["foot"]
    blocks = {}
    for i,(at,k) in enumerate(pos[:-1]):
        blocks[k] = s[at:pos[i+1][0]]
    pre, post = s[:start], s[s.index(end):]
    nav = blocks["nav"]
    dl = "\n".join(f'<a class="n-link" href="{h}">{t}</a>' for t,h in c["nav"])
    nav = re.sub(r'(<nav aria-label="[^"]*" class="n-navlinks"[^>]*>\n).*?(\n<a class="n-link" href="/(?:cs/)?">)', lambda m: m.group(1)+dl+m.group(2), nav, count=1, flags=re.S)
    nav = re.sub(r'(class="n-pill" href=")[^"]*(">)[^<]*(</a>\n</nav>)', lambda m: m.group(1)+c["book"][1]+m.group(2)+c["book"][0]+m.group(3), nav, count=1)
    nav = re.sub(r'(<div class="n-burger"[^>]*>\n<a class="n-pill" href=")[^"]*(" style="padding:0 18px">)[^<]*(</a>)', lambda m: m.group(1)+c["book"][1]+m.group(2)+c["book"][0]+m.group(3), nav, count=1)
    ms = "font-family:'Gloock',Georgia,serif;font-size:32px;padding:10px 0"
    ml = "\n".join(f'<a href="{h}" style="text-decoration:none;color:#f6eee3;{ms}">{t}</a>' for t,h in c["nav"]+c["extra"])
    nav = re.sub(r'(<nav id="n-menu"[^>]*>\n).*?(\n<a href="[^"]*" style="text-decoration:none;color:#e9b8a6)', lambda m: m.group(1)+ml+m.group(2), nav, count=1, flags=re.S)
    hero = blocks["hero"]
    hero = re.sub(r'<div class="n-up3" style="display:flex;flex-wrap:wrap;align-items:center;gap:8px 32px">.*?</div>',
        lambda m: f'<div class="n-up3" style="display:flex;flex-wrap:wrap;align-items:center;gap:8px 32px">{c["hero"][0]}<a href="{c["hero"][1]}" style="display:inline-flex;align-items:center;min-height:44px;font-size:12px;letter-spacing:.24em;text-transform:uppercase;color:rgba(246,238,227,.7);text-decoration:underline;text-underline-offset:5px">{c["hero"][2]}</a></div>', hero, count=1, flags=re.S)
    blocks["hero"] = hero
    out = [nav]
    for k in ORDER:
        b = blocks[k]
        if k in NUM: b = KICK.sub(lambda m: m.group(1)+NUM[k]+m.group(3), b, count=1)
        out.append(b)
    post = re.sub(r'(<a class="n-float n-pill" href=")[^"]*(" style="[^"]*">)[^<]*(</a>)', lambda m: m.group(1)+c["book"][1]+m.group(2)+c["float_label"]+m.group(3), post, count=1)
    p.write_text(pre+"".join(out)+post, encoding="utf-8"); print("ok", p)
