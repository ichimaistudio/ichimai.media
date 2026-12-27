# 眼鏡工房のページ（r42）の作り方
Blender の Python 版（`pip install --break-system-packages bpy scikit-image scipy`）で立体を描き、ページの文字を重ねる。W は作業フォルダ（リポジトリの外）。

1. `python3 geo.py W/geo` … 部品の形（数秒）
2. `python3 wallshot.py $PWD/wall.html W/wall.png` … レンズの向こうの大きな文字
3. `NOBLUR=1 python3 anim.py W W/pv 180 320 8 0 289 2` … 動きの下見（約2分）
4. `python3 anim.py W W/fr 864 1536 26 0 289 8 0`（最後の数字を 0〜7 と変えて8回。1回で全体を8コマおきに描くので、早い段階で全体を見られる。描いたコマは飛ばす）
5. `python3 cover.py W W/last.png 110 1080x1920 last` … 最後の静止画／`python3 cover.py W W/cover.png` … 表紙の絵
6. `python3 compose.py video W/fr W/last.png W/v.mp4 13.3`／`python3 compose.py cover W/cover.png cover.jpg`
7. 音は `tools/music.py`（合図の音は、ネジが締まる 7.47 秒と組み上がる 8.68 秒）を volume=0.45 で足す

- scene.py：材質（べっ甲・チタン・レンズ）と光。別の題材でもそのまま使える
- anim.py：時間ごとのカメラ・向き・部品の開き具合。`K((秒,値),…)` の表を直すだけで動きが変わる
- page.html：店名・見出し・ボタン・表紙の文字
