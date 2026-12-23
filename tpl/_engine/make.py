#!/usr/bin/env python3
"""業種ごとの「スクロールで移り変わる」LPを、設定（config.json）から作る道具。
  python3 tpl/_engine/make.py tpl/<業種>/config.json
→ sample/<sampleDir>/index.html（架空の店の見本）と tpl/<業種>/template.html（お店ごとに入れ替える型）を作る。
型の中身は tpl/<業種>/build.py（= tpl/_engine/build.py を呼ぶだけ）で、お店ごとの JSON から p/<id>/ に書き出す。
"""
import html, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
E = html.escape

CSS = """
:root{--bg:%(bg0)s;--ink:%(ink0)s;--sub:%(sub0)s;--line:%(line0)s}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:%(jfont)s;transition:background-color .9s,color .9s}
a{color:inherit;text-decoration:none}a:hover{opacity:.7}
.en{font-family:%(efont)s}
.top{position:sticky;top:0;z-index:10}
.band{height:26px;line-height:26px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;background:#22201c;color:#f1ece2;font-size:11px;letter-spacing:.04em;text-align:center;padding:0 12px}.band .bs{display:none}
header{height:64px;padding:0 32px;display:flex;align-items:center;justify-content:space-between;gap:24px;background:var(--bg);border-bottom:1px solid var(--line);transition:background-color .9s}
.logo{display:flex;align-items:baseline;gap:10px}.logo b{font-size:19px;letter-spacing:.08em}.logo small{font-size:11px;letter-spacing:.24em}
nav{display:flex;align-items:center;gap:28px;font-size:13px;letter-spacing:.1em}.navlinks{display:flex;gap:28px}
.btn{display:inline-flex;align-items:center;gap:12px;white-space:nowrap;font-size:14px;letter-spacing:.1em;padding:14px 26px;border-radius:999px;border:1px solid currentColor}
.btn.fill{background:var(--ink);color:var(--bg);border-color:var(--ink)}
header .btn{padding:11px 20px;font-size:13px}
.wrap{display:grid;grid-template-columns:minmax(0,42fr) minmax(0,58fr)}
.stage{position:sticky;top:var(--hd);height:calc(100vh - var(--hd));grid-column:2;grid-row:1;background:var(--bg);transition:background-color .9s}
.pic{position:absolute;inset:6%% 4%% 6%% 0;width:96%%;height:88%%;object-fit:contain;opacity:0;transform:scale(.98);transition:opacity .9s ease,transform 1.2s cubic-bezier(.2,.7,.2,1);-webkit-mask-image:radial-gradient(ellipse 54%% 56%% at 50%% 52%%,#000 74%%,transparent 100%%);mask-image:radial-gradient(ellipse 54%% 56%% at 50%% 52%%,#000 74%%,transparent 100%%)}
.pic.on{opacity:1;transform:scale(1)}
.stepno{position:absolute;left:0;bottom:28px;font-size:13px;letter-spacing:.3em}
.prog{position:absolute;right:28px;top:50%%;transform:translateY(-50%%);margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:22px}
.prog li{display:flex;align-items:center;gap:10px;justify-content:flex-end;font-size:11px;letter-spacing:.14em;opacity:.55;transition:opacity .4s}
.prog li i{width:5px;height:5px;border-radius:50%%;background:var(--ink);transition:all .4s}
.prog li.on{opacity:1}.prog li.on i{width:9px;height:9px}
.steps{grid-column:1;grid-row:1}
.step{min-height:calc(100vh - var(--hd));display:flex;flex-direction:column;justify-content:center;padding:80px 32px 80px 6vw}
.step .in{opacity:.45;transition:opacity .9s}.step.on .in{opacity:1}
.kick{margin:0 0 18px;font-style:italic;font-size:17px;color:var(--sub)}
h1,h2{margin:0;font-family:%(efont)s;font-weight:500;font-size:clamp(48px,6.2vw,88px);line-height:.98;letter-spacing:-.01em}
.lead{margin:28px 0 0;font-size:22px;font-weight:700;letter-spacing:.08em}
.body{margin:16px 0 0;max-width:420px;font-size:15px;line-height:2;color:var(--sub)}
.acts{margin-top:32px;display:flex;flex-wrap:wrap;gap:12px}
.works{padding:72px 7vw;border-top:1px solid var(--line)}.works h2{font-size:clamp(36px,4vw,56px)}.ig{margin-top:28px;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}.ig blockquote{margin:0 !important;min-width:0 !important;width:100%% !important}
footer{border-top:1px solid var(--line);padding:72px 7vw 40px;display:flex;flex-wrap:wrap;gap:48px;justify-content:space-between}
footer .big{margin:0;font-size:40px;line-height:1.1}
.credit{flex:1 1 100%%;margin:8px 0 0;padding:20px 24px;border:1px solid var(--line);border-radius:12px;font-size:13px;line-height:1.9;color:var(--sub)}
.credit a{color:var(--ink);border-bottom:1px solid currentColor}
@media (max-width:900px){
header{padding:0 20px;gap:12px}.logo{min-width:0;flex:1}.logo b{font-size:clamp(14px,4.4vw,17px);letter-spacing:.04em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.logo small,.navlinks{display:none}
.band{font-size:10px;letter-spacing:0}.band .bl{display:none}.band .bs{display:inline}
.wrap{grid-template-columns:minmax(0,1fr)}
.stage{grid-column:1;grid-row:1;height:40vh;z-index:5;border-bottom:1px solid var(--line)}
.pic{inset:0;width:100%%;height:100%%}
.prog{display:none}.stepno{left:24px;bottom:12px}
.steps{grid-column:1;grid-row:2;position:relative;z-index:1}
.step{min-height:62vh;padding:40px 24px 80px;justify-content:flex-start;scroll-margin-top:calc(var(--hd) + 40vh)}
h1,h2{font-size:48px}
html{scroll-snap-type:y proximity}.step{scroll-snap-align:start}
}
@media (prefers-reduced-motion:reduce){*{transition:none !important}html{scroll-behavior:auto}}
"""

JS = """<script>
(function(){
  var steps=[].slice.call(document.querySelectorAll('.step')),pics=[].slice.call(document.querySelectorAll('.pic')),dots=[].slice.call(document.querySelectorAll('.prog li')),no=document.getElementById('no'),cur=-1,rs=document.documentElement.style;
  function upd(){
    var mob=window.innerWidth<=900,mark=window.innerHeight*(mob?0.74:0.6),s=0;
    steps.forEach(function(el,i){if(el.getBoundingClientRect().top<=mark)s=i;});
    if(s===cur)return;cur=s;
    steps.forEach(function(el,i){el.classList.toggle('on',i===s);});
    pics.forEach(function(el,i){el.classList.toggle('on',i===s);});
    dots.forEach(function(el,i){el.classList.toggle('on',i===s);});
    no.textContent='0'+(s+1);
    var d=steps[s].dataset;rs.setProperty('--bg',d.bg);rs.setProperty('--ink',d.ink);rs.setProperty('--sub',d.sub);rs.setProperty('--line',d.line);
  }
  window.addEventListener('scroll',upd,{passive:true});window.addEventListener('resize',upd);upd();
})();
</script>"""


def page(c, mode):
    """mode: 'sample' or 'tpl'"""
    S = c["steps"]
    tpl = mode == "tpl"
    img = "{{IMG}}" if tpl else "img/"
    shop = "{{SHOP}}" if tpl else E(c["sample"]["shop"])
    shop_en = "{{SHOP_EN}}" if tpl else E(c["sample"]["shopEn"])
    cta = "{{CTA}}" if tpl else E(c["ctaDefault"])
    hd = "90px" if tpl else "64px"
    css = CSS % dict(bg0=S[0]["bg"], ink0=S[0]["ink"], sub0=S[0]["sub"], line0=S[0]["line"],
                     jfont=c["fonts"]["ja"], efont=c["fonts"]["en"])
    out = ['<!doctype html>\n<html lang="ja">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n<meta name="robots" content="noindex,nofollow">']
    if tpl:
        out.append("<title>{{SHOP}}様 ご提案イメージ｜ICHIMAI.</title>")
    else:
        out.append(f"<title>{shop}（架空）｜ICHIMAI. 制作見本</title>")
        out.append(f'<meta property="og:title" content="{E(c["sample"]["ogTitle"])}｜ICHIMAI. 制作見本">')
        out.append(f'<meta property="og:image" content="https://ichimaistudio.github.io/ichimai.media/sample/{c["sampleDir"]}/img/{S[-2]["img"]}">')
    out.append(f'<link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="{c["fonts"]["href"]}" rel="stylesheet">')
    out.append("<style>:root{--hd:%s}%s</style>\n</head>\n<body>" % (hd, css))
    out.append('<div class="top">')
    if tpl:
        out.append('<div class="band"><span class="bl">ICHIMAI. が{{SHOP}}様にご提案するためのイメージです（公式サイトではありません）</span><span class="bs">ICHIMAI.がご提案するイメージです（公式サイトではありません）</span></div>')
    nav = "".join(f'<a href="#{h if tpl or h != "works" else "s4"}">{E(t)}</a>' for t, h in c["nav"])
    out.append(f'<header><a class="logo" href="#top"><b>{shop}</b><small class="en">{shop_en}</small></a><nav><span class="navlinks">{nav}</span><a class="btn fill" href="{"#" if tpl else "#contact"}">{E(c["headerCta"])}</a></nav></header></div>')
    out.append('<div id="top" class="wrap"><div class="stage">')
    for i, s in enumerate(S):
        on = ' on' if i == 0 else ''
        lazy = '' if i == 0 else ' loading="lazy"'
        out.append(f'<img class="pic{on}" src="{img}{s["img"]}" alt="{E(s["alt"])}"{lazy}>')
    out.append('<div class="stepno en"><span id="no">01</span> / 0%d</div><ol class="prog">%s</ol></div><div class="steps">' % (
        len(S), "".join('<li%s>%s<i></i></li>' % (' class="on"' if i == 0 else '', E(s["label"])) for i, s in enumerate(S))))
    for i, s in enumerate(S):
        tag = "h1" if i == 0 else "h2"
        data = f'data-bg="{s["bg"]}" data-ink="{s["ink"]}" data-sub="{s["sub"]}" data-line="{s["line"]}"'
        if tpl:
            if i == 0:
                lead, body = "{{CATCH}}", "{{INTRO}}"
            elif i <= 3:
                lead, body = "{{F%d_TITLE}}" % i, "{{F%d_BODY}}" % i
            else:
                lead, body = c["tplClosing"]["lead"], c["tplClosing"]["body"]
        else:
            lead, body = E(s["lead"]), E(s["body"])
        acts = ""
        if i == 0:
            acts = f'<div class="acts"><a class="btn" href="{"#" if tpl else "#contact"}">{cta} <span aria-hidden="true">→</span></a></div>'
        if i == len(S) - 1:
            works = '<a class="btn" href="#works">%s</a>' % E(c["worksLabel"]) if tpl else '<a class="btn" href="#s%d">%s</a>' % (len(S) - 1, E(c["sample"]["backLabel"]))
            acts = f'<div class="acts"><a class="btn fill" href="{"#" if tpl else "#contact"}">{cta} <span aria-hidden="true">→</span></a>{works}</div>'
        out.append(f'<section class="step{" on" if i == 0 else ""}" id="s{i+1}" {data}><div class="in"><p class="kick en">0{i+1} — {E(s["kick"])}</p><{tag}>{s["head"]}</{tag}><p class="lead">{lead}</p><p class="body">{body}</p>{acts}</div></section>')
    out.append('</div></div>')
    if tpl:
        out.append('{{WORKS}}<footer id="contact"><div style="flex:1 1 320px"><p class="big en">%s</p><p class="body">{{SHOP}}（{{AREA}}）</p></div>' % c["footerEn"])
        out.append('<p class="credit">※ICHIMAI.（イチマイ）が{{SHOP}}様にご提案するためのイメージページです。文章は仮のもので、公式の情報ではありません。%s{{IG_NOTE}}。検索には出ない限定ページで、ご不要でしたらすぐに削除いたします。</p></footer>' % c["imageNote"])
    else:
        out.append('<footer id="contact"><div style="flex:1 1 320px"><p class="big en">%s</p><p class="body">%s</p></div>' % (c["footerEn"], E(c["sample"]["footerBody"])))
        out.append('<p class="credit">※%sは架空のお店です。このページは、Web制作スタジオ ICHIMAI.（イチマイ）の制作見本です。%s。<br>こんなページを作りたいお店の方は、<a href="https://www.instagram.com/ichimai.studio/">Instagram @ichimai.studio</a> のDM、または <a href="https://ichimaistudio.github.io/ichimai.media/">ICHIMAI.のページ</a> からお気軽にどうぞ。</p></footer>' % (shop, c["imageNote"]))
    out.append(JS + "\n</body>\n</html>\n")
    return "\n".join(out)


def main():
    cfgp = pathlib.Path(sys.argv[1]).resolve()
    c = json.loads(cfgp.read_text(encoding="utf-8"))
    sd = ROOT / "sample" / c["sampleDir"]
    sd.mkdir(parents=True, exist_ok=True)
    (sd / "index.html").write_text(page(c, "sample"), encoding="utf-8")
    (cfgp.parent / "template.html").write_text(page(c, "tpl"), encoding="utf-8")
    print("OK", sd.relative_to(ROOT), (cfgp.parent / "template.html").relative_to(ROOT))


if __name__ == "__main__":
    main()
