from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':1920}); g.goto('file:///root/kukan/lowui.html')
    g.evaluate("Promise.all(['500 40px \"Shippori Mincho\"','600 40px \"Shippori Mincho\"','500 27px \"Zen Kaku Gothic New\"','400 29px Jost'].map(f=>document.fonts.load(f,document.body.textContent+'ICHIMAI.')))"); g.evaluate("document.fonts.ready"); g.wait_for_timeout(800)
    print(g.evaluate("[...document.fonts].filter(f=>f.status=='loaded').length"))
    for i in ('head','menu','cue','name','sub','btn','tag','cov','cov2','ch'):
        g.evaluate("(i)=>document.querySelectorAll('.l').forEach(e=>e.style.display=e.id==i?'block':'none')",i); g.screenshot(path=f'/root/kukan/ui/{i}.png',omit_background=True)
