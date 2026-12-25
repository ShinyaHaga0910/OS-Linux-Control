"""Build only the student-facing course, never the whole repository."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from html import escape
from urllib.parse import quote
from lxml import html

HERE = Path(__file__).resolve().parent
YEAR = HERE.parents[1] / "2026"
BOOK = YEAR / "materials/ubuntu_os_foundations"
OUT = HERE / "dist"
REV = subprocess.check_output(
    ["git", "log", "-1", "--format=%H", "--", "2026/materials", "2026/lab/setup"],
    cwd=YEAR.parent, text=True).strip()
GITHUB = f"https://github.com/ShinyaHaga0910/OS-Linux-Control/blob/{REV}/"
GROUPS = json.loads((HERE / "sequence.json").read_text())
ORDER = [key for group in GROUPS for key in group["items"]]
LABELS = json.loads((HERE / "navigation.json").read_text())
LANGS = ("uz", "ru", "ja")
TASKS = ["P0"] + [k + str(i) for i in range(1, 7) for k in "PM"] + ["M7"]
CHAPTERS = [f"{n:02}" for n in range(1, 13)]
ANSWERS = {"章末解答", "Ответы на вопросы главы", "Bob yakunidagi javoblar"}


def source(path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"(?m)^\[日本語\].*O‘zbekcha.*$", "", text)
    text = re.sub(r"(?m)^> (?:Перевод ChatGPT|ChatGPT tarjimasi).*$", "", text)
    return text.replace("<!-- page -->", "").strip()


def split_lab(text):
    """Keep all common instructions, including trailing safety notices."""
    parts = re.split(r"(?m)(?=^## )", text)
    common = []
    for part in parts:
        m = re.match(r"## ([PM]\d)\b", part)
        if m:
            yield m[1], part[1:]
        else:
            common.append(part)
    yield None, "\n".join(common)


def render(path, body):
    result = subprocess.run(["pandoc", "-f", "gfm-raw_html", "-t", "html5",
                             "--wrap=none", "--no-highlight"], input=body, text=True,
                            capture_output=True, check=True)
    tree = html.fragment_fromstring(result.stdout, create_parent="div")
    first = tree.find("h1")
    title = first.text_content()
    for tag in tree.xpath(".//*[@id]"):
        tag.attrib.pop("id")
    for tag in tree.iter("a"):
        href = tag.get("href")
        if href.startswith(("https://", "http://", "mailto:")):
            tag.set("rel", "noreferrer")
            tag.set("target", "_blank")
            continue
        dest = (path.parent / href.split("#")[0]).resolve()
        assert dest.is_file(), (path, dest)
        key = {"GUIDED_PRACTICE.md": "practice", "practice.md": "practice",
               "missions.md": "missions", "reference.md": "reference"}.get(dest.name)
        if "p0-environment" in href:
            key = "P0"
        if dest.parent.name == "textbook":
            key = dest.stem.split("-")[0]
        tag.set("href", "#" + key if key else GITHUB + str(dest.relative_to(YEAR.parent)))
    for image in tree.iter("img"):
        src = (path.parent / image.get("src")).resolve()
        assert src.suffix in (".jpg", ".svg") and image.get("alt")
        rel = Path("assets") / src.relative_to(BOOK / "assets")
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        image.set("src", str(rel))
        image.set("loading", "lazy")
        if image.getparent().tag != "a":
            zoom = html.Element("a", href=str(rel))
            image.addprevious(zoom)
            zoom.append(image)
    for table in list(tree.iter("table")):
        box = html.Element("div", {"class": "table-scroll", "tabindex": "0"})
        table.addprevious(box)
        box.append(table)
    for h in tree.findall("h2"):
        if h.text_content() in ANSWERS:
            block = html.Element("details", {"class": "answers"})
            h.addprevious(block)
            html.etree.SubElement(block, "summary").text = h.text_content()
            while h.getnext() is not None and h.getnext().tag != "h2":
                block.append(h.getnext())
            tree.remove(h)
    return {"title": title, "tree": tree, "url": GITHUB + quote(str(path.relative_to(YEAR.parent)))}


def book(lang):
    root = BOOK / "docs" / lang
    pages = {}
    for key in CHAPTERS + ["afterword", "reference", "setup", "practice", "missions"]:
        if key in CHAPTERS:
            path, = (root / "textbook").glob(key + "-*.md")
        elif key == "setup":
            path = YEAR / f"lab/setup/student-registration.{lang}.md"
        elif key == "afterword":
            path = root / "textbook/afterword.md"
        else:
            path = root / f"{key}.md"
        text = source(path)
        if key in ("practice", "missions"):
            for name, part in split_lab(text):
                pages[name or key] = render(path, part)
        else:
            pages[key] = render(path, text)
    assert set(pages) == set(CHAPTERS + TASKS + ["setup", "afterword", "practice", "missions", "reference"])
    for key, page in pages.items():
        tree = page["tree"]
        assert not tree.xpath(".//script|.//iframe|.//form")
        assert not tree.xpath(".//a[starts-with(@href,'#')]") or all(
            h[1:] in pages for h in tree.xpath(".//a[starts-with(@href,'#')]/@href"))
        if key in CHAPTERS:
            assert len(tree.xpath(".//details[@class='answers']")) == 1
        if key in TASKS:
            assert "jdu-check " + key in tree.text_content(), (lang, key)
        for a in tree.xpath(".//a[starts-with(@href,'#')]"):
            a.set("href", filename(lang, a.get("href")[1:]))
        page["body"] = "".join(html.tostring(child, encoding="unicode") for child in tree)
        page["label"] = escape(re.sub(
            r"^(?:第[0-9]+章|Глава [0-9]+[.]|[0-9]+-bob[.]|[PM][0-9][.]?)\s+", "", page["title"]))
    assert sorted(ORDER) == sorted(set(pages) - {"setup"})
    return pages


def filename(lang, key):
    if key == "home":
        return "index.html" if lang == "ja" else f"{lang}.html"
    slug = "c" + key if key in CHAPTERS else key.lower()
    return f"{lang}-{slug}.html"


def code(key):
    if key in CHAPTERS:
        return f"C{int(key)}"
    if key in TASKS:
        return key
    return {"afterword": "END", "practice": "P", "missions": "M", "reference": "REF"}[key]


def kind(key):
    if key in TASKS:
        return "practice" if key.startswith("P") else "mission"
    if key in ("practice", "missions"):
        return "rules"
    return "reference" if key == "reference" else "chapter"


def current(active):
    return ' aria-current="page"' if active else ''


def menu(lang, pages, active):
    t = LABELS[lang]
    plan = active == "home"
    sections = []
    for i, group in enumerate(GROUPS):
        rows = []
        for key in group["items"]:
            badge = f'<span class="item-kind">{t[kind(key)]}</span>' if plan else ""
            rows.append(f'<li><a href="{filename(lang, key)}"{current(key == active)}>'
                        f'<span class="code">{code(key)}</span>'
                        f'<span class="item-title">{pages[key]["label"]}</span>{badge}</a></li>')
        title = escape(group["titles"][lang])
        items = "".join(rows)
        if plan:
            sections.append(f'<section class="unit"><h2>{i+1}. {title}</h2><ol>{items}</ol></section>')
        else:
            opened = " open" if active in group["items"] else ""
            sections.append(f'<details{opened}><summary>{i+3}． {title}</summary><ul>{items}</ul></details>')
    groups = "".join(sections)
    setup = filename(lang, "setup")
    if plan:
        note = f'<p class="course-note">{t["draft"]}</p>' if t["draft"] else ""
        return (f'<main id="main" class="course-plan" tabindex="-1"><h1>{t["title"]}</h1>'
                f'<p class="course-setup"><a href="{setup}">{t["setup"]}</a></p>{groups}{note}</main>')
    return (f'<nav class="sidebar" aria-label="{t["index"]}"><div class="sidebar-page-links">'
            f'<a class="sidebar-home" href="{filename(lang, "home")}">1． {t["index"]}</a>'
            f'<a class="sidebar-home" href="{setup}"{current(active=="setup")}>2． {t["setup"]}</a>'
            f'</div>{groups}</nav>')


def controls(lang, pages, key, api):
    t = LABELS[lang]
    home = filename(lang, "home")
    if key == "setup":
        return (f'<nav class="pager"><a rel="next" class="button primary" href="{filename(lang, ORDER[0])}">'
                f'{t["next"]}（C1）</a><a class="button" href="{home}">{t["contents"]}</a></nav>')
    grading = ""
    if key in TASKS:
        guide = "practice" if key.startswith("P") else "missions"
        href = f"{api}/checks?lang={lang}&amp;task={key}" if api else filename(lang, "scores")
        label = t["grade"] if api else t["guide"]
        grading = (f'<h2>{t["grading"]}</h2><p><a class="button primary" href="{href}">{label}</a></p>'
                   f'<p class="course-note"><a href="{filename(lang, guide)}">{t["rules"]}</a></p>')
    i = ORDER.index(key)

    def link(dest, forward):
        title = t["setup"] if dest == "setup" else code(dest) + " " + pages[dest]["label"]
        cls, rel, text = (("button primary", "next", t["next"] + " →") if forward
                          else ("button", "prev", "← " + t["previous"]))
        return f'<a class="{cls}" rel="{rel}" href="{filename(lang, dest)}"><small>{text}</small>{title}</a>'

    prev = link(ORDER[i-1] if i else "setup", False)
    following = link(ORDER[i+1], True) if i+1 < len(ORDER) else ""
    return (f'<section class="course-navigation">{grading}<h2>{t["neighbours"]}</h2>'
            f'<nav class="pager" aria-label="{t["neighbours"]}">{prev}{following}</nav>'
            f'<h2>{t["contents"]}</h2><p><a class="button primary" href="{home}">{t["contents"]}</a></p></section>')


def reader(lang, pages, key, api):
    t = LABELS[lang]
    bar = ""
    if key == "scores":
        action = (f'<a class="button primary" href="{api}/checks?lang={lang}">{t["open"]}</a>'
                  if api else t["pending"])
        links = "".join(f'<li><a href="{filename(lang, k)}">{k} {pages[k]["label"]}</a></li>' for k in TASKS)
        body = f'<h1>{t["scores"]}</h1><p>{t["intro"]}</p><p>{action}</p><ul>{links}</ul>'
    else:
        page = pages[key]
        if key != "setup":
            bar = (f'<div class="reader-bar"><span>{code(key)} · {t[kind(key)]}</span>'
                   f'<a href="{page["url"]}">{t["github"]} ↗</a></div>')
        body = page["body"] + controls(lang, pages, key, api)
    note = f'<p class="notice">{t["draft"]}</p>' if t["draft"] and bar else ""
    return (f'<main id="main" tabindex="-1"><div class="reader">{bar}{note}'
            f'<article lang="{lang}" class="markdown markdown-body">{body}</article></div></main>')


def generate(lang, pages, api):
    t = LABELS[lang]
    for key in ["home", *pages, "scores"]:
        switcher = "".join(
            f'<a href="{filename(other, key)}" lang="{other}" hreflang="{other}"'
            f'{current(lang == other)}>{LABELS[other]["name"]}</a>' for other in LANGS)
        title = t["title"] if key == "home" else t["scores"] if key == "scores" else pages[key]["title"]
        layout = menu(lang, pages, key)
        if key != "home":
            layout = f'<div class="layout">{layout}{reader(lang, pages, key, api)}</div>'
        legacy = filename(lang, key) == "index.html"
        policy = "; script-src 'self'" if legacy else ""
        script = '<script src="legacy.js" defer></script>' if legacy else ""
        document = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self' file:; font-src 'self' file:; img-src 'self' file: https:; base-uri 'none'; form-action 'none'{policy}">
<meta name="source-revision" content="{REV}">
<title>{escape(title)} · JDU</title>
<link rel="stylesheet" href="portal.css?v={REV}">
<link rel="stylesheet" href="assets/reading.css">
{script}
</head>
<body>
<a class="skip" href="#main">{t["skip"]}</a>
<header><div class="bar"><a class="brand" href="{filename(lang, "home")}"><span>JDU</span></a><nav class="languages" aria-label="Language">{switcher}</nav></div></header>
{layout}
</body>
</html>
"""
        (OUT / filename(lang, key)).write_text(document, encoding="utf-8")


def build():
    api = os.getenv("PORTAL_API", "").strip().rstrip("/")
    if api and not re.fullmatch(r"https://[a-z0-9]+[.]execute-api[.][a-z0-9-]+[.]amazonaws[.]com", api):
        raise SystemExit("Invalid grading service URL")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for lang in LANGS:
        generate(lang, book(lang), api)
    for asset in ("MonaSans.woff2", "MonaSans-OFL.txt", "reading.css"):
        shutil.copyfile(HERE / "assets" / asset, OUT / "assets" / asset)
    for name in ("portal.css", "legacy.js"):
        shutil.copyfile(HERE / name, OUT / name)
    (OUT / "config.json").write_text(json.dumps(dict(api=api)), encoding="utf-8")
    (OUT / ".nojekyll").touch()


if __name__ == "__main__":
    build()
