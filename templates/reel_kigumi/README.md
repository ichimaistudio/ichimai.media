# 柱と梁が組み合わさるところの大写し（r48 の作り方）
作業場所は /root/kigumi（この中のファイルをそのまま置き、tex・pv・fr・ui・out のフォルダを作る）。
道具：pip install --break-system-packages bpy OpenEXR numba scipy opencv-python-headless
1. `templates/reel_kihako/` の oslquery.py・flick.py・tone.py と、`templates/reel_kukan/tex.py`（中の /root/kukan を /root/kigumi に直す）を写す → `python3 tex.py`（約1分）→ `python3 ink.py`（墨の線と番付）
2. hinoki.osl … 桧の木目（年輪・導管・木口・節）。部品ごとに軸の向き AX と、丸太の中の位置 PX・PZ を渡す。大写しに耐える
3. scene.py … 柱・梁・小梁・桁・栓の形（穴は本当にくり抜いてある）と材質。1 = 柱の太さ
4. anim.py … 動きの表。BEAM・KEY・JOIST・TOP・PEG＝部品のずれ（秒, 量, 動き方）、CK＝カメラ、lights()＝日の向きとたる木の影、FL＝木くず
5. `python3 run.py pv/m 20 3 0:171:3` → `python3 sheet.py pv/m pv/m.jpg 12` … 全体の下見（約1分）
6. `python3 run.py fr 80 8 0:160:8,4:160:8,2:160:4,1:160:2` … 動く所（80%の大きさ・1枚 45〜55秒）／`python3 run.py fr 100 8 159:229:3` … 止まった後（3コマに1枚。間は comp.py が作る）
   描いたコマは飛ばす。STOP というファイルで止まる
7. `python3 uishot.py` → `python3 comp.py v.mp4`／`python3 coverscene.py out/cover.exr 100 24 1.5` → `python3 comp.py cover out/cover.exr cover.jpg`
使い回し：coverscene.py のように setm() で部品を好きな所に置き、cams() で寄れば、別の大写しになる（蟻の仕口を真上から、栓の頭、墨の線など）。日の色と高さは lights() の sunset。
