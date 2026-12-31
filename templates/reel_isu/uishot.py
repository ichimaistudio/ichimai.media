from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={"width":1080,"height":1920});g.goto("file:///root/shashin/ui.html");g.wait_for_load_state("networkidle");g.evaluate("document.fonts.ready")
    print(g.evaluate("[...document.fonts].filter(f=>f.status=='loaded').length"))
    for i in "gs gn shop name note menu w0 w1 w2 w3 head btn last cv cs cn".split():
        g.evaluate("i=>document.querySelectorAll('.a').forEach(e=>e.style.visibility=e.id==i?'visible':'hidden')",i);g.screenshot(path=f"/root/shashin/ui/{i}.png",omit_background=True);print(i,g.evaluate("i=>{const r=document.getElementById(i).getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(Math.round)}",i))
