#!/usr/bin/env python3
"""業種ごとに手で組んだページ（tpl/<業種>/src.html）から、見本と型を同時に作る道具。
  python3 tpl/_engine/pair.py tpl/<業種>
→ sample/<sampleDir>/index.html（架空の店の見本）と tpl/<業種>/template.html（お店ごとに入れ替える型）。

src.html の決まり:
  {{SHOP}} {{SHOP_EN}} {{AREA}} {{CATCH}} {{INTRO}} {{CTA}} {{F1_TITLE}} … {{F3_BODY}} {{IMG}} {{WORKS}} {{IG_NOTE}}
    … tpl/_engine/build.py が埋める所（見本では config.json の sample の値で埋める）
  <!--BAND-->   … 型ではご提案の帯、見本では何も出さない
  <!--CREDIT--> … 型ではご提案の注記、見本では制作見本の注記
  __MODE__      … 型では prop、見本では sample（body の class に使う）
"""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
E = html.escape

tdir = (ROOT / sys.argv[1]).resolve() if not pathlib.Path(sys.argv[1]).is_absolute() else pathlib.Path(sys.argv[1])
cfg = json.loads((tdir / "config.json").read_text(encoding="utf-8"))
src = (tdir / "src.html").read_text(encoding="utf-8")
smp = cfg["sample"]

band = ('<div class="band"><span class="bl">ICHIMAI. が{{SHOP}}様にご提案するためのイメージです（公式サイトではありません）</span>'
        '<span class="bs">ICHIMAI.がご提案するイメージです（公式サイトではありません）</span></div>')
credit_tpl = ('※ICHIMAI.（イチマイ）が{{SHOP}}様にご提案するためのイメージページです。文章は仮のもので、公式の情報ではありません。'
              + cfg["imageNote"] + '{{IG_NOTE}}。検索には出ない限定ページで、ご不要でしたらすぐに削除いたします。')
credit_smp = ('※' + E(smp["shop"]) + 'は架空のお店です。このページは、Web制作スタジオ ICHIMAI.（イチマイ）の制作見本です。' + cfg["imageNote"] + '。<br>'
              'こんなページを作りたいお店の方は、<a href="https://www.instagram.com/ichimai.studio/">Instagram @ichimai.studio</a> のDM、'
              'または <a href="https://ichimaistudio.github.io/ichimai.media/">ICHIMAI.のページ</a> からお気軽にどうぞ。')

tpl = src.replace("<!--BAND-->", band).replace("<!--CREDIT-->", credit_tpl).replace("__MODE__", "prop")
(tdir / "template.html").write_text(tpl, encoding="utf-8")

vals = {"SHOP": smp["shop"], "SHOP_EN": smp.get("shopEn", ""), "AREA": smp["area"], "CATCH": smp["catch"],
        "INTRO": smp["intro"], "CTA": cfg["ctaDefault"], "IMG": "img/", "WORKS": "", "IG_NOTE": ""}
for i, f in enumerate(smp["facts"], 1):
    vals[f"F{i}_TITLE"] = f["title"]
    vals[f"F{i}_BODY"] = f["body"]
out = src.replace("<!--BAND-->", "").replace("<!--CREDIT-->", credit_smp).replace("__MODE__", "sample")
out = out.replace('<meta name="robots" content="noindex,nofollow">', '<meta name="robots" content="noindex">')
out = re.sub(r"<title>.*?</title>", "<title>" + E(smp["shop"]) + "（制作見本）｜ICHIMAI.</title>", out, count=1)
# 見本には作品の埋め込みが無いので、作品へのリンクは外す
out = out.replace('<a class="btn" href="#works">%s</a>' % E(cfg["worksLabel"]), "")
out = re.sub(r'<a href="#works">[^<]*</a>', "", out)
for k, v in vals.items():
    out = out.replace("{{" + k + "}}", E(v) if k not in ("IMG", "WORKS", "IG_NOTE") else v)
left = re.findall(r"\{\{[A-Z0-9_]+\}\}", out)
if left:
    sys.exit("NG: 見本に埋まっていない所: " + ", ".join(sorted(set(left))))
dst = ROOT / "sample" / cfg["sampleDir"] / "index.html"
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(out, encoding="utf-8")
print("OK", dst.relative_to(ROOT), (tdir / "template.html").relative_to(ROOT))
