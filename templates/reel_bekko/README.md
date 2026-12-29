# 日ざしを通すべっ甲柄の眼鏡（r47 の作り方）
眼鏡を漆喰の机に立て、窓の日ざしを動かす。枠を通った光が、色のついた影になって机に落ちる。作業場所は /root/bk（geo・geo2・lm・lm2・fr・fr2・pv・ui のフォルダを作る）。
`pip install --break-system-packages bpy scikit-image scipy embreex numba OpenEXR`
1. `templates/reel_megane/geo.py` を geo_base.py という名前で写し、`python3 geo_base.py /root/bk/geo` → `python3 geo2.py` … 大写し用の細かい枠と、中の色の層（枠を内側へ縮めた殻4枚。これで中の模様に奥行きが出る）
2. `python3 plaster.py` … 漆喰の面のでこぼこと色（その場で計算させると描く時間の8割を使うので、絵にしておく）
3. `python3 scene3.py pv/a 0,1.2,3,5.3 400 10` → `python3 tone.py pv/a.jpg pv/a*.exr` … 下見（1枚 約20秒。caus.py は order.py の順に本番を計算する）
4. `python3 caus.py &` と `python3 run.py &` … 本番。caus は机に落ちる色の光（1枚12〜25秒）、run はそれを待って描く。描いたコマは飛ばす。STOP というファイルで止まる
   止まりぎわ（140〜178コマ目）は `python3 caus2.py &` と `python3 run2.py &`（lm2・fr2 のフォルダへ）。時間表は tau.py。急に止まって見えるのを防ぐ
5. `python3 uishot.py` … 文字の絵／`python3 comp.py v.mp4` … 重ね合わせ／`python3 cover.py 4 40 fr/cover.exr` → `python3 comp.py cover fr/cover.exr cover.jpg`
- common.py：模様（pattern）・色の濃さ（S0,S1）・日の向き（AZ,EL）　light.py：窓の光の形と桟　cam.py：カメラ
- 日の向き・光の形を変えたら lm/ を消して計算し直す。カメラだけなら lm/ はそのまま使える
- 時間（CPU2個）：形・光・色の調整 約55分、光の計算 約1時間（描くのと並べて）、本番 1枚35〜60秒 × 199枚 約3時間、重ね合わせ 約1分
- 影の色は、日の光を1本ずつ枠とレンズに通して計算（caus.py）。本物の屈折（1.49）だと影がほとんど黒くなるので、枠だけ 1.14 に弱めてある
- 絵（光の地図）は、中身の書きかえでは反映されない。毎回新しい絵を作って差しかえる（scene3.py の swap）
- レンズは屈折を弱く（1.09）して、つやは表面の膜で足す。本物の値だと、ななめから見たとき筋に見える
- メモリは約5GB。光の計算は120万本ずつに分ける（まとめると止まる）
