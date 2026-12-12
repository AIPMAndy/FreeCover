from pathlib import Path
import functools, http.server, threading, os, time, urllib.request, hashlib
from playwright.sync_api import sync_playwright, expect

root=Path(__file__).resolve().parents[1]
out=root/"brand-evidence"
out.mkdir(exist_ok=True)
def serve(directory):
    server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(directory)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server,f"http://127.0.0.1:{server.server_port}/"
server,url=serve(root)
base_dir=root/"baseline"
baseline,old_url=serve(base_dir) if base_dir.is_dir() else (None,None)
live=os.environ.get("BRAND_LIVE_URL")
def verify_live():
    for name in ("index.html","editor.html"):
        expected=hashlib.sha256((root/name).read_bytes()).hexdigest()
        for attempt in range(20):
            try:
                with urllib.request.urlopen(live+name,timeout=15) as response:
                    if response.status==200 and hashlib.sha256(response.read()).hexdigest()==expected:
                        print("LIVE HTTP 200 SHA256",name,expected)
                        break
            except OSError:
                pass
            time.sleep(15)
        else: raise AssertionError("Published bytes do not match "+name)
try:
    if live: verify_live()
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for width in (360,390,1280):
            for scheme in ("light","dark"):
                ctx=browser.new_context(locale="zh-CN",viewport={"width":width,"height":900},color_scheme=scheme,reduced_motion="reduce",has_touch=width<500,accept_downloads=True,permissions=["clipboard-read","clipboard-write"])
                for path in ("","editor.html"):
                    name="editor" if path else "home"
                    page=ctx.new_page()
                    errors=[]
                    page.on("pageerror",lambda e:errors.append(str(e)))
                    if old_url and not live:
                        page.goto(old_url+path,wait_until="load")
                        page.screenshot(path=str(out/f"{name}-{width}-{scheme}-before-first.png"))
                        page.locator("[data-copy-wechat]").scroll_into_view_if_needed()
                        page.screenshot(path=str(out/f"{name}-{width}-{scheme}-before.png"))
                    errors.clear()
                    page.goto((live or url)+path,wait_until="load")
                    if scheme=="dark": assert page.evaluate("getComputedStyle(document.documentElement).colorScheme") == "dark"
                    page.screenshot(path=str(out/f"{name}-{width}-{scheme}-first.png"))
                    for href in ("https://x.com/AIPMAndy","https://metaver.vip/","https://www.a6no1.cn/","https://metaver.vip/services"):
                        link=page.locator(f'a[href="{href}"]').last
                        expect(link).to_be_visible()
                        link.scroll_into_view_if_needed()
                    copy=page.locator("[data-copy-wechat]")
                    expect(copy).to_be_visible()
                    copy.focus()
                    expect(copy).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page.locator("[data-copy-feedback]")).to_contain_text("已复制")
                    assert page.evaluate("navigator.clipboard.readText()")=="AIPMAndy"
                    if width<500:
                        copy.tap()
                        expect(page.locator("[data-copy-feedback]")).to_contain_text("已复制")
                    page.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async()=>{throw Error('denied')}}})")
                    copy.click()
                    expect(page.locator("[data-copy-feedback]")).to_contain_text("手动")
                    if path:
                        page.locator("#titleInput").fill("FreeCover test")
                        expect(page.locator("#titleInput")).to_have_value("FreeCover test")
                        with page.expect_download() as d:
                            page.locator("#exportBtn").click()
                        assert d.value.suggested_filename.lower().endswith(".png")
                    else:
                        expect(page.locator('a[href="editor.html"]').first).to_be_visible()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),(name,width,scheme)
                    assert not errors,errors
                    copy.scroll_into_view_if_needed()
                    page.screenshot(path=str(out/f"{name}-{width}-{scheme}-after.png"))
                    company=page.locator('a[href="https://www.a6no1.cn/"]').last
                    company.scroll_into_view_if_needed()
                    page.screenshot(path=str(out/f"{name}-{width}-{scheme}-company.png"))
                    page.close()
                    print(f"PASS {name} {width} {scheme}: copy real+failure, links, focus, task, no overflow")
                ctx.close()
        # Start without saved preferences and verify the English gallery-to-export path.
        ctx=browser.new_context(locale="en-US",viewport={"width":320,"height":720},accept_downloads=True)
        page=ctx.new_page()
        page.goto(live or url,wait_until="load")
        expect(page.locator("html")).to_have_attribute("lang","en")
        expect(page.locator("h1")).to_have_text("Start with a cover.")
        page.locator("a.poster").first.press("Enter")
        expect(page.locator("h1")).to_have_text("Cover editor")
        button=page.get_by_role("button",name="Save PNG",exact=True)
        expect(button).to_be_in_viewport()
        with page.expect_download() as event:
            button.press("Enter")
        with event.value.path().open("rb") as png:
            assert png.read(8)==b"\x89PNG\r\n\x1a\n"
        ctx.close()
        print("PASS en-US 320: gallery to editor and PNG download via Enter")
        browser.close()
    if live: verify_live()
finally:
    server.shutdown()
    if baseline: baseline.shutdown()
