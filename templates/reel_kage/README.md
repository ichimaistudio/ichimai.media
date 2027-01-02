# レンズをのぞくと、小さな椅子の影が先に大きくなる（r55 の作り方）
作業場所は /root/kage（この中のファイルをそのまま置き、tex・pv・frm・ui・out のフォルダを作る）。
道具：pip install --break-system-packages bpy OpenEXR numba scipy opencv-python-headless
1. parts.py（材質と椅子の部品。reel_isu の scene.py の前半から作ったもの）はこのフォルダにある。`templates/reel_kihako/` の oslquery.py・flick.py・tone.py、`templates/reel_kigumi/hinoki.osl`、`templates/reel_isu/sheet.py` を写す
2. `python3 tex.py`（壁と床のむら・凹凸の絵。約10秒）→ `python3 bake.py`（レンズの板の木目の絵。約2分）
3. scene.py … 真ちゅうのレンズ（lathe()＝ろくろのように回した形、knr()＝すべり止めの刻み、iris(h)＝14枚の羽根。h は穴の半径）、漆喰の壁、白い板の床、赤い小さな椅子、窓の形の光（GW・GH・GR・GBARS）
   影だけの椅子：SDW はカメラに映らず、影だけを落とす。日の光を2つに分け、壁と床には SDW の影、椅子には椅子自身の影が落ちるように、灯りごとに相手を決めている（light() の rec・blk）
4. anim.py … 動きの表。hole(t)＝羽根のひらき、HP＝椅子がとぶ時刻と高さ、SG＝影の大きさ（.613 で赤い椅子と同じ）、CK＝カメラ
5. 下見：`python3 run.py mv 20 6 0:200:4` → `python3 view.py mv/*.exr` → `python3 sheet.py pv/m.jpg 190 10 mv/*.jpg`（1枚 約2秒）。カメラの速さは `python3 spd.py`
6. 本番：`bash main.sh`（80%・7サンプルで、レンズ 1枚 約40秒、部屋 約25秒。止まりかけた後は等倍で3コマに1枚 約50秒）。描いたコマは飛ばす。STOP というファイルで止まる
7. `python3 uishot.py` → `python3 comp.py v.mp4`／`python3 coverscene.py` → `python3 comp.py cover out/cover.exr cover.jpg`
使い回し：影だけ別の形にする、という見せ方はほかの物でもできる（つぼみの影が花、苗の影が木、積み木の影が家 など）。レンズは「何かをのぞいて中へ入る」始まりに使える。
