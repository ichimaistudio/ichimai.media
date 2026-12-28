# 木のかたまりがひらいて、家になるページ（r44 の作り方）
作業場所は /root/kihako（この中のファイルをそのまま置き、tex・out・st2・sn2・an3・ui のフォルダを作る）。
道具：pip install --break-system-packages bpy OpenEXR numba scipy opencv-python-headless
1. `templates/reel_kukan/tex.py` を /root/kihako で動かす … 地面・石・壁の模様（約1分）
2. scene.py … 形・材質・光・庭木。wood.osl は「丸太から切り出した木」の模様で、部品がばらばらに動いても年輪が続いて見える（oslquery.py は bpy の pip 版に足りない部品の代わり）
3. anim.py … 動きの表。CK＝カメラ、setup(t)＝部品の動き（秒で書いてある）、day(t)＝日の傾き
4. `python3 mov.py /root/kihako/an3 100 8` … 0〜132コマ（動く所。1枚40〜45秒、約1時間40分）。大きな間隔から埋めるので、途中で全体を見られる。描いたコマは飛ばす
5. `python3 statics.py st up,fan,gd,dn,ev,sky` … 灯りごとの1枚絵（6枚・約10分）／`python3 statics.py sun` … 日が傾く49コマ（日差しだけ・約30分）
6. ui.py … 文字を透明の絵にする。`python3 comp.py 0 300 v.mp4` … 重ね合わせ（約3分）。flick.py … 連続したコマの明るさの差。cover.py … 表紙。look.py 0,12,… … 静止画の確認
灯る順番・明るさ・文字・長さは comp.py だけで直せる（描き直し不要）。

軽い見本への使い回し：カメラは anim.py の CK、木の部品は scene.py の box / prism。
- 柱と梁の大写し … cams() を柱（pd・pu）と胴差（mid）の角へ寄せ、部品を離した所から戻す動きにする
- 格子だけの大写し … lv00〜lv15 の回る所へ寄る。夜の灯りは L_up と L_fan
