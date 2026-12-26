"""スクロールで動く型（連続画像を使う型）の、見本とご提案ページを作る共通の道具。各 build.py から呼ばれる。
書体は、そのページで使う文字だけを読み込む（スマホで軽くするため）。"""
import html, json, pathlib, re, subprocess, sys, urllib.parse
from build import run, ROOT


def slim_font(path):
    s = path.read_text(encoding="utf-8")
    body = re.sub(r"<style.*?</style>|<title>.*?</title>|<script.*?</script>", "", s, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", "", body)) + "0123456789"
    q = urllib.parse.quote("".join(sorted(set(text) - set("\n\r\t "))), safe="")
    s = s.replace("&display=swap", "&display=swap&amp;text=" + q, 1)
    path.write_text(s, encoding="utf-8")


def main(here, doc):
    if len(sys.argv) != 2:
        sys.exit(doc)
    if sys.argv[1] == "--sample":
        subprocess.run([sys.executable, str(here.parent / "_engine/pair.py"), str(here)], check=True)
        slim_font(ROOT / "sample" / json.loads((here / "config.json").read_text(encoding="utf-8"))["sampleDir"] / "index.html")
    else:
        run(here, sys.argv[1])
        slim_font(ROOT / "p" / json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))["id"] / "index.html")
