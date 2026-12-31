# 海に見える板の間と、波の土壁（r52 の作り方）
作業場所は /root/nami（この中のファイルをそのまま置き、tex・pv・frm・ui・out のフォルダを作る）。
道具：pip install --break-system-packages bpy OpenEXR numba scipy opencv-python-headless
1. `templates/reel_kihako/` の tone.py・flick.py、`templates/reel_isu/view.py` を写す（中の作業場所を /root/nami に直す） → `python3 tex.py`（約1分）
2. geo.py … 形は全部、計算の高さだけで作る。floor_h＝手斧で彫った床（CX・CY が1打ちの大きさ、PW が板の幅）、wall_h＝くしで引いた波の壁（crest が波の線、P がくしの間かく）。波の線を替えれば、砂紋・山なみ・麦畑・布のひだにもなる
3. scene.py … 材質、戸、もやの空（山なみと朝日）、日ざし。壁の色は TINT
4. anim.py … 動きの表。KD＝戸のすき間（光が床を走る長さはこれで決まる）、KS＝日の向き（壁すれすれの -4 に近いほど波がくっきり、-15 で平らに見える）、KE＝日の高さ、CK＝カメラ
5. 下見：`MESHQ=2 python3 run.py pv/lo 20 8 0:222:6` → `python3 view.py pv/lo/*.exr` → `python3 strip.py pv/s.jpg 10 pv/lo/*.jpg`（全部で約1分）
6. 本番：`bash main.sh`（粗い間隔から順に埋める。描いたコマは飛ばす。STOP というファイルで止まる）。156コマから先は frmh に等倍で2コマに1枚、間は comp.py が作る
7. `python3 uishot.py` → `python3 comp.py v.mp4`／`python3 coverscene.py 100 40 out/cover.exr` → `CT=3.4 python3 comp.py cover out/cover.exr cover.jpg`
使い回し：動くのは戸・日・カメラだけなので、1枚が早い（80%の大きさ・8サンプルで約27秒）。壁の模様や色、日の向きを替えるだけで別の画になる。
