from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':1920}); g.goto('file:///root/kihako/ui.html')
    g.evaluate("Promise.all(['500 40px \"Zen Old Mincho\"','700 40px \"Zen Old Mincho\"','500 27px \"Zen Kaku Gothic New\"','400 29px Jost'].map(f=>document.fonts.load(f,document.body.textContent+'ICHIMAI.')))"); g.evaluate("document.fonts.ready"); g.wait_for_timeout(1500)
    print(g.evaluate("[...document.fonts].filter(f=>f.status=='loaded').length"))
    for i in ('hA','hB','hM','hAd','hBd','hMd','cue','h1','name','btn','tag','cov','cov2'):
        g.evaluate("(i)=>document.querySelectorAll('.l').forEach(e=>e.style.display=e.id==i?'block':'none')",i); g.screenshot(path=f'/root/kihako/ui/{i}.png',omit_background=True)
    g.evaluate("document.body.style.background='#5a4a3a';document.querySelectorAll('.l').forEach(e=>e.style.display=['hAd','hBd','hMd','hA','cue','cov','cov2'].includes(e.id)?'none':'block')"); g.screenshot(path='/root/kihako/out/ui.png')
