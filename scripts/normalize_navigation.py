#!/usr/bin/env python3
"""Build a single accessible navigation header for every public root page.
The generated HTML is static, including links, so it remains crawlable."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
EXCLUDE = {"admin.html", "article.html", "blog.html", "preventivi.html",
           "share.html","libri-media.html","metodo.html","press.html","cosa-faccio.html","impegno.html"}
LINKS = [
    ("Home", "/"), ("Chi sono", "/chi-sono.html"),
    ("Imprenditoria", "/imprenditoria.html"), ("Politica", "/politica.html"),
    ("Libri", "/editoria.html"), ("Geopolitica", "/geopolitica.html"),
    ("Sociale", "/sociale.html"),
    ("Contatti", "/contatti.html"),
]
HEADER_RE = re.compile(r'<header\b[^>]*>.*?</header>', re.I | re.S)
MOBILE_RE = re.compile(r'<div\b(?=[^>]*\bclass=["\'][^"\']*\bmobile-nav\b[^"\']*["\'])[^>]*>.*?</div>', re.I | re.S)
STYLE_RE = re.compile(r'<style id="ea-unified-nav-css">.*?</style>',re.S)
SCRIPT_RE = re.compile(r'<script id="ea-unified-nav-js">.*?</script>',re.S)
CSS = """<style id="ea-unified-nav-css">
body>header.ea-site-header{box-sizing:border-box!important;position:relative!important;top:0!important;left:0!important;right:0!important;z-index:3000!important;display:block!important;width:100%!important;height:auto!important;min-height:0!important;padding:0!important;margin:0!important;background:#183d5a!important;color:#fffaf0!important;border:0!important;border-bottom:1px solid #ffffff36!important;backdrop-filter:none!important}
.ea-site-header .ea-menu-inner{box-sizing:border-box;display:flex;align-items:center;justify-content:space-between;gap:12px;width:min(90%,1152px);min-height:66px;margin:auto;padding:8px 0;position:relative}
.ea-site-header .ea-home-link{display:inline-flex!important;align-items:center;gap:10px;color:#fffaf0!important;text-decoration:none!important;min-height:44px;font:700 19px/1.1 Georgia,serif!important;letter-spacing:0!important;text-transform:none!important;white-space:nowrap}
.ea-site-header .ea-home-link svg{box-sizing:border-box;width:36px;height:36px;padding:7px;border:1px solid #ffffff70;border-radius:8px;flex:none}
.ea-site-header .ea-menu-toggle{box-sizing:border-box!important;display:flex!important;align-items:center;justify-content:center;gap:9px;width:auto!important;min-height:44px;padding:0 13px!important;border:1px solid #ffffff70!important;border-radius:999px;background:#ffffff0a!important;color:#fffaf0!important;font:700 14px/1.2 system-ui,sans-serif!important;cursor:pointer;margin:0!important;letter-spacing:0!important;text-transform:none!important}
.ea-site-header .ea-menu-toggle svg{width:18px;height:18px;flex:none}
.ea-site-header .ea-menu-toggle .ea-chevron{width:13px;height:13px}
.ea-site-header .ea-menu-toggle[aria-expanded=true] .ea-chevron{transform:rotate(180deg)}
.ea-site-header nav.ea-menu-panel{box-sizing:border-box!important;display:none!important;position:absolute!important;inset:auto 0 auto auto!important;top:calc(100% + 6px)!important;width:min(310px,calc(100vw - 32px))!important;max-height:calc(100vh - 86px);max-height:calc(100dvh - 86px);overflow:auto;overscroll-behavior:contain;padding:8px!important;margin:0!important;gap:2px!important;flex-direction:column!important;align-items:stretch!important;background:#183d5a!important;color:#fffaf0!important;border:1px solid #ffffff60!important;border-radius:14px;box-shadow:0 14px 40px #0005!important;z-index:3001;font:600 15px/1.25 system-ui,sans-serif!important;letter-spacing:0!important;text-transform:none!important}
.ea-site-header nav.ea-menu-panel.open{display:flex!important}
.ea-site-header nav.ea-menu-panel a{box-sizing:border-box!important;display:flex!important;align-items:center;min-height:44px;padding:9px 13px!important;border:0!important;border-radius:8px;color:#fffaf0!important;background:transparent;font:inherit!important;text-decoration:none!important;white-space:normal!important;margin:0!important;gap:8px}
.ea-site-header nav.ea-menu-panel a:hover,.ea-site-header nav.ea-menu-panel a[aria-current=page]{background:#ffffff20!important}
.ea-site-header nav.ea-menu-panel a[aria-current=page]::after{content:"✓";margin-inline-start:auto}
.ea-site-header :is(a,button):focus-visible{outline:2px solid #fffaf0!important;outline-offset:2px}
body:has(.ea-menu-panel.open) .site-contact-bar{visibility:hidden}
@media(max-width:980px){body>header.ea-site-header{position:sticky!important;top:0!important}}
@media(max-width:700px){.ea-site-header .ea-menu-inner{width:calc(100% - 32px);min-height:60px;padding:6px 0}}
</style>"""
JS = """<script id="ea-unified-nav-js">
(()=>{const header=document.querySelector('.ea-site-header');if(!header)return;
const button=header.querySelector('.ea-menu-toggle'),nav=header.querySelector('.ea-menu-panel');
if(!button||!nav)return;
const close=(focus=false)=>{nav.classList.remove('open');button.setAttribute('aria-expanded','false');if(focus)button.focus({preventScroll:true})};
if(!document.body.classList.contains('home-editoriale')){
button.addEventListener('click',()=>{const open=nav.classList.toggle('open');button.setAttribute('aria-expanded',String(open))});
document.addEventListener('click',e=>{if(!header.contains(e.target))close()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open'))close(true)});
nav.addEventListener('click',e=>{if(e.target.closest('a'))close()});
}
window.addEventListener('pageshow',()=>close());
})();
</script>"""
NOSCRIPT = '<noscript id="ea-unified-nav-noscript"><style>.ea-site-header .ea-menu-toggle{display:none!important}.ea-site-header nav.ea-menu-panel{display:flex!important;position:static!important;max-height:none;width:100%!important}.ea-site-header .ea-menu-inner{flex-wrap:wrap}</style></noscript>'
NOSCRIPT_RE=re.compile(r'<noscript id="ea-unified-nav-noscript">.*?</noscript>',re.S)

def header_html(path, source):
    name=path.name
    active="/" if name=="index.html" else "/"+name
    if active not in {url for _,url in LINKS}:
        active="/geopolitica.html" if ('class="report' in source or 'class="topic' in source or 'class="hub' in source) else None
    links="".join(f'<a href="{url}"'+(' aria-current="page"' if url==active else '')+f'>{label}</a>' for label,url in LINKS)
    return ('<header class="ea-site-header"><div class="ea-menu-inner">'
      '<a class="ea-home-link" href="/" aria-label="Emir Alili, Home"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10.5 12 3l9 7.5M5 9v11a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9M10 21v-6h4v6"/></svg>Emir Alili</a>'
      '<button class="menu ea-menu-toggle" type="button" aria-expanded="false" aria-controls="nav"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>Menu<svg class="ea-chevron" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 6 4 4 4-4"/></svg></button>'
      '<nav id="nav" class="ea-menu-panel" aria-label="Navigazione principale">'+links+'</nav></div></header>')

def transform(path, source):
    # Do not place public navigation on redirects or standalone application pages.
    if not HEADER_RE.search(source): return source
    source=HEADER_RE.sub(lambda _:header_html(path,source), source,count=1)
    source=MOBILE_RE.sub("",source,count=1)
    source=STYLE_RE.sub("",source)
    source=NOSCRIPT_RE.sub("",source)
    source=SCRIPT_RE.sub("",source)
    source=re.sub(r'</head>',lambda _:CSS+NOSCRIPT+'</head>',source,count=1,flags=re.I)
    source=re.sub(r'</body>',lambda _:JS+'</body>',source,count=1,flags=re.I)
    ritmo = '<script defer src="/assets/personale-v1/ritmo.js?v=20261219"></script>'
    if ritmo not in source:
        source=re.sub(r'</head>',lambda _:ritmo+'</head>',source,count=1,flags=re.I)
    return source

def main():
    pages=[p for p in sorted(ROOT.glob('*.html')) if p.name not in EXCLUDE]
    changed=checked=0
    for p in pages:
        original=p.read_text(encoding="utf-8")
        result=transform(p,original)
        if HEADER_RE.search(original):
            checked+=1
            header=HEADER_RE.search(result).group(0)
            assert all(f'href="{url}"' in header for _,url in LINKS), p.name
            assert transform(p,result)==result, f"Non-idempotent navigation: {p.name}"
            assert result.count('id="ea-unified-nav-css"')==1 and result.count('id="ea-unified-nav-js"')==1, p.name
        if result!=original:
            p.write_text(result,encoding="utf-8")
            changed+=1
    print(f"Unified navigation: {checked} public pages verified; {changed} updated.")

if __name__=="__main__": main()
