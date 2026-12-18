#!/usr/bin/env python3
"""Mirror the editorial home footer on the public HTML pages in the sitemap."""
import re
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
FOOTER = re.compile(r"<footer\b[^>]*>[\s\S]*?</footer>", re.I)
HEAD_END = re.compile(r"</head>", re.I)
STYLESHEET = '<link rel="stylesheet" href="/assets/personale-v1/footer.css?v=1">'

def normalize(root=ROOT):
    reference, = FOOTER.findall((root / "index.html").read_text(encoding="utf-8"))
    footer = reference.replace("<footer>", '<footer class="ea-shared-footer">', 1)
    # The historic /#metodo anchor belongs to the home, not to every page.
    footer = footer.replace(' id="metodo"', "")
    paths = sorted({
        urlparse(node.text).path.lstrip("/")
        for node in ElementTree.parse(root / "sitemap.xml").iterfind(".//{*}loc")
        if node.text and urlparse(node.text).netloc == "emiralili.it"
        and re.fullmatch(r"[^/]+\.html", urlparse(node.text).path.lstrip("/"))
        and urlparse(node.text).path != "/index.html"
    })
    pending = []
    for name in paths:
        path = root / name
        source = path.read_bytes().decode("utf-8")
        revised, count = FOOTER.subn(lambda _: footer, source)
        if count != 1:
            raise ValueError(f"{name}: expected one footer, found {count}")
        if STYLESHEET not in revised:
            revised, count = HEAD_END.subn(lambda m: STYLESHEET + m.group(), revised)
            if count != 1:
                raise ValueError(f"{name}: expected one closing head tag")
        if source != revised:
            pending.append((path, revised))
    for path, revised in pending:
        path.write_bytes(revised.encode("utf-8"))
    print(f"Shared footer: {len(paths)} internal pages checked; {len(pending)} updated.")

if __name__ == "__main__":
    normalize()
