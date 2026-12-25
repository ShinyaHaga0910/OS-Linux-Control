"""Run after build.py. All requests are intercepted, including the mock sign-in."""
import json
import os
import time
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent / "dist"
URL = "https://shinyahaga0910.github.io/OS-Linux-Control/"
API = "https://example.execute-api.us-east-1.amazonaws.com"
MOCK = """window.google={accounts:{id:{
 initialize(o){this.cb=o.callback},
 renderButton(el){el.innerHTML='<button id="mock">JDU TEST</button>';
 el.firstChild.onclick=()=>this.cb({credential:'test-fixture'})},
 disableAutoSelect(){}
}}}"""
linked = False
job = {}
errors = []
loaded = []
score = {"passed": 2, "total": 2, "complete": True}


def respond(route):
    global linked, job
    req = route.request
    url = req.url
    if url == URL + "config.json":
        return route.fulfill(json={"api": API})
    if url == "https://accounts.google.com/gsi/client":
        return route.fulfill(body=MOCK, content_type="application/javascript")
    if url.startswith(API + "/checks"):
        html = (ROOT.parents[2] / "2026/lab/teacher/lambda/checks.html").read_text()
        return route.fulfill(body=html.replace("__CLIENT__", "unit"), content_type="text/html")
    if url.startswith(API + "/portal/"):
        headers = {"Cache-Control": "no-store"}
        assert req.headers.get("authorization") == "Bearer test-fixture"
        if url.endswith("/portal/check"):
            assert req.method=="POST" and req.post_data_json == {"task":"P2"}
            job = {"task":"P2", "state":"running"}
        elif job:
            job = {"task":"P2", "state":"saved"}
        elif req.method == "POST":
            assert req.post_data_json == {"code": "X" * 22}
            linked = True
        return route.fulfill(headers=headers, json={"job": job, "linked": linked, "expires": int(time.time()) + 1200,
            "scores": {"P2": score, "M6": {**score, "complete": False, "total": 6, "ubuntu": score}} if linked else {}})
    assert url.startswith(URL), url
    path = ROOT / (url[len(URL):] or "index.html")
    assert path.is_file(), path
    loaded.append(path.name)
    return route.fulfill(path=path)


with sync_playwright() as engine:
    b = engine.chromium.launch(executable_path=os.getenv("CHROMIUM") or None)
    page = b.new_page(viewport={"width": 1280, "height": 820})
    page.set_default_timeout(4000)
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.route("**/*", respond)
    page.goto(URL+"#ja/P2")
    page.wait_for_selector("article")
    grade_url = page.locator(".status a").get_attribute("href")
    assert grade_url == API + "/checks?lang=ja&task=P2"
    assert not page.locator("#mock").count()
    grades = b.new_page(viewport={"width":375,"height":820})
    grades.set_default_timeout(5000)
    grades.route("**/*",respond)
    grades.on("pageerror", lambda err: errors.append(str(err)))
    grades.goto(grade_url)
    grades.wait_for_selector("#mock")
    assert not grades.is_visible("#lab") and not grades.locator(".row").count()
    grades.click("#mock")
    grades.fill("form input","X"*22)
    grades.click("#pair")
    grades.wait_for_selector("#refresh")
    assert "Ubuntu 2/2" in grades.inner_text("#list")
    grades.click("#grade")
    grades.wait_for_selector("#grade:disabled")
    grades.click("#refresh")
    grades.wait_for_selector("#grade:enabled")
    assert "2/2" in grades.inner_text(".active")
    assert "保存" in grades.inner_text("#state")
    assert grades.evaluate("document.documentElement.scrollWidth<=innerWidth")
    if os.environ.get("SHOTS"):
        grades.screenshot(path=os.environ["SHOTS"]+"/checks.png")
    grades.click("#logout")
    assert not grades.locator(".row").count()
    assert not grades.is_visible("#lab")
    grades.close()
    page.click('#langs button[lang="ru"]')
    page.wait_for_selector('html[lang="ru"] article')
    assert page.url.endswith("#ru/P2")
    for width in (1280, 375):
        page.set_viewport_size({"width":width,"height":820})
        for lang in ("uz","ru","ja"):
            data = json.loads((ROOT / (lang+".json")).read_text())
            for key in ["home", *data, "scores"]:
                page.goto(URL+"#"+lang+"/"+key)
                page.wait_for_function("""([lang, key]) => document.documentElement.lang === lang &&
                    document.querySelector('.brand').hash === '#'+lang+'/home' &&
                    document.querySelector('main h1')?.textContent === (key==="home"?ui[lang].title:books[lang][key]?.title || ui[lang][key])""",
                    arg=[lang,key])
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width,lang,key)
                if key.isdigit():
                    page.locator("details.answers summary").click()
                    assert page.locator("details.answers").get_attribute("open") is not None
                if key=="home":
                    page.fill("#search","chmod")
                    assert page.locator('.row[data-id="07"]:visible').count()
                    page.fill("#search","")
                if os.environ.get("SHOTS") and lang=="ja" and key in {"home","07","P2","scores"}:
                    page.evaluate("window.scrollTo(0,0)")
                    page.screenshot(path=os.environ["SHOTS"]+f"/{key}-{width}.png")
    assert not errors, errors[:4]
    b.close()
    print("PASS sign-in gate, pairing, grades, 198 route/viewport cases, search, answers and logout")
