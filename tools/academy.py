"""Content and layout for the ENSA campus proposal."""
import json
from pathlib import Path

DIR = Path(__file__).with_name('academy')
LANG = {'en': 'EN', 'ka': 'ქარ', 'ru': 'RU'}
EXAMPLES = json.loads((DIR / 'examples.json').read_text())
DATA = {lang: json.loads((DIR / (lang+'.json')).read_text()) for lang in LANG}


def home_links(s, lang, url):
    item = DATA[lang]
    for anchor in s.select('a[href="#region"]'):
        more = s.new_tag('a', href=url, attrs={'style':anchor['style'],'class':'campus-link'})
        more.string = item['nav']
        anchor.insert_after(more)
    teaser = f"""<section class="sec pad-x campus-link-block"><a href="{url}">
    <img loading="lazy" alt="{item['caption']}" src="/assets/academy/campus.jpg">
    <div><small>{item['status']}</small><h2>{item['title']}</h2>
    <span>{item['download']} ↗</span></div></a></section>"""
    from bs4 import BeautifulSoup
    s.select_one('#contact').insert_before(BeautifulSoup(teaser,'html.parser'))


def rows(items, cls=''):
    return '<div class="rows '+cls+'">'+''.join(
        f'<article><h3>{name}</h3><p>{description}</p></article>' for name,description in items)+'</div>'


def examples(lang, data):
    out = ''
    for title, group in zip(data['groups'],EXAMPLES):
        links=''.join(f'<a href="{url}" target="_blank" rel="noopener"><strong>{name} ↗</strong><span>{entry[{"en":0,"ru":1,"ka":2}[lang]]}</span></a>'
                      for name,url,*entry in group)
        out+=f'<div class="group"><h3>{title}</h3>{links}</div>'
    return out


def page(lang, head, prefix):
    d=DATA[lang]
    home=prefix(lang)+'/'
    switches=''.join(f'<a href="{prefix(code)}/academy/" hreflang="{code}" lang="{code}" aria-current="{str(code==lang).lower()}">{label}</a>' for code,label in LANG.items())
    links=''.join(f'<a href="#{key}">{label}</a>' for key,label in zip(['campus','academy','world','plan'],d['jump']))
    tabs=''.join(f'<button data-view="{i}" aria-pressed="{str(not i).lower()}">{title}</button>' for i,(title,_) in enumerate(d['views']))
    notes=''.join(f'<p data-info="{i}" {"" if not i else "hidden"}>{detail}</p>' for i,(_,detail) in enumerate(d['views']))
    pins=''.join(f'<button hidden class="pin" data-view="{i}" title="{title}" aria-label="{title}">{i}</button>' for i,(title,_) in enumerate(d['views']) if i)
    units=''.join(f'<span>{u}</span>' for u in d['units'])
    start=head(lang,'academy',d['title']+' · IARE',d['lead']).replace('</head>', '''<link rel="stylesheet" href="/assets/academy/project.css">
<meta property="og:image" content="https://ensageorgia.com/assets/academy/campus.jpg">
</head>''')
    return start+f"""
    <nav class="bar"><a href="{home}" aria-label="{d['back']}"><img src="/assets/ensa-black.svg" width="83" alt="ENSA"></a>
    <div class="links">{links}</div><details class="mobile"><summary>{d['menu']}</summary><div>{links}</div></details><div class="languages">{switches}</div></nav>
    <main>
    <header id="campus"><div><small>{d['status']}</small><h1>{d['title']}</h1></div>
    <div><p>{d['lead']}</p><a class="pdf" href="/assets/academy/ENSA-IARE-{lang}.pdf" download>↓ &nbsp;{d['pdf']}</a></div></header>
    <section id="viewer" class="photo simple">
      <div class="scene">
        <button id="expand" aria-expanded="false"><span>⛶ &nbsp;{d['expand']}</span><span>× &nbsp;{d['close']}</span></button>
        <img class="render" alt="{d['caption']}" src="/assets/academy/campus.jpg">
        <div id="stage" aria-label="{d['model']}">{pins}</div>
        <div class="toolbar"><button id="photo" aria-pressed="false"><span>{d['render']}</span><span>{d['model']}</span></button>
        <button id="motion" data-play="{d['play']}" data-pause="{d['pause']}">Ⅱ</button></div>
        <span class="hint"><span>{d['hint']}</span><span>{d['touch']}</span></span>
      </div>
      <div class="panel"><div class="tabs">{tabs}</div><div aria-live="polite">{notes}</div><div class="caption">{d['caption']}</div></div>
    </section>
    <section class="spread forum promise"><h2>{d['brief']}</h2><p>{d['value']}</p></section>
    <section class="spread" id="academy">
      <div><small>01 &nbsp; / &nbsp; IARE</small><h2>{d['academy']}</h2><p>{d['author']}</p>{rows(d['terms'])}</div>
      <figure><img alt="{d['lab']}" loading="lazy" src="/assets/academy/lab.jpg"><figcaption>{d['lab']}</figcaption>
      <div class="cycle"><h3>{d['cycle']}</h3><div class="loop">{units}</div><p>{d['explain']}</p></div></figure>
    </section>
    <section class="spread focus"><div><small>02 &nbsp; / &nbsp; ENSA</small><h2>{d['focus']}</h2><p>{d['focusIntro']}</p></div>{rows(d['tracks'],'tracks')}</section>
    <section class="cases"><h2>{d['casesTitle']}</h2><p>{d['caseIntro']}</p>{rows(d['cases'],'cols')}<a href="/energy-map.html">{d['map']} ↗</a></section>
    <section class="spread forum"><h2>{d['forum']}</h2><p>{d['agenda']}</p></section>
    <section id="world"><small>03 &nbsp; / &nbsp; IARE</small><h2>{d['world']}</h2><p>{d['note']}</p>{examples(lang,d)}</section>
    <section id="plan"><small>04 &nbsp; / &nbsp; ENSA</small><h2>{d['plan']}</h2><p>{d['qualifier']}</p>{rows(d['phases'],'cols')}</section>
    <section class="contact"><h2>{d['contact']}</h2><p>{d['ask']}</p>
    <a class="cta" href="mailto:merabjanelidze@gmail.com?subject=ENSA%20%2F%20IARE">{d['cta']} ↗</a><a href="mailto:merabjanelidze@gmail.com">merabjanelidze@gmail.com</a></section>
    </main><footer><a href="{home}">← {d['back']}</a> ENSA Neoenergy</footer>
    <script defer src="/assets/academy/campus.js"></script></body></html>"""
