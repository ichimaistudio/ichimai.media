# さかさまの椅子から始まる、写真スタジオのページ（r50 の作り方）
作業場所は /root/shashin（この中のファイルをそのまま置き、tex・pv・frm・tex2・glm・ui・out のフォルダを作る）。
道具：pip install --break-system-packages bpy OpenEXR numba scipy opencv-python-headless
1. `templates/reel_kihako/` の oslquery.py・flick.py・tone.py、`templates/reel_kigumi/hinoki.osl`、`templates/reel_kukan/tex.py`（中の /root/kukan を /root/shashin に直す）を写す → `python3 tex.py`（約1分）
2. scene.py … 5つの椅子（chair_oak・chair_spin・chair_soft・stool・chair_kid）、背景紙（sheetv＝形、色は PC）、窓、部屋。`bar()` は曲げ木・丸棒・板を芯の線と太さだけで作れる（木目は部品に沿う）ので、ほかの家具にも使える
3. anim.py … 動きの表。TD＝紙が落ち始める秒、HOP＝椅子のとび移り（紙の巻きが足もとを通る瞬間に合わせてある）、CK＝カメラ、FLIP＝上下が返る秒、day()＝日の向き
4. vcam.py … 木の写真機を、うしろから。すりガラスには、先に描いた写真室の絵（tex2）を上下左右さかさまで映す
5. 下見：`python3 still.py 20 6 0,0.2,0.4,… pv/m`（1枚 約2秒）→ `python3 sheet.py pv/s.jpg 190 12 pv/m*.jpg`
6. 本番（main.sh）：先に大きな間隔で描いて全体を見る。`run.py tex tex2 80 6 0:63` → `run.py gl glm 80 6 0:63` → `run.py st frm 80 6 56:276` → `run.py st frm 100 10 276:346:4`（日ざしが動くだけの所は4コマに1枚。間は comp.py が作る）。1枚 17〜35秒。描いたコマは飛ばす。STOP というファイルで止まる
7. `python3 uishot.py` → `python3 comp.py v.mp4`／`python3 coverscene.py` → `python3 comp.py cover out/cover.exr cover.jpg`
使い回し：紙の色（PC）と椅子を替えるだけで別の画になる。椅子のかわりに、商品・器・花・鞄を置いてもよい。
