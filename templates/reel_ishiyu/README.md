# 石の湯船に、湯が満ちる（r54 の作り方）
作業場所は /root/ishiyu（この中のファイルをそのまま置き、tex・sim・pv・fr・ui・out のフォルダを作る）。
道具：pip install --break-system-packages bpy OpenEXR numba scipy opencv-python-headless
templates/reel_kihako/ の flick.py・tone.py を写す。
1. common.py … 湯船の形（Ri・Ro）、湯の高さの表（LV）、注ぎ口の場所と勢い
2. `python3 sim.py`（約50秒）… 湯の面のゆれ、水底の光の網、泡。1コマごとに sim/ に入る
   続けて `mkdir old_sim; cp sim/*.npz old_sim/` → `python3 simslow.py` … 水の中だけ波をゆっくり（0.24倍）にし、水から出るにつれてふつうの速さへ戻す（速さの表は slow.py）。下見の前に必ずここまで行う
3. `python3 geo.py`（約6秒）… 石の湯船（内側はのみ跡・縁は磨き・外は割れ面）と床。T＝湯でぬれる時刻
4. scene.py … 材質・窓・竹・日ざし・湯気・壁に映るゆらぎ。anim.py … カメラと時間の表
5. 下見：`bash pv.sh m 20 5 0:222:4 10`（約3分）／ `python3 run.py pv/b 50 7 0,48,98,215` → `python3 one.py pv/b.jpg pv/b/0000.exr,… 2.5`
6. 本番：`bash main.sh`（0〜109コマは76%・6サンプルで1枚 約43秒、110コマからは80%・7サンプルで約40秒。描いたコマは飛ばし、無いコマは前後から作れるが、水の中では形がくずれるので全部描く）
7. `python3 uishot.py` → `python3 comp.py out/v.mp4`／表紙は `python3 run.py cov 100 14 18` → `python3 comp.py cover cov/0018.exr cover.jpg`
しかけ：
- 水面が画面を横切るのは、カメラの手前の切り口（clip_start＝12cm）から光を追わせているから。切り口の下側は水の中、上側は外が見える
- 水底の光の網は、波の計算から光の曲がりを求めて1枚の絵にし、水の面を通る日ざしにだけ掛けている（影の光線に色を付ける）。ざらつかず、速い
- 石の色が変わる所は、形と一緒に計算した「ぬれる時刻」と今の時刻をくらべるだけ。時刻の表を変えれば、雨・打ち水・染み・焼き色にも使える
- 波は、ふつうの速さのままだと水の中で1コマごとに模様が変わり、せわしなく見える。全体をゆっくりにするなら slow.py の END を最後のコマにする
- マシンが途中で止まることがある。`bash main.sh` をもう一度動かせば続きから描く
