#!/usr/bin/env python3
"""工務店・リフォームのご提案ページ v2（図面の線が立ち上がり、家が1本ずつ組まれて灯りがともる）を作る。

使い方:  python3 tpl/koumuten-v2/build.py shop.json     … お店ごとのご提案ページ p/<id>/index.html
         python3 tpl/koumuten-v2/build.py --sample      … src.html を直したあと、見本と template.html を作り直す
shop.json の形は tpl/_engine/build.py の説明と同じ（今までの型と同じ項目）。
書体は、そのページで使う文字だけを読み込む（スマホで軽くするため）。
"""
import html, json, pathlib, re, subprocess, sys, urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "_engine"))
FONT = "family=Shippori+Mincho:wght@500;700&display=swap"


def slim_font(path):
    s = path.read_text(encoding="utf-8")
    body = re.sub(r"<style.*?</style>|<title>.*?</title>", "", s, flags=re.S)
    script = "".join(re.findall(r"<script>(.*?)</script>", body, flags=re.S))
    text = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<script.*?</script>", "", body, flags=re.S)))
    text += "".join(re.findall(r"'([^']*[\u3040-\u9fff][^']*)'", script)) + "0123456789,"
    chars = "".join(sorted(set(text) - set("\n\r\t ")))
    s = s.replace(FONT, FONT + "&amp;text=" + urllib.parse.quote(chars, safe=""), 1)
    path.write_text(s, encoding="utf-8")


if len(sys.argv) != 2:
    sys.exit(__doc__)
if sys.argv[1] == "--sample":
    subprocess.run([sys.executable, str(HERE.parent / "_engine/pair.py"), str(HERE)], check=True)
    cfg = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
    slim_font(ROOT / "sample" / cfg["sampleDir"] / "index.html")
else:
    from build import run
    run(HERE, sys.argv[1])
    pid = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))["id"]
    slim_font(ROOT / "p" / pid / "index.html")
