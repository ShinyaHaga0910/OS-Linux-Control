"""Build only the student-facing course, never the whole repository."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from lxml import html

HERE = Path(__file__).resolve().parent
YEAR = HERE.parents[1] / "2026"
BOOK = YEAR / "materials/ubuntu_os_foundations"
OUT = HERE / "dist"
GITHUB = "https://github.com/ShinyaHaga0910/OS-Linux-Control/blob/main/"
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
    tree.remove(first)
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
    for table in list(tree.iter("table")):
        box = html.Element("div", {"class": "scroll", "tabindex": "0"})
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
    return {"title": title, "body": html.tostring(tree, encoding="unicode")}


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
        tree = html.fromstring(page["body"])
        assert not tree.xpath(".//script|.//iframe|.//form")
        assert not tree.xpath(".//a[starts-with(@href,'#')]") or all(
            h[1:] in pages for h in tree.xpath(".//a[starts-with(@href,'#')]/@href"))
        if key in CHAPTERS:
            assert len(tree.xpath(".//details[@class='answers']")) == 1
        if key in TASKS:
            assert "jdu-check " + key in tree.text_content(), (lang, key)
    (OUT / f"{lang}.json").write_text(json.dumps(pages, ensure_ascii=False), encoding="utf-8")
    print(lang, len(pages), "sections")


def build():
    api = os.getenv("PORTAL_API", "").strip().rstrip("/")
    if api and not re.fullmatch(r"https://[a-z0-9]+[.]execute-api[.][a-z0-9-]+[.]amazonaws[.]com", api):
        raise SystemExit("Invalid grading service URL")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for lang in LANGS:
        book(lang)
    for name in ("index.html", "portal.css", "portal.js"):
        shutil.copyfile(HERE / name, OUT / name)
    (OUT / "config.json").write_text(json.dumps(dict(api=api)), encoding="utf-8")
    (OUT / ".nojekyll").touch()


if __name__ == "__main__":
    build()
