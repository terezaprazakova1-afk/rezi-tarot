#!/usr/bin/env python3
"""Keep FAQPage JSON-LD identical to the FAQ that is visible on the page.

The visible FAQ is every <details class="n-faq"><summary>Q</summary><p>A</p></details>
in the page body. The FAQPage node in the <head> JSON-LD is rewritten from it
(created if missing, removed if the page has no visible FAQ any more).
Idempotent. Used by tools/build_subpages.py; run directly for the homepages:

    python3 tools/faq_schema.py index.html cs/index.html
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FAQ_RE = re.compile(r'<details class="n-faq"[^>]*>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>', re.S)
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def text(fragment):
    s = re.sub(r"<[^>]+>", "", fragment)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def visible_faq(body):
    return [(text(q), text(a)) for q, a in FAQ_RE.findall(body)]


def dump(data):
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def faq_node(pairs, base):
    node = dict(base) if base else {"@type": "FAQPage"}
    node["mainEntity"] = [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
        for q, a in pairs
    ]
    return node


def sync(head, body, page_url=None):
    """Return head with its FAQPage JSON-LD rebuilt from the visible FAQ in body."""
    pairs = visible_faq(body)
    scripts = list(LD_RE.finditer(head))
    done = False
    out = head
    # walk scripts from the end so offsets stay valid
    for m in reversed(scripts):
        data = json.loads(m.group(1))
        changed = False
        if isinstance(data, dict) and data.get("@type") == "FAQPage":
            if pairs:
                new = faq_node(pairs, data)
                changed = new != data
                data = new
            else:
                out = out[:m.start()] + out[m.end():]
                done = True
                continue
            done = True
        elif isinstance(data, dict) and isinstance(data.get("@graph"), list):
            g = data["@graph"]
            for i, n in enumerate(g):
                if isinstance(n, dict) and n.get("@type") == "FAQPage":
                    done = True
                    if pairs:
                        new = faq_node(pairs, n)
                        if new != n:
                            g[i] = new
                            changed = True
                    else:
                        del g[i]
                        changed = True
                    break
        if changed:
            out = out[:m.start(1)] + dump(data) + out[m.end(1):]
    if pairs and not done:
        base = {"@type": "FAQPage"}
        if page_url:
            base["@id"] = page_url + "#faq"
        # add to the first @graph if there is one, else as its own script
        for m in LD_RE.finditer(out):
            data = json.loads(m.group(1))
            if isinstance(data, dict) and isinstance(data.get("@graph"), list):
                data["@graph"].append(faq_node(pairs, base))
                out = out[:m.start(1)] + dump(data) + out[m.end(1):]
                break
        else:
            node = {"@context": "https://schema.org"}
            node.update(faq_node(pairs, base))
            out = out.replace("</head>", '<script type="application/ld+json">%s</script>\n</head>' % dump(node))
    return out


def sync_file(path):
    src = path.read_text(encoding="utf-8")
    m = re.search(r"<head>.*?</head>", src, re.S)
    head, body = m.group(0), src[m.end():]
    can = re.search(r'<link rel="canonical" href="([^"]+)"', head)
    new = sync(head, body, can.group(1) if can else None)
    if new != head:
        path.write_text(src[:m.start()] + new + src[m.end():], encoding="utf-8")
        return True
    return False


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        print(("updated " if sync_file(ROOT / arg) else "unchanged ") + arg)
