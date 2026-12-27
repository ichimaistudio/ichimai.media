import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={"width":2400,"height":8800});g.goto("file://"+sys.argv[1]);g.wait_for_load_state("networkidle");g.evaluate("document.fonts.ready");g.screenshot(path=sys.argv[2])
