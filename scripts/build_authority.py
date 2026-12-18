#!/usr/bin/env python3
from pathlib import Path
from datetime import date, datetime, timezone
import re, json, html
from urllib.parse import urlparse, unquote, quote

ROOT = Path(__file__).resolve().parents[1]
TODAY = date.today().isoformat()
PERSON_ID = "https://emiralili.it/#person"
AUTHOR = {
    "@type": "Person",
    "@id": PERSON_ID,
    "name": "Emir Alili",
    "url": "https://emiralili.it/chi-sono.html",
    "sameAs": [
        "https://www.linkedin.com/in/emiralili/",
        "https://www.instagram.com/emir_alili/",
        "https://www.facebook.com/emir.alili.81/",
        "https://t.me/emiralili",
    ],
}
TOPICS = {
    "medio-oriente": {
        "name": "Medio Oriente",
        "file": "medio-oriente.html",
        "title": "Medio Oriente — Analisi e dossier di Emir Alili",
        "description": "Dossier di Emir Alili su Iran, Siria, Turchia, Golfo, Yemen, Israele, Palestina e rapporti di forza regionali.",
        "intro": "Un archivio tematico sulle trasformazioni del Medio Oriente: sicurezza, energia, alleanze, conflitti, diplomazia e rapporti di forza.",
        "terms": ["iran","israel","israele","palestin","gaza","siria","turki","turch","saud","yemen","houth","hormuz","qatar","emirati","uae","golfo","golan","hamas","unrwa","giordania","libano","hezbollah","mecca"],
    },
    "palestina-israele": {
        "name": "Palestina e Israele",
        "file": "palestina-israele.html",
        "title": "Palestina e Israele — Dossier di Emir Alili",
        "description": "Analisi e dossier di Emir Alili su Palestina, Israele, Gaza, Cisgiordania, diritto internazionale, sicurezza e occupazione.",
        "intro": "Dossier dedicati a Palestina e Israele, con attenzione a diritto, sicurezza, occupazione, società, diplomazia e strutture di potere.",
        "terms": ["israel","israele","palestin","gaza","cisgiord","west bank","unrwa","idf","netanyahu","hamas","settler","insediament","7 ottobre","710"],
    },
    "sanzioni-lawfare": {
        "name": "Sanzioni e lawfare",
        "file": "sanzioni-lawfare.html",
        "title": "Sanzioni e lawfare — Analisi di Emir Alili",
        "description": "Dossier di Emir Alili su OFAC, sanzioni secondarie, liste nere, banche, diritto internazionale e strumenti giuridico-finanziari di potere.",
        "intro": "Un percorso sui dispositivi giuridici, finanziari e amministrativi usati come strumenti di pressione internazionale.",
        "terms": ["sanzion","ofac","lawfare","lista nera","blacklist","fincen","section 311","dollaro","banca","bank","icj","cpi","corte","interpol","terroris","patriot act","swift"],
    },
    "energia-rotte": {
        "name": "Energia, Hormuz e rotte",
        "file": "energia-rotte.html",
        "title": "Energia, Hormuz e rotte — Dossier di Emir Alili",
        "description": "Analisi di Emir Alili su petrolio, gas, Stretto di Hormuz, Bab el-Mandeb, Suez, shipping, raffinerie e sicurezza delle rotte.",
        "intro": "Energia e geografia come strumenti di potere: petrolio, gas, stretti, porti, shipping e corridoi logistici.",
        "terms": ["petrol","gas","energia","hormuz","bab el-mandeb","suez","shipping","petrolier","lng","carburant","raffiner","rotta","corridoio","porto","stretto","diesel","pipeline"],
    },
    "russia-cina-nato": {
        "name": "Russia, Cina e NATO",
        "file": "russia-cina-nato.html",
        "title": "Russia, Cina e NATO — Analisi di Emir Alili",
        "description": "Dossier di Emir Alili su Russia, Cina, NATO, Ucraina, Stati Uniti, riarmo, tecnologia e trasformazione dell'ordine internazionale.",
        "intro": "Analisi dei rapporti di forza tra Russia, Cina, NATO, Stati Uniti ed Europa, dalle guerre alla tecnologia strategica.",
        "terms": ["russia","mosca","ucrain","cina","pechino","nato","pentagono","stati uniti","brics","riarmo","drone","semicondutt","chip","artico","corea del nord","pyongyang"],
    },
    "balcani-macedonia": {
        "name": "Balcani e Macedonia",
        "file": "balcani-macedonia.html",
        "title": "Balcani e Macedonia — Dossier di Emir Alili",
        "description": "Analisi di Emir Alili su Macedonia del Nord, Serbia, Kosovo, Bosnia, Albania, Balcani, diaspora e rapporti regionali.",
        "intro": "Un archivio dedicato ai Balcani e alla Macedonia del Nord: finanza, sicurezza, identità, integrazione europea e rapporti regionali.",
        "terms": ["macedonia","skopje","serbia","serbo","kosovo","bosnia","balcan","albania","bulgaria","grecia","mavrovo","ungheria","eximbank","mladic"],
    },
}
EXCLUDE = {"index.html","analisi.html","chi-sono.html","contatti.html","libri-media.html","metodo.html","impegno.html","cosa-faccio.html","news.html","privacy-cookie.html","admin.html","article.html"}

def extract(pattern, s, flags=re.I|re.S):
    m = re.search(pattern, s, flags)
    return html.unescape(m.group(1).strip()) if m else ""

ARTICLE_TYPES = {"Article", "NewsArticle", "ScholarlyArticle", "BlogPosting", "AnalysisNewsArticle"}

def archive_article(s):
    for match in re.finditer(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', s, re.I | re.S):
        try:
            data = json.loads(match[1])
        except (ValueError, TypeError):
            continue
        nodes = [data] + data.get("@graph", []) if isinstance(data, dict) else data if isinstance(data, list) else []
        for node in nodes:
            if not isinstance(node, dict):
                continue
            kind = node.get("@type", "")
            if ARTICLE_TYPES.intersection(kind if isinstance(kind, list) else [kind]):
                return node
    return {}


def article_meta(path, archived=False):
    s = path.read_text(encoding="utf-8")
    legacy = 'class="report-body"' in s and 'class="report"' in s
    data = archive_article(s) if archived or legacy else {}
    if not legacy and not (archived and data):
        return None
    title = extract(r'<h1[^>]*>(.*?)</h1>', s)
    title = re.sub(r"<[^>]+>", " ", title).strip() or data.get("headline", "")
    kicker = extract(r'<p class="kicker"[^>]*>(.*?)</p>', s)
    desc = extract(r'<meta name="description" content="([^"]*)"', s)
    canonical = extract(r'<link rel="canonical" href="([^"]+)"', s) or f"https://emiralili.it/{path.name}"
    image = extract(r'<meta property="og:image" content="([^"]+)"', s)
    published = extract(r'<meta property="article:published_time" content="([^"]+)"', s)
    modified = extract(r'<meta property="article:modified_time" content="([^"]+)"', s)
    published = published or data.get("datePublished", "") or ""
    modified = modified or data.get("dateModified", "") or ""
    combined = " ".join([path.stem, title, kicker, desc]).lower()
    topic_keys=[]
    for key,cfg in TOPICS.items():
        if any(term in combined for term in cfg["terms"]):
            topic_keys.append(key)
    return {"path": path, "html": s, "title": title, "kicker": kicker, "desc": desc, "canonical": canonical, "image": image, "published": published, "modified": modified, "topics": topic_keys, "legacy": legacy}

def topic_box(keys):
    if not keys:
        return ""
    links = "".join(f'<a href="/{TOPICS[k]["file"]}">{html.escape(TOPICS[k]["name"])}</a>' for k in keys[:3])
    return '<nav class="topic-context" aria-label="Percorsi tematici"><span>Percorsi tematici</span><div>'+links+'</div></nav>'

AUTHOR_BOX = '''<aside class="author-entity-box" aria-label="Informazioni sull'autore">
<img src="/assets/img/Emir primo piano.jpg" alt="Emir Alili, autore e analista geopolitico" width="640" height="640" loading="lazy">
<div><p class="author-kicker">Autore</p><h2>Emir Alili</h2>
<p>Autore e analista geopolitico. Su emiralili.it pubblica dossier documentati su rapporti di forza, Medio Oriente, sanzioni, energia, sicurezza internazionale e Balcani.</p>
<div class="author-links"><a href="/chi-sono.html">Profilo autore</a><a href="/chi-sono.html#libri">Libri e media</a><a href="/contatti.html">Canali ufficiali</a></div></div>
</aside>'''

def normalize_jsonld(s, topics):
    def repl(m):
        raw=m.group(1)
        try:
            data=json.loads(raw)
        except Exception:
            return m.group(0)
        targets=[]
        if isinstance(data, dict) and data.get("@type")=="NewsArticle":
            targets=[data]
        elif isinstance(data, dict) and isinstance(data.get("@graph"), list):
            targets=[x for x in data["@graph"] if isinstance(x,dict) and x.get("@type")=="NewsArticle"]
        if not targets:
            return m.group(0)
        for obj in targets:
            current_author = obj.get("author")
            if isinstance(current_author, dict) and current_author.get("@type") == "Person" and current_author.get("name") == "Emir Alili":
                obj["author"] = dict(current_author) | AUTHOR
            pub=obj.get("publisher")
            if not isinstance(pub,dict):
                pub={}
            pub.update({"@type":"Organization","name":"Emir Alili","url":"https://emiralili.it/","logo":{"@type":"ImageObject","url":"https://emiralili.it/assets/brand/emir-alili-logo.png","width":512,"height":512}})
            obj["publisher"]=pub
            if topics:
                obj["about"]=[{"@type":"Thing","name":TOPICS[k]["name"],"url":"https://emiralili.it/"+TOPICS[k]["file"]} for k in topics[:3]]
        return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False,separators=(",",":"))+'</script>'
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', repl, s, flags=re.S|re.I)

def enhance_article(item):
    s=item["html"]
    s=normalize_jsonld(s,item["topics"])
    authored = archive_article(s).get("author")
    personal_byline = isinstance(authored, dict) and authored.get("@type") == "Person" and authored.get("name") in {"Emir Alili", "Emir Alili — Presidente MDP"}
    if 'href="/authority.css' not in s and 'href="authority.css' not in s:
        s=s.replace('</head>','<link rel="stylesheet" href="/authority.css?v=1"></head>',1)
    s=re.sub(r'<nav class="topic-context".*?</nav>','',s,flags=re.S)
    if personal_byline:
        s=re.sub(r'<aside class="author-entity-box".*?</aside>','',s,flags=re.S)
    s=s.replace('</article>',topic_box(item["topics"])+(AUTHOR_BOX if personal_byline else "")+'</article>',1)
    if 'src="/menu.js' not in s and 'src="menu.js' not in s:
        s=s.replace('</body>','<script src="/menu.js?v=2"></script></body>',1)
    item["path"].write_text(s,encoding="utf-8")

def card(a):
    tag=html.escape(a["kicker"] or "Dossier")
    title=html.escape(a["title"])
    desc=html.escape((a["desc"] or "")[:240])
    href=html.escape(a["path"].name)
    time=(a["published"] or a["modified"] or "")[:10]
    img=(f'<img src="{html.escape(a["image"])}" alt="" loading="lazy" decoding="async">' if a["image"] else '<img src="/assets/img/home-atlante-720.jpg" alt="" width="90" height="60" loading="lazy" decoding="async">')
    return f'<a class="geo-card authority-card" href="/{href}">{img}<span>{tag}</span><time datetime="{time}">{time}</time><h3>{title}</h3><p>{desc}</p><b>Leggi il dossier →</b></a>'

def pillar_page(key, articles):
    cfg=TOPICS[key]
    ordered=sorted(articles,key=lambda a:a["published"] or a["modified"] or "",reverse=True)
    cards="\n".join(card(a) for a in ordered)
    itemlist=[{"@type":"ListItem","position":i+1,"url":a["canonical"],"name":a["title"]} for i,a in enumerate(ordered)]
    data={"@context":"https://schema.org","@type":"CollectionPage","@id":f'https://emiralili.it/{cfg["file"]}#page',"url":f'https://emiralili.it/{cfg["file"]}',"name":cfg["name"],"description":cfg["description"],"inLanguage":"it-IT","author":AUTHOR,"about":{"@type":"Thing","name":cfg["name"]},"mainEntity":{"@type":"ItemList","itemListElement":itemlist}}
    return f'''<!doctype html><html lang="it"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(cfg["title"])}</title><meta name="description" content="{html.escape(cfg["description"])}">
<meta name="author" content="Emir Alili"><meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="https://emiralili.it/{cfg["file"]}"><meta property="og:type" content="website"><meta property="og:site_name" content="Emir Alili"><meta property="og:title" content="{html.escape(cfg["title"])}"><meta property="og:description" content="{html.escape(cfg["description"])}"><meta property="og:url" content="https://emiralili.it/{cfg["file"]}">
<link rel="icon" href="/favicon.ico"><link rel="manifest" href="/manifest.json"><link rel="stylesheet" href="/editorial.css?v=5"><link rel="stylesheet" href="/authority.css?v=1"><link rel="stylesheet" href="/assets/personale-v1/percorsi-editoriali.css?v=1">
<script type="application/ld+json">{json.dumps(data,ensure_ascii=False,separators=(",",":"))}</script></head><body class="hub-page authority-hub geo-percorso">
<header><a class="logo" href="/"><span>EA</span><b>Emir Alili</b></a><nav><a href="/">Home</a><a href="/geopolitica.html">Geopolitica</a><a href="/chi-sono.html">Chi sono</a><a href="/contatti.html">Contatti</a></nav><button class="menu" aria-label="Apri menu" aria-expanded="false"><i></i><i></i></button></header>
<div class="mobile-nav"><a href="/">Home</a><a href="/geopolitica.html">Geopolitica</a><a href="/chi-sono.html">Chi sono</a><a href="/contatti.html">Contatti</a></div>
<main><section class="geo-percorso-hero"><div class="geo-percorso-shell"><p class="kicker">Percorso tematico · Emir Alili</p><h1>{html.escape(cfg["name"])}</h1><p>{html.escape(cfg["intro"])}</p><div class="geo-percorso-links"><a href="/geopolitica.html#cerca-dossier">← Torna all’archivio completo</a><a href="/chi-sono.html">A cura di Emir Alili — profilo autore ↗</a></div></div></section>
<section class="geo-percorso-library"><div class="geo-percorso-shell"><p class="section-tag">Dossier collegati</p><h2>{len(ordered)} analisi nel percorso</h2><div class="geo-grid authority-grid">{cards}</div></div></section>{AUTHOR_BOX}</main>
<footer><p>© 2026 Emir Alili</p><a href="/geopolitica.html#cerca-dossier">Tutti i dossier ↑</a></footer><script src="/menu.js?v=2"></script></body></html>'''

ARCHIVE_COVER_OVERRIDES = {
    "elezioni-israele-2026-eisenkot-netanyahu-governo.html": "/assets/personale-v1/israele.webp",
    "primarie-likud-netanyahu-elezioni-israele-2026.html": "/assets/social/likud-primarie-instagram.jpg",
}
ARCHIVE_COVER_DEFAULT = "/assets/img/home-atlante-720.jpg"

def fill_archive_covers(markup):
    """Keep the original archive metadata and add a local cover to every card."""
    archive = re.search(r'<section class="archive-list" id="archive-results">(.*?)</section>', markup, re.S)
    if not archive:
        return markup
    card = re.compile(r'<a class="archive-entry[^"]*"[^>]*\bhref="([^"]+)"[^>]*>.*?</a>', re.S)
    def local_asset(value):
        u = urlparse(html.unescape(value))
        if u.netloc not in {"", "emiralili.it", "www.emiralili.it"}:
            return ""
        p = unquote(u.path).lstrip("/")
        if not p.startswith("assets/") or ".." in p.split("/") or not (ROOT / p).is_file():
            return ""
        return "/" + quote(p, safe="/")
    def update(match):
        page = urlparse(match[1]).path.lstrip("/")
        snippet = re.sub(r'class="archive-entry[^"]*"', 'class="archive-entry has-cover"', match[0], count=1)
        old_cover = re.search(r'<figure class="entry-cover[^"]*".*?</figure>', snippet, re.S)
        existing = extract(r'<img\b[^>]*\bsrc="([^"]+)"', old_cover[0]) if old_cover else ""
        cover = (local_asset(existing) if existing != ARCHIVE_COVER_DEFAULT else "") or local_asset(ARCHIVE_COVER_OVERRIDES.get(page, ""))
        if not cover and page.endswith(".html") and "/" not in page and (ROOT / page).is_file():
            dossier = (ROOT / page).read_text(encoding="utf-8").split("</head>", 1)[0]
            tag = re.search(r'<meta\b[^>]*\bproperty="og:image"[^>]*>', dossier, re.I)
            cover = local_asset(extract(r'\bcontent="([^"]+)"', tag[0])) if tag else ""
        cover = cover or ARCHIVE_COVER_DEFAULT
        cls = "entry-cover entry-cover-generic" if cover == ARCHIVE_COVER_DEFAULT else "entry-cover"
        figure = f'<figure class="{cls}"><img src="{html.escape(cover, quote=True)}" alt="" loading="lazy" decoding="async" width="320" height="220"></figure>'
        if old_cover:
            return snippet[:old_cover.start()] + figure + snippet[old_cover.end():]
        start = snippet.index(">") + 1
        return snippet[:start] + figure + snippet[start:]
    result = card.sub(update, archive[1])
    return markup[:archive.start(1)] + result + markup[archive.end(1):]

def update_analisi():
    p=ROOT/"analisi.html"
    if not p.exists(): return
    s=p.read_text(encoding="utf-8")
    block='''<!-- TOPIC-HUBS:START --><section class="topic-hub-strip" aria-labelledby="topic-hubs-title"><div><p class="section-tag">Percorsi tematici</p><h2 id="topic-hubs-title">Segui un tema.</h2><p>Sei archivi ragionati collegano i dossier per area e aiutano a seguire nel tempo gli stessi rapporti di forza.</p></div><nav aria-label="Percorsi tematici principali">''' + ''.join(f'<a href="/{cfg["file"]}"><strong>{html.escape(cfg["name"])}</strong><span>Apri il percorso →</span></a>' for cfg in TOPICS.values()) + '''</nav></section><!-- TOPIC-HUBS:END -->'''
    if '<!-- TOPIC-HUBS:START -->' in s:
        s=re.sub(r'<!-- TOPIC-HUBS:START -->.*?<!-- TOPIC-HUBS:END -->',block,s,flags=re.S)
    else:
        s=s.replace('<section class="archive-browser"',block+'<section class="archive-browser"',1)
    if 'href="/authority.css' not in s:
        s=s.replace('</head>','<link rel="stylesheet" href="/authority.css?v=1"></head>',1)
    if 'src="/menu.js' not in s and 'src="menu.js' not in s:
        s=s.replace('</body>','<script src="/menu.js?v=2"></script></body>',1)
    p.write_text(fill_archive_covers(s),encoding="utf-8")

ARCHIVE_ENTRIES = re.compile(r'<a class="archive-entry[^"]*"[^>]*\bhref="([^"]+)"[^>]*>(.*?)</a>', re.S)


def archive_candidates(archive):
    candidates = []
    seen = set()
    for entry in ARCHIVE_ENTRIES.finditer(archive):
        route = entry[1].lstrip("/")
        stamp = re.search(r'<time datetime="([^"]+)">([^<]+)</time>', entry[2])
        title = extract(r'<h2>(.*?)</h2>', entry[2])
        image = extract(r'<img\b[^>]*\bsrc="([^"]+)"', entry[2]) or ARCHIVE_COVER_DEFAULT
        if not re.fullmatch(r"[a-z0-9-]+\.html", route) or route in seen or not (ROOT / route).is_file() or not (stamp and title):
            continue
        try:
            when = datetime.fromisoformat(stamp[1])
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        seen.add(route)
        if not image.startswith("/assets/") or not (ROOT / unquote(image).lstrip("/")).is_file():
            image = ARCHIVE_COVER_DEFAULT
        candidates.append((when, route, stamp[1], html.unescape(stamp[2].split(" · ")[0]), title, image))
    return sorted(candidates, reverse=True)


def fill_home_vetrina(markup, archive):
    """Refresh the five homepage slots from the published archive."""
    track = re.search(r'<div class="vetrina-track">(.*?</article>)</div>', markup, re.S)
    if not track:
        return markup
    template = re.search(r'<article class="vetrina-slide.*?</article>', track[1], re.S)
    if not template:
        return markup
    candidates = archive_candidates(archive)
    if len(candidates) < 5:
        return markup
    slides = []
    for i, (_, route, iso, date_label, title, image) in enumerate(candidates[:5]):
        opening = '<article class="vetrina-slide is-visible">' if i == 0 else '<article class="vetrina-slide" inert aria-hidden="true">'
        slide = re.sub(r'<article[^>]*>', opening, template[0], count=1)
        slide = re.sub(r'(<a class="vetrina-card" href=")[^"]+', lambda m:m[1]+"/"+route, slide, count=1)
        slide = re.sub(r'<time class="vetrina-meta".*?</time>', lambda _:f'<time class="vetrina-meta" datetime="{html.escape(iso)}">{html.escape(date_label)}</time>', slide, count=1, flags=re.S)
        slide = re.sub(r'<h2>.*?</h2>', lambda _:f'<h2>{html.escape(title)}</h2>', slide, count=1, flags=re.S)
        thumb = "assets/seo-thumbs/" + Path(route).stem + ".webp"
        if (ROOT / thumb).is_file():
            image = "/" + thumb
        slide = re.sub(r'(<img\b[^>]*?\ssrc=")[^"]+', lambda m:m[1]+html.escape(image,quote=True), slide, count=1)
        slide = re.sub(r' fetchpriority="[^"]+"', "", slide)
        slide = slide.replace("<img ", '<img fetchpriority="' + ("high" if i == 0 else "low") + '" ', 1)
        slides.append(slide)
    return markup[:track.start(1)] + "".join(slides) + markup[track.end(1):]

def update_home_vetrina():
    home, archive = ROOT / "index.html", ROOT / "analisi.html"
    if home.is_file() and archive.is_file():
        source = home.read_text(encoding="utf-8")
        updated = fill_home_vetrina(source, archive.read_text(encoding="utf-8"))
        if source != updated:
            home.write_text(updated, encoding="utf-8")

def update_geo_latest():
    """Publish real links to the three newest dossiers even without JavaScript."""
    geo, archive = ROOT / "geopolitica.html", ROOT / "analisi.html"
    if not (geo.is_file() and archive.is_file()):
        return
    archive_html = archive.read_text(encoding="utf-8")
    # Keep the most recent record if the archive contains duplicate article links.
    unique = {}
    for entry in ARCHIVE_ENTRIES.finditer(archive_html):
        route = entry[1].lstrip("/")
        stamp = extract(r'<time datetime="([^"]+)"', entry[2])
        try:
            when = datetime.fromisoformat(stamp)
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        if route not in unique or when > unique[route][0]:
            unique[route] = (when, entry[0])
    archive_html = "\n".join(record for _, record in unique.values())
    candidates = archive_candidates(archive_html)
    if len(candidates) < 3:
        return
    markup = geo.read_text(encoding="utf-8")
    shelf = re.search(r'<div class="geo-cards" id="geo-latest-cards">(.*?</article>)\s*</div>', markup, re.S)
    if not shelf:
        return
    months = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
    cards = []
    for _, route, iso, _, title, image in candidates[:3]:
        day = date.fromisoformat(iso[:10])
        label = f"{day.day} {months[day.month - 1]} {day.year}"
        cards.append(f'<article class="geo-card"><a href="/{route}"><img src="{html.escape(image,quote=True)}" alt="" width="360" height="210" loading="lazy" decoding="async"><div><time datetime="{html.escape(iso,quote=True)}">{label}</time><h3>{html.escape(title)}</h3><span class="geo-card-link" aria-hidden="true">Leggi il dossier →</span></div></a></article>')
    updated = markup[:shelf.start(1)] + "\n  " + "\n  ".join(cards) + markup[shelf.end(1):]
    # Keep the unified archive crawlable and current using the same entries as the homepage.
    # The legacy URL retains the source rows for publication tools, but redirects readers.
    grid = re.search(r'(<ol class="geo-results" id="geo-results">).*?(</ol>)', updated, re.S)
    if grid:
        metadata = {}
        for match in ARCHIVE_ENTRIES.finditer(archive_html):
            route = match[1].lstrip("/")
            head = match[0].split(">", 1)[0]
            term = extract(r'\bdata-search="([^"]*)"', head)
            section = extract(r'\bdata-area="([^"]*)"', head)
            excerpt = extract(r'<div class="entry-copy">.*?<p>(.*?)</p>', match[2])
            excerpt = re.sub(r"<[^>]+>", "", excerpt)
            metadata.setdefault(route, (section, " ".join((term, excerpt)).strip()))
        tiles = []
        for _, route, iso, _, title, image in candidates:
            section, keywords = metadata.get(route, ("", ""))
            e = html.escape
            tiles.append(
                f'<li data-area="{e(section,quote=True)}" data-search="{e(keywords,quote=True)}" data-published="{e(iso,quote=True)}">'
                f'<a href="/{route}"><img src="{e(image,quote=True)}" width="104" height="70" alt="" loading="lazy" decoding="async">'
                f'<span>{e(title)}</span></a></li>'
            )
        updated = updated[:grid.end(1)] + "\n" + "\n".join(tiles) + "\n" + updated[grid.start(2):]
    if updated != markup:
        geo.write_text(updated, encoding="utf-8")


def update_sitemap():
    p=ROOT/"sitemap.xml"
    if not p.exists(): return
    s=p.read_text(encoding="utf-8")
    for cfg in TOPICS.values():
        loc=f'https://emiralili.it/{cfg["file"]}'
        if loc not in s:
            row=f'  <url><loc>{loc}</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>0.9</priority></url>\n'
            s=s.replace('</urlset>',row+'</urlset>')
    p.write_text(s,encoding="utf-8")

def main():
    articles=[]
    archive_path = ROOT / "analisi.html"
    archive = archive_path.read_text(encoding="utf-8") if archive_path.is_file() else ""
    archived_routes = {entry[1].lstrip("/") for entry in ARCHIVE_ENTRIES.finditer(archive)}
    for p in ROOT.glob("*.html"):
        if p.name in EXCLUDE: continue
        item=article_meta(p, p.name in archived_routes)
        if item: articles.append(item)
    for a in articles:
        if a["legacy"]:
            enhance_article(a)
    for key,cfg in TOPICS.items():
        (ROOT/cfg["file"]).write_text(pillar_page(key,[a for a in articles if key in a["topics"]]),encoding="utf-8")
    update_analisi(); update_home_vetrina(); update_geo_latest(); update_sitemap()
    print(f"Catalogued {len(articles)} dossier pages; preserved custom layouts")
    for key,cfg in TOPICS.items(): print(cfg["name"],sum(key in a["topics"] for a in articles))

if __name__=="__main__": main()
