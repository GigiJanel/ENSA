import json
import re
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCES = Path("/tmp/ensa_google_sources.json")
CACHE = Path("/tmp/ensa_google_translate_cache.json")
TARGETS = ("ru", "ka")
VERSION = "20260712-4"


class FragmentTranslator(HTMLParser):
    def __init__(self, target, translate):
        super().__init__(convert_charrefs=False)
        self.target = target
        self.translate = translate
        self.parts = []

    def handle_starttag(self, tag, attrs):
        attrs_text = "".join(
            f' {name}' if value is None else f' {name}="{value}"'
            for name, value in attrs
        )
        self.parts.append(f"<{tag}{attrs_text}>")

    def handle_endtag(self, tag):
        self.parts.append(f"</{tag}>")

    def handle_data(self, data):
        if data.strip():
            leading = data[: len(data) - len(data.lstrip())]
            trailing = data[len(data.rstrip()) :]
            self.parts.append(leading + self.translate(data.strip(), self.target) + trailing)
        else:
            self.parts.append(data)

    def handle_entityref(self, name):
        self.parts.append(f"&{name};")

    def handle_charref(self, name):
        self.parts.append(f"&#{name};")

    def output(self):
        return "".join(self.parts)


def load_cache():
    if CACHE.exists():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    return {}


def save_cache(cache):
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")


def translate_text(text, target, cache):
    if not text:
        return text
    text = " ".join(text.split())
    key = f"{target}\0{text}"
    if key in cache:
        return cache[key]

    params = urllib.parse.urlencode(
        {
            "client": "gtx",
            "sl": "en",
            "tl": target,
            "dt": "t",
            "q": text,
        }
    )
    url = f"https://translate.googleapis.com/translate_a/single?{params}"
    with urllib.request.urlopen(url, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    translated = "".join(part[0] for part in payload[0] if part and part[0])
    cache[key] = translated
    save_cache(cache)
    time.sleep(0.08)
    return translated


def translate_fragment(value, target, cache):
    if "<" not in value:
        return translate_text(value, target, cache)
    parser = FragmentTranslator(target, lambda text, lang: translate_text(text, lang, cache))
    parser.feed(value)
    return parser.output()


def js_const_object(name, value):
    return f"const {name} = " + json.dumps(value, ensure_ascii=False, indent=2) + ";"


def replace_block(text, name, replacement, next_const):
    pattern = re.compile(rf"const {name} = [\s\S]*?;\n(?=(?:const|let) {next_const}\b)")
    return pattern.sub(replacement + "\n", text)


def main():
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    cache = load_cache()

    translations = {}
    for target in TARGETS:
        translations[target] = {
            key: translate_fragment(value, target, cache)
            for key, value in sources["main"].items()
        }

    (ROOT / "translations.json").write_text(
        json.dumps(translations, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    map_i18n = {"en": sources["map"]["header"]}
    site_i18n = {"en": sources["map"]["sites"]}
    for target in TARGETS:
        map_i18n[target] = {
            key: translate_text(value, target, cache)
            for key, value in sources["map"]["header"].items()
        }
        map_i18n[target].update({
            key: translate_text(value, target, cache)
            for key, value in sources["map"]["categories"].items()
        })
        map_i18n[target]["select"] = translate_text(sources["map"]["select"], target, cache)
        map_i18n[target]["focus"] = translate_text(sources["map"]["focus"], target, cache)
        for key, value in sources["map"]["countries"].items():
            map_i18n[target][key] = translate_text(value, target, cache)

        site_i18n[target] = {}
        for site_key, site in sources["map"]["sites"].items():
            site_i18n[target][site_key] = {
                field: translate_text(text, target, cache)
                for field, text in site.items()
            }

    energy_path = ROOT / "energy-map.html"
    energy = energy_path.read_text(encoding="utf-8")
    energy = replace_block(energy, "siteI18n", js_const_object("siteI18n", site_i18n), "categories")
    energy = replace_block(energy, "mapI18n", js_const_object("mapI18n", map_i18n), "mapLang")
    energy_path.write_text(energy, encoding="utf-8")

    i18n_path = ROOT / "i18n.js"
    i18n = i18n_path.read_text(encoding="utf-8")
    i18n = re.sub(r"const version = '[^']+';", f"const version = '{VERSION}';", i18n)
    i18n_path.write_text(i18n, encoding="utf-8")

    index_path = ROOT / "index.html"
    index = index_path.read_text(encoding="utf-8")
    index = re.sub(r"styles\.css\?v=[^\"']+", f"styles.css?v={VERSION}", index)
    index = re.sub(r"energy-map\.html\?v=[^\"']+", f"energy-map.html?v={VERSION}", index)
    index = re.sub(r"i18n\.js\?v=[^\"']+", f"i18n.js?v={VERSION}", index)
    index_path.write_text(index, encoding="utf-8")


if __name__ == "__main__":
    main()
