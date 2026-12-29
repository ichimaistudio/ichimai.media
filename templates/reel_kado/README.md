# 大晦日の夕暮れから元日の朝へ、同じ入口のまま年が明ける（r45 の作り方）
作業場所は /root/kado（この中のファイルをそのまま置き、tex・out・ui・st・ev・nt・mo・sw・pv のフォルダを作る）。
道具：pip install --break-system-packages bpy OpenEXR numba scipy opencv-python-headless
1. `templates/reel_kukan/tex.py` を /root/kado で動かす … 土壁・石・木の模様（約1分）。noren_tex.py … のれんの染め文字（noren.html の文字を変えれば、別のことばになる）
2. scene.py … 店の入口（土壁・格子戸・のき・石だたみ・提灯・門松・のれん・雪）。noren(t,hang,wind,amp,色)＝のれんのゆれと巻き上げ、snow(u)＝雪の積もり具合、lights(...)＝灯りごとの明るさ
3. gobo.py … 朝日の向き、向かいの家なみの影（光が上から下りてくる）、枝の影
4. tl.py … 時間の表。のれん・灯り・雪・日の出の始まりと終わりは、全部ここ
5. seq.py 倍率 秒,秒 範囲 … 小さく描いて確かめる。chk.py … のれんが戸の格子に当たっていないか
6. run.py … 本番（粗い間隔から埋める。描いたコマは飛ばす。約3時間）。ev＝夕方ののれんの所だけ、nt＝夜と雪、mo＝朝日、sw＝最後のゆれ、st＝灯りごとの1枚絵
7. ui.py … 文字を透明の絵にする。`python3 comp.py 0 336 v.mp4` … 重ね合わせ・降る雪・きらめき・時計（約4分）。`python3 comp.py - 0,30 フォルダ` … 静止画の確認。cover.py … 表紙

軽い見本への使い回し：季節やお店を変えるなら、のれんの色と文字（clothmat・noren.html）、灯りの倍率（tl.py の L）、空の色（comp.py の bg）を変える。雪を使わないときは snow(0) のまま。
