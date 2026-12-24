"""Responsive visual proof from the actual portfolio in Chrome on CI."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site-evidence"
OUT.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    for width, height in [(320, 800), (390, 844), (768, 900), (1440, 1000)]:
        page = browser.new_page(
            viewport={"width": width, "height": height},
            device_scale_factor=1, color_scheme="light", reduced_motion="reduce",
        )
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((ROOT / "index.html").as_uri())
        page.wait_for_load_state("networkidle")
        assert page.locator("h1").count() == 1
        # If any element escapes, report exactly which control/text contributes;
        # preserve screenshots even when an assertion fails.
        overflow = page.evaluate("""() => {
          const w=innerWidth;return [...document.querySelectorAll('body *')].map(e=>({e,r:e.getBoundingClientRect()})).filter(({r})=>r.width>0&&(r.right>w+1||r.left<-1)).map(({e,r})=>({name:e.tagName,cls:e.className,id:e.id,left:r.left,right:r.right,width:r.width,text:e.textContent.slice(0,80)})).slice(0,20)
        }""")
        page.screenshot(path=str(OUT / f"studio-{width}-viewport.png"))
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, overflow)
        assert page.locator("img").evaluate_all("(imgs)=>imgs.every(i=>i.complete&&i.naturalWidth>0)")
        assert page.locator("#directory article:visible").count() == 14
        for a in page.locator('a[href^="#"]').all():
            href = a.get_attribute("href")
            if href != "#":
                assert page.locator(href).count() == 1, href
        page.screenshot(path=str(OUT / f"studio-{width}-viewport.png"))
        if width in (390, 1440):
            page.screenshot(path=str(OUT / f"studio-{width}-full.png"), full_page=True)
        page.locator('.filter[data-filter="released"]').click()
        assert page.locator("#directory article:visible").count() == 1
        assert page.locator("#novelforge").is_visible()
        page.locator('.filter[data-filter="creative"]').click()
        page.locator("#search").fill("video")
        assert page.locator("#local-video-studio").is_visible()
        assert page.locator("#little-video-studio").is_visible()
        assert page.locator("#directory article:visible").count() == 2
        page.locator("#search").fill("not-a-project-999")
        assert page.locator("#empty").is_visible()
        page.locator("#reset").click()
        assert page.locator("#directory article:visible").count() == 14
        page.locator('.filter[data-filter="coming-soon"]').click()
        assert page.locator("#directory article:visible").count() == 5
        page.evaluate("location.hash='gswitch'")
        page.wait_for_function("!document.getElementById('gswitch').hidden")
        assert page.locator("#directory article:visible").count() == 14
        page.locator("#theme").click()
        assert page.locator("html").get_attribute("data-theme") == "dark"
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "dark overflow"
        if width in (390, 1440):
            page.evaluate("scrollTo(0,0)")
            page.screenshot(path=str(OUT / f"studio-{width}-dark.png"))
        assert not errors, errors
        page.close()
        print(f"PASS {width}x{height}: real layout, images, anchor navigation, filter/search and theme")
    browser.close()
print("All real Chrome viewport checks passed.")
