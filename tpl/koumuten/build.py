#!/usr/bin/env python3
"""工務店の「家が組み上がる」ご提案ページを、型（template.html）とお店ごとの JSON から作る。

使い方:  python3 tpl/koumuten/build.py shop.json
shop.json の形（文字はすべて、実際に開いて確かめたページにある事実だけ）:
{
  "id": "m-<shopのid>-<6桁hex>",          # 置き場所 p/<id>/index.html
  "shop": "株式会社〇〇工務店",             # 店名（ページに載っている表記）
  "shopEn": "",                             # 英字の屋号（ページに載っていれば。無ければ空）
  "area": "府中市",                         # 市区町村
  "catch": "〜〜〜",                        # 1画面目のキャッチ（8〜24字）
  "intro": "〜〜〜",                        # 紹介1文（20〜80字）
  "facts": [{"title": "〜", "body": "〜"}, ...3件],  # title 6〜24字 / body 20〜80字
  "cta": "家づくりを相談する",              # ボタンの文字（省略可）
  "igPosts": ["https://www.instagram.com/p/xxxx/", ...]  # 0〜3件。お店自身の公開投稿だけ
}
"""
import html, json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
TPL = (ROOT / "tpl/koumuten/template.html").read_text(encoding="utf-8")
IMG = "https://ichimaistudio.github.io/ichimai.media/sample/kinowa/img/"
NG = ["No.1", "ナンバーワン", "日本一", "業界最安", "必ず", "絶対", "人気", "〇〇", "【", "】", "{", "}", "lorem"]


def fail(msg):
    sys.exit("NG: " + msg)


def check(name, v, lo, hi):
    if not isinstance(v, str) or not (lo <= len(v) <= hi):
        fail(f"{name} の文字数は {lo}〜{hi} 字にしてください（今 {len(v) if isinstance(v, str) else '空'} 字）")
    for w in NG:
        if w in v:
            fail(f"{name} に使えない言葉「{w}」があります")
    return html.escape(v, quote=True)


def main():
    d = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    pid = d.get("id", "")
    if not re.fullmatch(r"m-[a-z0-9-]+-[0-9a-f]{6}", pid):
        fail("id は m-<shopのid>-<6桁hex> の形にしてください")
    facts = d.get("facts") or []
    if len(facts) != 3:
        fail("facts はちょうど3件にしてください")
    v = {
        "SHOP": check("shop", d.get("shop", ""), 2, 30),
        "SHOP_EN": html.escape(d.get("shopEn", "") or "")[:40],
        "AREA": check("area", d.get("area", ""), 2, 12),
        "CATCH": check("catch", d.get("catch", ""), 8, 24),
        "INTRO": check("intro", d.get("intro", ""), 20, 80),
        "CTA": check("cta", d.get("cta") or "家づくりを相談する", 4, 14),
        "IMG": IMG,
    }
    for i, f in enumerate(facts, 1):
        v[f"F{i}_TITLE"] = check(f"facts[{i}].title", f.get("title", ""), 6, 24)
        v[f"F{i}_BODY"] = check(f"facts[{i}].body", f.get("body", ""), 20, 80)
    posts = [p for p in (d.get("igPosts") or []) if re.fullmatch(r"https://www\.instagram\.com/(p|reel)/[A-Za-z0-9_-]+/?", p)][:3]
    out = TPL
    if posts:
        cards = "\n".join(
            f'<blockquote class="instagram-media" data-instgrm-permalink="{html.escape(p)}" data-instgrm-version="14"><a href="{html.escape(p)}">Instagramの投稿</a></blockquote>'
            for p in posts)
        v["WORKS"] = (f'<section class="works" id="works"><p class="kick en">Works</p><h2>施工事例</h2>'
                      f'<div class="ig">{cards}</div></section>\n<script async src="https://www.instagram.com/embed.js"></script>\n')
        v["IG_NOTE"] = "。施工事例はInstagram公式の埋め込み表示で、お写真の保存・複製はしていません"
    else:
        v["WORKS"] = ""
        v["IG_NOTE"] = ""
        out = out.replace('<a href="#works">施工事例</a>', "").replace('<a class="btn" href="#works">施工事例を見る</a>', "")
    for k, val in v.items():
        out = out.replace("{{" + k + "}}", val)
    left = re.findall(r"\{\{[A-Z0-9_]+\}\}", out)
    if left:
        fail("埋まっていない所があります: " + ", ".join(sorted(set(left))))
    dst = ROOT / "p" / pid / "index.html"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(out, encoding="utf-8")
    print("OK", dst.relative_to(ROOT), f"https://ichimaistudio.github.io/ichimai.media/p/{pid}/")


if __name__ == "__main__":
    main()
