from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':1920}); g.goto('file:///root/kukan/ui.html'); 
    T=g.evaluate("document.body.innerText")
    g.evaluate("Promise.all(['300 176px Cormorant','500 40px \"Shippori Mincho\"','600 40px \"Shippori Mincho\"','500 27px \"Zen Kaku Gothic New\"','400 29px Jost'].map(f=>document.fonts.load(f,document.body.textContent+'0123456789%ICHIMAI.')))"); g.evaluate("document.fonts.ready"); g.wait_for_timeout(800)
    print(g.evaluate("[...document.fonts].filter(f=>f.status=='loaded').length"))
    def shot(i,o): g.evaluate("(i)=>document.querySelectorAll('.l').forEach(e=>e.style.display=e.id==i?'block':'none')",i); g.screenshot(path=f'/root/kukan/ui/{o}.png',omit_background=True)
    for i in ('head','name','sub','btn','tag','cue','cov','cov2','ch'): shot(i,i)
    for n in range(1,101): g.evaluate("(n)=>document.getElementById('num').innerHTML=n+'<span>%</span>'",n); shot('num',f'n{n:03d}')
