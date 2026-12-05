#!/usr/bin/env python3
from pathlib import Path
import re, json, sys
from datetime import datetime, timedelta, timezone
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo
from html import escape, unescape

ROOT = Path(__file__).resolve().parents[1]
TODAY = "2026-09-20"

NOINDEX = {
    "admin.html": "noindex,nofollow",
    "preventivi.html": "noindex,nofollow",
    "blog.html": "noindex,follow",
    "share.html": "noindex,follow",
    "article.html": "noindex,follow",
    "news.html": "noindex,follow",
    "libri-media.html": "noindex,follow",
    "metodo.html": "noindex,follow",
    "press.html": "noindex,follow",
    "cosa-faccio.html": "noindex,follow",
    "impegno.html": "noindex,follow",
}

EXCLUDE_FROM_SITEMAP = set(NOINDEX) | {"404.html"}
TOPIC_PAGES = {
    "medio-oriente.html", "palestina-israele.html", "sanzioni-lawfare.html",
    "energia-rotte.html", "russia-cina-nato.html", "balcani-macedonia.html",
}

def set_noindex(filename, directive):
    path = ROOT / filename
    if not path.exists(): return False
    s = path.read_text(encoding="utf-8", errors="ignore")
    meta = f'<meta name="robots" content="{directive}">'
    if re.search(r'<meta\s+name=["\']robots["\'][^>]*>', s, re.I):
        ns = re.sub(r'<meta\s+name=["\']robots["\'][^>]*>', meta, s, count=1, flags=re.I)
    elif '</head>' in s:
        ns = s.replace('</head>', meta + '</head>', 1)
    else:
        return False
    if ns != s:
        path.write_text(ns, encoding="utf-8")
        return True
    return False

def canonical_for(path, source):
    if path.name == "index.html":
        return "https://emiralili.it/"
    m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', source, re.I)
    if not m:
        m = re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical["\']', source, re.I)
    if m and m.group(1).startswith("https://emiralili.it/"):
        return m.group(1).split('#')[0]
    return f"https://emiralili.it/{path.name}"

def lastmod_for(source):
    explicit = re.search(r'<meta name="sitemap-lastmod" content="(\d{4}-\d{2}-\d{2})"', source, re.I)
    known = ""
    for key in ("dateModified", "datePublished"):
        m = re.search(rf'["\']{key}["\']\s*:\s*["\'](\d{{4}}-\d{{2}}-\d{{2}})', source, re.I)
        if m:
            known = m.group(1)
            break
    if not known:
        m = re.search(r'<time[^>]+datetime=["\'](\d{4}-\d{2}-\d{2})', source, re.I)
        known = m.group(1) if m else TODAY
    return max(known, explicit[1]) if explicit else known


def priority_for(name):
    if name == "index.html": return "1.0"
    if name in {"analisi.html", "chi-sono.html"} or name in TOPIC_PAGES: return "0.9"
    if name == "contatti.html": return "0.6"
    if name == "privacy-cookie.html": return "0.3"
    return "0.8"

def rebuild_sitemap():
    entries = []
    seen = set()
    for path in sorted(ROOT.glob("*.html")):
        if path.name in EXCLUDE_FROM_SITEMAP:
            continue
        source = path.read_text(encoding="utf-8", errors="ignore")
        if re.search(r'<meta[^>]+http-equiv=["\']refresh["\']', source, re.I):
            continue
        if re.search(r'<meta\s+name=["\']robots["\'][^>]*content=["\'][^"\']*noindex', source, re.I):
            continue
        url = canonical_for(path, source)
        if url in seen:
            continue
        seen.add(url)
        entries.append((url, lastmod_for(source), priority_for(path.name)))
    entries.sort(key=lambda x: (0 if x[0] == "https://emiralili.it/" else 1, x[0]))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, lastmod, priority in entries:
        lines.append(f'  <url><loc>{escape(url)}</loc><lastmod>{lastmod}</lastmod><changefreq>weekly</changefreq><priority>{priority}</priority></url>')
    lines.append('</urlset>')
    content = '\n'.join(lines) + '\n'
    path = ROOT / 'sitemap.xml'
    old = path.read_text(encoding='utf-8') if path.exists() else ''
    if content != old:
        path.write_text(content, encoding='utf-8')
        return len(entries), True
    return len(entries), False


def apply_editorial_theme():
    """Keep branding and contact links on new and regenerated pages."""
    bar = (ROOT / "scripts" / "site-contact.fragment").read_text(encoding="utf-8").strip()
    stylesheet = '<link rel="stylesheet" href="/site-edition.css?v=1">'
    for path in sorted(ROOT.glob("*.html")):
        source = path.read_bytes().decode("utf-8")
        if "site-contact-bar" in source or (
            re.search(r"""http-equiv=["']refresh""", source, re.I)
            and not re.search(r'<main\b', source, re.I)
        ):
            continue

        def add_class(match):
            attributes = match.group(1)
            css_class = re.search(r"""\bclass=(["'])(.*?)\1""", attributes, re.I)
            if css_class:
                end = css_class.end(2)
                attributes = attributes[:end] + " site-edition" + attributes[end:]
            else:
                attributes += ' class="site-edition"'
            return "<body" + attributes + ">"

        result = re.sub(r"<body\b([^>]*)>", add_class, source, count=1, flags=re.I)
        if result == source:
            continue
        newline = "\r\n" if "\r\n" in source else "\n"
        result = re.sub(r"</head>", lambda _: stylesheet + newline + "</head>", result, count=1, flags=re.I)
        after = r"</header>" if re.search(r"</header>", result, re.I) else r"<body\b[^>]*>"
        result = re.sub(after, lambda match: match.group(0) + newline + bar, result, count=1, flags=re.I)
        path.write_bytes(result.encode("utf-8"))


# Keep the photo layout clean without hiding credits or archival/illustration context.
FIGURE = re.compile(r"<figure\b[^>]*>.*?</figure\s*>", re.I | re.S)
CAPTION = re.compile(r"<figcaption\b[^>]*>(.*?)</figcaption\s*>", re.I | re.S)
CONTEXT = re.compile(
    r"(?:<a\b|©|\b(?:fonte|foto|autore)\s*:|"
    r"\b(?:illustraz\w*|elaboraz\w*|montaggio|ricostruzion\w*|simbolic\w*|generat\w*|"
    r"licenz\w*|attribuzion\w*|copyright|immagine d[’']archivio|copertina|intelligenza artificiale|Wikimedia|"
    r"non (?:è|documenta|rappresenta|raffigura|riproduce))\b)", re.I)
PERSONAL_CONTEXT = {"politica.html", "sociale.html"}
HISTORICAL_PHOTOS = {"macedonia-nato.html", "macedonia-ue.html", "icj-palestina.html"}


def photo_layout(source, filename):
    # Only public content pages, and only still images. Video provenance stays attached.
    main_end = re.search(r"</main\s*>", source, re.I)
    if not main_end:
        return source
    notes = []

    def photo(match):
        fragment = match[0]
        if not re.search(r"<img\b", fragment, re.I) or re.search(r"<(?:video|audio)\b", fragment, re.I):
            return fragment

        def caption(node):
            value = node[1].strip()
            if value and (CONTEXT.search(value) or filename in HISTORICAL_PHOTOS):
                if filename not in PERSONAL_CONTEXT or re.search(r"<a\b|©|licenza", value, re.I):
                    notes.append(value)
            return ""

        return CAPTION.sub(caption, fragment)

    start = re.search(r"<main\b[^>]*>", source, re.I)
    if not start or start.end() > main_end.start():
        return source
    body = FIGURE.sub(photo, source[start.end():main_end.start()])
    if notes:
        heading = "Crediti fotografici" if filename in PERSONAL_CONTEXT else "Crediti e note sulle immagini"
        credits = "".join(f"<p>{line}</p>" for line in dict.fromkeys(notes))
        body += (f'\n<section class="site-photo-notes" aria-label="{heading}">'
                 f'<h2>{heading}</h2>{credits}</section>\n')
    return source[:start.end()] + body + source[main_end.start():]


def move_photo_captions():
    changed = []
    for path in sorted(ROOT.glob("*.html")):
        source = path.read_bytes().decode("utf-8")
        if "<figcaption" not in source.lower():
            continue
        result = photo_layout(source, path.name)
        if result != source:
            path.write_bytes(result.encode("utf-8"))
            changed.append(path.name)
    print(f"Photo layout: updated {len(changed)} public pages")


# Keep search-engine data in sync without changing article layouts or bylines.
SITE = "https://emiralili.it/"
PERSON = SITE + "#person"
ARTICLE_TYPES = {"Article", "NewsArticle", "AnalysisNewsArticle", "BlogPosting", "ScholarlyArticle"}
LD_BLOCK = re.compile(r'<script\b[^>]*\btype=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.I | re.S)
ARCHIVE_LINK = re.compile(r'<a class="archive-entry[^"]*"[^>]*\bhref="/*([a-z0-9-]+\.html)"', re.I)
BOOKS = [
    ("radici-forti", "Radici forti, orizzonti lontani", "radici.webp", "https://www.amazon.it/dp/B0F79KGK48"),
    ("sette-dieci", "7/10: L’inizio della fine del Truman Show", "sette.webp", "https://www.amazon.it/dp/B0GSS6Q7NQ"),
    ("quando-le-macchine-penseranno", "Quando le macchine penseranno", "macchine.webp", "https://www.amazon.it/dp/B0HSCDF78X"),
    ("islam-e-occidente", "Islam e Occidente", "occidente.webp", "https://www.amazon.it/dp/B0HSMB6DH5"),
]
RELATED_PATHS = (
    ("elezioni-israele-2026-eisenkot-netanyahu-governo.html", "voto-arabo-israele-elezioni-2026.html", "primarie-likud-netanyahu-elezioni-israele-2026.html"),
    ("stretto-hormuz-crisi-usa-iran.html", "iran-hormuz-leva-negoziale-permanente.html", "hormuz-carburanti-bollette-italia.html"),
    ("macedonia-ue.html", "macedonia-nato.html", "macedonia-eximbank-ungheria-prestito-inchiesta.html"),
)


def seo_json(document):
    return json.dumps(document, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def seo_nodes(document):
    if isinstance(document, list):
        return [v for v in document if isinstance(v, dict)]
    if isinstance(document, dict):
        return [document] + [v for v in document.get("@graph", []) if isinstance(v, dict)]
    return []


def seo_type(node, types):
    value = node.get("@type", "")
    return bool(types.intersection(value if isinstance(value, list) else [value]))


def breadcrumb(url, title, *, dossier=False):
    trail = [("Home", SITE)]
    if dossier:
        trail.append(("Dossier geopolitici", SITE + "analisi.html"))
    trail.append((title, url))
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "@id": url+"#breadcrumb",
            "itemListElement": [{"@type": "ListItem", "position": i, "name": label, "item": address}
                                for i, (label, address) in enumerate(trail, 1)]}


def marked_schema(source, key, value):
    begin, end = f"<!-- SEO-{key}:START -->", f"<!-- SEO-{key}:END -->"
    block = begin + '<script type="application/ld+json">' + seo_json(value) + '</script>' + end
    return marked_block(source, begin, end, block)


def marked_block(source, begin, end, block):
    old = re.compile(re.escape(begin)+r".*?"+re.escape(end), re.S)
    if old.search(source):
        return old.sub(lambda _: block, source, count=1)
    return re.sub(r'</head\s*>', lambda m:block+m[0], source, count=1, flags=re.I)


def plain_headline(source):
    m = re.search(r'<h1\b[^>]*>(.*?)</h1>', source, re.I | re.S)
    return " ".join(unescape(re.sub(r"<[^>]*>", " ", m[1])).split()) if m else ""


def editorial_schema():
    archive = ROOT / "analisi.html"
    if not archive.is_file():
        return
    routes = set(ARCHIVE_LINK.findall(archive.read_text(encoding="utf-8")))
    resolved = {}
    for filename in sorted(routes):
        path = ROOT / filename
        if not path.is_file():
            print(f"SEO warning: archive entry points to missing dossier: {filename}")
            continue
        source = path.read_text(encoding="utf-8")
        headline = plain_headline(source)
        address = canonical_for(path, source)
        if not headline or address != SITE + filename:
            print(f"SEO warning: invalid dossier title or canonical: {filename}")
            continue
        resolved[filename] = (path, source, headline, address)

    for filename, (path, source, headline, address) in resolved.items():
        authors = set()
        has_article = False

        def update_article(match):
            nonlocal has_article
            try:
                document = json.loads(match[1])
            except (TypeError, ValueError):
                print(f"SEO warning: invalid JSON-LD: {filename}")
                return match[0]
            changed = False
            for node in seo_nodes(document):
                if not seo_type(node, ARTICLE_TYPES):
                    continue
                has_article = True
                authored = node.get("author")
                bylines = authored if isinstance(authored,list) else [authored]
                for person in bylines:
                    if not isinstance(person,dict):
                        continue
                    name = person.get("name", "")
                    if name in {"Emir Alili", "Emir Alili — Presidente MDP"} and seo_type(person, {"Person"}):
                        person.update({"name":"Emir Alili", "@id":PERSON, "url":SITE+"chi-sono.html"})
                        name = "Emir Alili"
                    if name:
                        authors.add(name)
                node.setdefault("headline", headline)
                node.setdefault("inLanguage", "it-IT")
                node.setdefault("mainEntityOfPage", {"@type":"WebPage", "@id":address})
                changed = True
            return match[0].replace(match[1],seo_json(document),1) if changed else match[0]

        updated = LD_BLOCK.sub(update_article,source)
        if not has_article or not authors:
            print(f"SEO warning: missing article schema or verifiable attribution: {filename}")
            continue
        author = escape(", ".join(sorted(authors)), quote=True)
        existing = re.compile(r'<meta\b(?=[^>]*\bname=["\']author["\'])[^>]*>', re.I)
        if existing.search(updated):
            updated = existing.sub(lambda _:f'<meta name="author" content="{author}">', updated, count=1)
        else:
            updated = re.sub(r'</head\s*>', lambda m:f'<meta name="author" content="{author}">'+m[0], updated,count=1,flags=re.I)
        if "BreadcrumbList" not in re.sub(r'<!-- SEO-BREADCRUMB:START -->.*?<!-- SEO-BREADCRUMB:END -->', "", updated, flags=re.S):
            updated = marked_schema(updated, "BREADCRUMB", breadcrumb(address, headline, dossier=True))
        for group in RELATED_PATHS:
            if filename not in group:
                continue
            updated = re.sub(r"<!-- SEO-RELATED:START -->.*?<!-- SEO-RELATED:END -->", "", updated, flags=re.S)
            def add_related(match):
                nav = match[0]
                links = "".join(f'<a href="/{route}">{escape(resolved[route][2])}</a>' for route in group
                                if route != filename and route in resolved and f'href="/{route}"' not in updated
                                and f'href="{route}"' not in updated)
                if links:
                    nav = re.sub(r'</div>\s*</nav>$', lambda m:'<!-- SEO-RELATED:START -->'+links+'<!-- SEO-RELATED:END -->'+m[0], nav)
                return nav
            updated = re.sub(r'<nav class="topic-context"[^>]*>.*?</nav>', add_related, updated, count=1, flags=re.S)
        if updated != source:
            path.write_text(updated,encoding="utf-8")

    labels = {"chi-sono.html":"Biografia", "editoria.html":"Libri di Emir Alili", "geopolitica.html":"Dossier geopolitici", "analisi.html":"Archivio dei dossier"}
    for filename, label in labels.items():
        path = ROOT / filename
        if not path.is_file():
            continue
        source = path.read_text(encoding="utf-8")
        address = SITE + filename
        updated = marked_schema(source,"BREADCRUMB",breadcrumb(address,label))
        if filename=="editoria.html":
            existing_books = []
            book_markup = list(re.finditer(r'(<article class="book"(?: id="[^"]+")?>)(.*?)</article>', updated, re.S))
            for tag in reversed(book_markup):
                match = next((b for b in BOOKS if f'/assets/personale-v1/{b[2]}"' in tag[2]), None)
                if match is None:
                    print("SEO warning: new book not yet matched to bibliographic record")
                    continue
                existing_books.insert(0, match)
                updated = updated[:tag.start()]+f'<article class="book" id="{match[0]}">'+updated[tag.end(1):]
            nodes=[]
            for pos,(anchor,title,cover,product) in enumerate(existing_books,1):
                nodes.append({"@type":"ListItem","position":pos,"item":{
                    "@type":"Book","@id":address+"#"+anchor,"name":title,"url":address+"#"+anchor,
                    "inLanguage":"it-IT","author":{"@type":"Person","@id":PERSON,"name":"Emir Alili","url":SITE+"chi-sono.html"},
                    "image":SITE+"assets/personale-v1/"+cover,"sameAs":product}})
            updated = marked_schema(updated,"BOOKS",{
                "@context":"https://schema.org","@type":"CollectionPage","@id":address+"#catalogo",
                "url":address,"name":label,"inLanguage":"it-IT",
                "mainEntity":{"@type":"ItemList","itemListElement":nodes}})
        if updated != source:
            path.write_text(updated,encoding="utf-8")
    print(f"Editorial SEO: checked {len(resolved)} archived dossier canonicals, authors and breadcrumbs")


def rebuild_news_sitemap(now=None):
    """Emit only canonical NewsArticle records first published in the past 48 hours."""
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("News sitemap clock must have a timezone")
    cutoff = now - timedelta(hours=48)
    sm_ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    news_ns = "http://www.google.com/schemas/sitemap-news/0.9"
    news = lambda name: f"{{{news_ns}}}{name}"
    sm = lambda name: f"{{{sm_ns}}}{name}"
    ET.register_namespace("", sm_ns)
    ET.register_namespace("news", news_ns)
    target = ROOT / "news-sitemap.xml"
    main_sitemap = ET.parse(ROOT / "sitemap.xml")
    public_urls = {tag.text for tag in main_sitemap.findall(f".//{sm('loc')}")}
    archive = (ROOT / "analisi.html").read_text(encoding="utf-8")
    records = []
    for route in sorted(set(ARCHIVE_LINK.findall(archive))):
        path = ROOT / route
        if not path.is_file():
            continue
        address = SITE + route
        if address not in public_urls:
            continue
        source = path.read_text(encoding="utf-8")
        nodes = []
        for match in LD_BLOCK.finditer(source):
            try:
                nodes.extend(seo_nodes(json.loads(match[1])))
            except (TypeError, ValueError):
                continue
        document = next((node for node in nodes if seo_type(node, {"NewsArticle", "AnalysisNewsArticle"})), {})
        date_string = document.get("datePublished", "")
        headline = plain_headline(source)
        if not isinstance(date_string, str) or not headline:
            continue
        try:
            published = datetime.fromisoformat(date_string)
        except ValueError:
            continue
        if published.tzinfo is None:
            published = published.replace(tzinfo=ZoneInfo("Europe/Rome"))
        if not cutoff < published <= now:
            continue
        records.append((published, address, date_string, headline))
    root = ET.Element(sm("urlset"))
    for _, address, date_string, headline in sorted(records, reverse=True)[:1000]:
        item = ET.SubElement(root, sm("url"))
        ET.SubElement(item, sm("loc")).text = address
        detail = ET.SubElement(item, news("news"))
        publisher = ET.SubElement(detail, news("publication"))
        ET.SubElement(publisher, news("name")).text = "Emir Alili"
        ET.SubElement(publisher, news("language")).text = "it"
        ET.SubElement(detail, news("publication_date")).text = date_string
        ET.SubElement(detail, news("title")).text = headline
    ET.indent(root, space="  ")
    content = ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"
    if not target.is_file() or target.read_bytes() != content:
        target.write_bytes(content)
    print(f"News sitemap: {len(records)} current articles")


def main():
    apply_editorial_theme()
    move_photo_captions()
    editorial_schema()
    changed=[]
    for filename,directive in NOINDEX.items():
        if set_noindex(filename,directive): changed.append(filename)
    count, sitemap_changed = rebuild_sitemap()
    print('SEO hygiene: noindex updated:', ', '.join(changed) if changed else 'none')
    print('SEO hygiene: sitemap URLs:', count)
    print('SEO hygiene: sitemap rebuilt:', sitemap_changed)
    rebuild_news_sitemap()

if __name__ == "__main__":
    if sys.argv[1:] == ["--news-only"]:
        rebuild_news_sitemap()
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit("usage: seo_hygiene.py [--news-only]")
