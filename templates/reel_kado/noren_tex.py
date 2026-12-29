from playwright.sync_api import sync_playwright
import urllib.parse as U, cv2, numpy as np
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':2160,'height':1480})
    for n,w in(('a','今年も|ありがとう|ございました'),('b','あけまして|おめでとう|ございます')):
        g.goto('file:///root/kado/noren.html?w='+U.quote(w)); g.evaluate("document.fonts.load('252px \"Yuji Syuku\"','今年もありがとうございましたあけめで')"); g.evaluate("document.fonts.ready"); g.wait_for_timeout(1500)
        print(g.evaluate("[...document.fonts].filter(f=>f.status=='loaded').length")); g.screenshot(path=f'tex/nr_{n}.png')
