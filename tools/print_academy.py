"""Generate printable HTML. Use A4 and print backgrounds, without browser headers."""
from academy import DATA, DIR, rows, examples
from pathlib import Path
import sys
output = Path(sys.argv[1])
output.mkdir(exist_ok=True,parents=True)
assets=(DIR.parents[1]/'design').as_uri()

def document(lang,title,status,pages):
    result=f"""<!doctype html><html lang="{lang}"><meta charset="utf-8"><title>{title}</title>
    <style>{(DIR/'print.css').read_text()}</style><body>"""
    for i,page in enumerate(pages,1):
        result+=f"""<div class="sheet report{i}">
        <header><img src="{assets}/ensa_black.svg"><b>{status}</b></header>
        <main>{page}</main>
        <footer><a href="https://ensageorgia.com/">ensageorgia.com</a><span>ENSA Neoenergy &nbsp; / &nbsp; IARE &nbsp; &nbsp; {i} / {len(pages)}</span></footer></div>"""
    return result+'</body></html>'


def fig(name,caption):
    return f'<figure><img src="{assets}/academy/{name}.jpg"><figcaption>{caption}</figcaption></figure>'


def aside(title,text):
    return f'<div class="aside"><h3>{title}</h3><p>{text}</p></div>'


for lang,d in DATA.items():
    pages=[
        f"""<h1>{d['title']}</h1><p class="intro">{d['lead']}</p>
        {fig('campus',d['caption'])}
        <h3>IARE · {d['academy']}</h3><p>{d['author']}</p>
        {aside(d['brief'],d['value'])}""",
        f"""<h2>{d['jump'][0]} &nbsp; / &nbsp; IARE</h2><p class="intro">{d['views'][0][1]}</p>
        {fig('lab',d['lab'])}
        {rows(d['views'][1:])}
        {aside(d['cycle'],d['explain'])}""",
        f"""<h2>{d['focus']}</h2><p>{d['focusIntro']}</p>
        {rows(d['tracks'])}<h2>{d['casesTitle']}</h2><p>{d['caseIntro']}</p>
        {rows(d['cases'])}<a href="https://ensageorgia.com/energy-map.html">{d['map']} ↗</a>""",
        f"""<h2>{d['world']}</h2><p>{d['note']}</p>{examples(lang,d)}""",
        f"""<h2>{d['plan']}</h2><p class="intro">{d['qualifier']}</p>
        {rows(d['phases'])}{aside(d['forum'],d['agenda'])}
        <div class="end"><h3>{d['contact']}</h3><p>{d['ask']}</p>
        <a href="mailto:merabjanelidze@gmail.com">merabjanelidze@gmail.com</a></div>"""
    ]
    (output/f'ENSA-IARE-{lang}.html').write_text(document(lang,d['title'],d['status'],pages))
