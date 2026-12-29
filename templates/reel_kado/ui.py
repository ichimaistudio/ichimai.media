from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':1920}); g.goto('file:///root/kado/ui.html')
    g.evaluate("Promise.all(['500 40px \"Zen Old Mincho\"','700 40px \"Zen Old Mincho\"','900 40px \"Zen Old Mincho\"','500 27px \"Zen Kaku Gothic New\"','400 29px Jost'].map(f=>document.fonts.load(f,document.body.textContent+'ICHIMAI.')))"); g.evaluate("document.fonts.ready"); g.wait_for_timeout(1500)
    print(g.evaluate("[...document.fonts].filter(f=>f.status=='loaded').length"))
    for i in ['lab','d1','d2','h1','box','ich','cv','cv0','cv2','gc']+[f'g{k}' for k in range(10)]:
        g.evaluate("(i)=>document.querySelectorAll('.l').forEach(e=>e.style.display=e.id==i?'block':'none')",i); g.screenshot(path=f'/root/kado/ui/{i}.png',omit_background=True)
