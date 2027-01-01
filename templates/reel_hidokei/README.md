# 影がまわり、灯りがひろがる家（r53 の作り方）
作業場所は /root/hidokei（この中のファイルをそのまま置き、tex・pv・fr・frh・ui・out のフォルダを作る）。
道具：pip install --break-system-packages bpy OpenEXR numba scipy opencv-python-headless
1. `templates/reel_kihako/` の oslquery.py・flick.py・tone.py・wood.osl、`templates/reel_kigumi/hinoki.osl`、`templates/reel_kukan/tex.py` を写す。`reel_kihako/scene.py` は base.py という名前で写す。tex.py と base.py の中の作業場所を /root/hidokei に直す → `python3 tex.py`（約1分）
2. scene.py … 四方が格子の家・板の屋根・ぐるりの縁側・12 の石・砂・苔の島。sand.osl … 砂紋（輪の幅は T、石の輪の大きさは RS）
3. anim.py … camt()＝カメラ（真上から正面へ）、sunt()＝日の向きと高さ、setup()＝灯り。砂に落ちる光は fan()。灯りからの長さ（r）で光を切り、外へひろげている
4. 下見：`bash pv.sh m 20 4 0:228:6 10` … 約1分で全体が見られる
5. 本番：`bash main.sh` … 0〜159コマは全部（80%・1枚 約29秒）、そこから先は等倍で4コマに1枚（約55秒）。描いたコマは飛ばす。STOP というファイルで止まる
6. `python3 uishot.py` → `python3 comp.py v.mp4`／`python3 coverscene.py out/cover.exr 24 100` → `python3 comp.py cover out/cover.exr cover.jpg`
使い回し：砂紋と石は、器・椅子・お菓子・道具などを真ん中に置いて真上から見る画にも使える。格子の光は、行灯・かご・すだれなど、すき間のある物なら何でも同じ作りでひろがる。
