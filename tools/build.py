#!/usr/bin/env python3
"""Turn the Claude Design pages into a static EN/KA/RU site for Vercel."""
import academy
import re, shutil, json, importlib.util, sys
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Comment

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'design'
ASSETS = ROOT / 'design'
OUT = ROOT / 'site'
TOOLS = ROOT / 'tools'
SITE = 'https://ensageorgia.com'

spec = importlib.util.spec_from_file_location('i18n', str(Path(__file__).resolve().parent / 'i18n.py'))
i18n = importlib.util.module_from_spec(spec); spec.loader.exec_module(i18n)
T, KEEP, META = i18n.T, i18n.KEEP, i18n.META
LANGS = ['en', 'ka', 'ru']
IDX = {'ru': 0, 'ka': 1}

BLOBS = {
    '96845318a9b5368989bff9563c3913f9': '/assets/ensa.css',
    'aeec5b31645b8091010ac43528e6e0c1': '/assets/ensa-black.svg',
    'c45aaed024b3c5c4b614e4be9d6ee063': '/assets/ensa-white.svg',
    'dce932dbbfe582e63f4baf25ba0fff45': '/assets/merab.jpg',
    '5ad5dc26a900f7f995bf999d2dda92a3': '/assets/turboden.png',
    'ef3e670285b5495d7a3b518dcf85739c': '/assets/enogia.png',
}

def prefix(lang): return '' if lang == 'en' else f'/{lang}'
def home(lang): return prefix(lang) + '/'
def assess(lang): return prefix(lang) + '/assess/'

missing = set()

def tr(text, lang):
    if lang == 'en': return text
    norm = ' '.join(text.split())
    if not norm or not re.search('[A-Za-z]', norm) or norm in KEEP: return text
    if norm not in T:
        missing.add(norm); return text
    lead = text[:len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    return lead + T[norm][IDX[lang]] + trail

def translate(soup, lang):
    for el in list(soup.descendants):
        if isinstance(el, Comment):
            el.extract(); continue
        if isinstance(el, NavigableString):
            if el.parent and el.parent.name in ('script', 'style'): continue
            new = tr(str(el), lang)
            if new != str(el): el.replace_with(new)
        elif el.name:
            for a in ('alt', 'aria-label', 'placeholder', 'title'):
                if el.get(a): el[a] = tr(el[a], lang)

def body_of(name):
    raw = (SRC / name).read_text()
    for k, v in BLOBS.items(): raw = raw.replace('/_blob/' + k, v)
    s = BeautifulSoup(raw, 'html.parser')
    xdc = s.find('x-dc')
    xdc.find('helmet').decompose()
    return xdc.decode_contents()

LANG_LABEL = {'en': ('EN', 'English'), 'ka': ('ქარ', 'ქართული'), 'ru': ('RU', 'Русский')}

def fix_links(html, lang, page):
    html = html.replace('href="Assess.dc.html"', f'href="{assess(lang)}"')
    html = html.replace('href="Main.dc.html"', f'href="{home(lang)}"')
    if page != 'home':  # in-page anchors point back to the home page
        html = re.sub(r'href="#(how|partners|founder|region|contact)"', lambda m: f'href="{home(lang)}#{m.group(1)}"', html)
    return html

def lang_switch(soup, lang, page):
    path = {'home': '/', 'assess': '/assess/', '404': '/'}[page]
    def url(l): return prefix(l) + path
    # desktop pill buttons -> links
    grp = soup.find(attrs={'role': 'group', 'aria-label': True})
    if grp:
        for b in grp.find_all('button'):
            code = {'EN': 'en', 'ქარ': 'ka', 'RU': 'ru'}.get(b.get_text(strip=True))
            if not code: continue
            a = soup.new_tag('a', href=url(code), hreflang=code, lang=code)
            a.string = LANG_LABEL[code][0]
            st = b['style'].replace('border: 0; ', '').replace('font: inherit; cursor: pointer', 'text-decoration: none; display: inline-block')
            active = code == lang
            st = re.sub(r'background: [^;]+;', 'background: #FFFFFF;' if active else 'background: transparent;', st, count=1)
            st = re.sub(r'(?<![-\w])color: [^;]+;', 'color: #161C13;' if active else 'color: #5E6756;', st, count=1)
            if active and 'box-shadow' not in st: st += '; box-shadow: 0 1px 2px rgba(22,28,19,.12)'
            if not active: st = re.sub(r';\s*box-shadow:[^;]+', '', st)
            a['style'] = st
            if active: a['aria-current'] = 'true'
            b.replace_with(a)
    # mobile menu spans -> links
    # collect first: replacing a span changes the sibling count the test relies on
    spans = [sp for sp in soup.find_all('span')
             if {'EN': 'en', 'ქარ': 'ka', 'RU': 'ru'}.get(sp.get_text(strip=True))
             and sp.parent.name == 'div' and len(sp.parent.find_all('span', recursive=False)) == 3]
    for sp in spans:
        code = {'EN': 'en', 'ქარ': 'ka', 'RU': 'ru'}[sp.get_text(strip=True)]
        a = soup.new_tag('a', href=url(code), hreflang=code, lang=code)
        a.string = LANG_LABEL[code][0]
        active = code == lang
        a['style'] = 'padding: 6px 10px; border-radius: 6px; text-decoration: none; ' + ('background: #161C13; color: #FFFFFF' if active else 'color: #5E6756')
        sp.replace_with(a)
    # footer line
    for sp in soup.find_all('span', class_='foot-right'):
        sp.clear()
        for i, code in enumerate(LANGS):
            if i: sp.append(' · ')
            a = soup.new_tag('a', href=url(code), hreflang=code, lang=code)
            a.string = LANG_LABEL[code][1]
            a['style'] = 'color: inherit; text-decoration: ' + ('underline' if code == lang else 'none')
            sp.append(a)

def head(lang, page, title, desc):
    path = {'home': '/', 'assess': '/assess/', 'academy': '/academy/', '404': None}[page]
    fonts = 'family=Inter:wght@400;500;600;700'
    if lang == 'ka': fonts += '&family=Noto+Sans+Georgian:wght@400;500;600;700'
    alt = ''
    if path:
        for l in LANGS:
            alt += f'<link rel="alternate" hreflang="{l}" href="{SITE}{prefix(l)}{path}">\n'
        alt += f'<link rel="alternate" hreflang="x-default" href="{SITE}{path}">\n'
        alt += f'<link rel="canonical" href="{SITE}{prefix(lang)}{path}">\n'
    og_locale = {'en': 'en_US', 'ka': 'ka_GE', 'ru': 'ru_RU'}[lang]
    d = f'<meta name="description" content="{desc}">\n<meta property="og:description" content="{desc}">\n' if desc else ''
    robots = '<meta name="robots" content="noindex">\n' if page == '404' else ''
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
{d}{robots}<meta property="og:title" content="{title}">
<meta property="og:type" content="website">
<meta property="og:locale" content="{og_locale}">
<meta property="og:site_name" content="ENSA Neoenergy">
<meta name="theme-color" content="#0D120A">
{alt}<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fonts}&display=swap">
<link rel="stylesheet" href="/assets/ensa.css">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
'''

MENU_JS = '''<script>
(function(){
  var b=document.getElementById('menu-btn'), m=document.getElementById('menu');
  if(!b||!m) return;
  function set(o){ m.hidden=!o; b.setAttribute('aria-expanded', o?'true':'false'); }
  b.addEventListener('click', function(){ set(m.hidden); });
  m.addEventListener('click', function(e){ if(e.target.closest('a')) set(false); });
  document.addEventListener('keydown', function(e){ if(e.key==='Escape') set(false); });
})();
</script>'''

MAP_DIALOG = '''
<dialog id="map-dialog" class="map-dialog" aria-labelledby="map-dialog-title">
<div class="map-dialog-bar">
<p id="map-dialog-title" class="map-dialog-title">Interactive energy map</p>
<button type="button" class="map-dialog-close" data-map-close aria-label="Close map"><span>Close</span><svg aria-hidden="true" width="14" height="14" viewBox="0 0 14 14"><path d="M2 2l10 10M12 2L2 12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button>
</div>
<iframe class="map-dialog-frame" title="Interactive energy map" data-src="/energy-map.html"></iframe>
</dialog>
'''

MAP_JS = '''<script>
(function(){
  var d=document.getElementById('map-dialog');
  if(!d||typeof d.showModal!=='function') return; // old browsers just follow the link
  var f=d.querySelector('iframe');
  function open(){
    if(!f.getAttribute('src')) f.src=f.getAttribute('data-src');
    d.showModal();
    history.pushState({mapOpen:true}, '');
  }
  document.addEventListener('click', function(e){
    var a=e.target.closest('[data-map-open]');
    if(!a || e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button) return;
    e.preventDefault(); open();
  });
  d.querySelector('[data-map-close]').addEventListener('click', function(){ d.close(); });
  d.addEventListener('click', function(e){ if(e.target===d) d.close(); }); // click on the backdrop
  d.addEventListener('close', function(){ if(history.state&&history.state.mapOpen) history.back(); });
  window.addEventListener('popstate', function(){ if(d.open) d.close(); }); // phone "back" closes the map
})();
</script>'''

def build_home(lang):
    html = fix_links(body_of('Main.dc.html'), lang, 'home')
    assert html.count('href="/energy-map.html"') == 1
    html = html.replace('href="/energy-map.html"', 'href="/energy-map.html" data-map-open') + MAP_DIALOG
    html = re.sub(r'aria-expanded="\{\{ menuOpen \}\}"', 'id="menu-btn" aria-controls="menu" aria-expanded="false"', html)
    html = re.sub(r'\s*onclick="\{\{ (toggleMenu|closeMenu) \}\}"', '', html, flags=re.I)
    html = re.sub(r'<sc-if[^>]*menuOpen[^>]*>', '<div id="menu" hidden>', html).replace('</sc-if>', '</div>')
    assert '{{' not in html, re.findall(r'.{40}\{\{.{40}', html)
    s = BeautifulSoup(html, 'html.parser')
    lang_switch(s, lang, 'home')
    translate(s, lang)
    academy.home_links(s,lang,prefix(lang)+'/academy/')
    title, desc = META[lang]['home']
    return head(lang, 'home', title, desc) + str(s) + '\n' + MENU_JS + '\n' + MAP_JS + '\n</body>\n</html>\n'

def assess_js(lang):
    i = IDX.get(lang)
    sub = {'en': 'Heat source assessment request', 'ru': 'Заявка на оценку источника тепла', 'ka': 'სითბოს წყაროს შეფასების მოთხოვნა'}[lang]
    return '''<script>
(function(){
  var f=document.getElementById('assess-form'); if(!f) return;
  f.addEventListener('submit', function(e){
    e.preventDefault();
    if(!f.reportValidity()) return;
    var lines=[];
    f.querySelectorAll('input,select,textarea').forEach(function(el){
      if(!el.name||el.type==='checkbox'||el.type==='submit') return;
      if(el.type==='radio'&&!el.checked) return;
      var v=(el.value||'').trim(); if(!v) return;
      var lab='';
      if(el.type==='radio'){ var fs=el.closest('fieldset'); var lg=fs&&fs.querySelector('legend'); lab=lg?lg.textContent.trim():el.name; v=el.closest('label')?el.closest('label').textContent.trim():v; }
      else if(el.id){ var l=f.querySelector('label[for="'+el.id+'"]'); lab=l?l.textContent.replace(/\\s+/g,' ').trim():el.name; }
      else { var p=el.closest('label'); lab=p?p.firstChild.textContent.trim():el.name; }
      if(el.tagName==='SELECT'){ v=el.options[el.selectedIndex].text; }
      lines.push(lab+': '+v);
    });
    var body=lines.join('\\n')+'\\n\\n— '+location.href;
    window.location.href='mailto:merabjanelidze@gmail.com?subject='+encodeURIComponent('%s')+'&body='+encodeURIComponent(body);
    document.getElementById('form-wrap').hidden=true;
    var s=document.getElementById('sent'); s.hidden=false; s.scrollIntoView({block:'center'});
  });
})();
</script>''' % sub

def build_assess(lang):
    html = fix_links(body_of('Assess.dc.html'), lang, 'assess')
    html = re.sub(r'<sc-if[^>]*notSent[^>]*>', '<div id="form-wrap">', html)
    html = re.sub(r'<sc-if[^>]*"\{\{ sent \}\}"[^>]*>', '<div id="sent" hidden>', html)
    html = html.replace('</sc-if>', '</div>')
    html = re.sub(r'onsubmit="\{\{ submit \}\}"', 'id="assess-form" novalidate', html, flags=re.I)
    assert '{{' not in html, re.findall(r'.{40}\{\{.{40}', html)
    s = BeautifulSoup(html, 'html.parser')
    # honest post-submit text for the mailto flow
    sent = s.find(id='sent')
    h = sent.find(['h2', 'h3', 'p'])
    for el in sent.find_all(string=True):
        t = ' '.join(el.split())
        if t == 'Thank you. Your figures are with Prof. Janelidze.': el.replace_with('Your email app has opened with your figures filled in.')
        elif t.startswith('We’ll reply by email.'): el.replace_with('Press send and they go straight to Prof. Janelidze. If nothing opened, write to merabjanelidze@gmail.com or message us on WhatsApp.')
    lang_switch(s, lang, 'assess')
    translate(s, lang)
    title, desc = META[lang]['assess']
    return head(lang, 'assess', title, desc) + str(s) + '\n' + assess_js(lang) + '\n</body>\n</html>\n'

def build_404():
    html = fix_links(body_of('NotFound.dc.html'), 'en', '404')
    s = BeautifulSoup(html, 'html.parser')
    title, _ = META['en']['404']
    return head('en', '404', title, '') + str(s) + '\n</body>\n</html>\n'

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT / 'assets').mkdir(parents=True)
    shutil.copytree(ASSETS / 'academy', OUT / 'assets/academy')
    shutil.copy(ASSETS / 'ensa.css', OUT / 'assets/ensa.css')
    shutil.copy(ASSETS / 'ensa_black.svg', OUT / 'assets/ensa-black.svg')
    shutil.copy(ASSETS / 'ensa_white.svg', OUT / 'assets/ensa-white.svg')
    shutil.copy(ASSETS / 'merab.jpg', OUT / 'assets/merab.jpg')
    shutil.copy(ASSETS / 'logos/turboden.png', OUT / 'assets/turboden.png')
    shutil.copy(ASSETS / 'logos/enogia.png', OUT / 'assets/enogia.png')
    shutil.copy(TOOLS / 'site.css', OUT / 'assets/site.css')
    shutil.copy(TOOLS / 'favicon.svg', OUT / 'assets/favicon.svg')
    for lang in LANGS:
        d = OUT / prefix(lang).lstrip('/')
        (d / 'academy').mkdir(parents=True, exist_ok=True)
        (d / 'academy' / 'index.html').write_text(academy.page(lang,head,prefix))
        (d / 'assess').mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(build_home(lang))
        (d / 'assess' / 'index.html').write_text(build_assess(lang))
    (OUT / '404.html').write_text(build_404())
    keep = ROOT / 'keep'
    if keep.exists():
        shutil.copytree(keep, OUT, dirs_exist_ok=True)
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for path in ['/', '/assess/', '/academy/']:
        for l in LANGS:
            sm.append(f'<url><loc>{SITE}{prefix(l)}{path}</loc>' + ''.join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{SITE}{prefix(x)}{path}"/>' for x in LANGS) + '</url>')
    sm.append('</urlset>')
    (OUT / 'sitemap.xml').write_text('\n'.join(sm))
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    (OUT / 'vercel.json').write_text(json.dumps({"cleanUrls": True, "trailingSlash": True}, indent=2) + '\n')
    if missing:
        print('MISSING translations:'); [print(' -', m) for m in sorted(missing)]
    print('built', sorted(str(p.relative_to(OUT)) for p in OUT.rglob('*') if p.is_file()))

main()
