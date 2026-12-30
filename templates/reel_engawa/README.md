# 苔の庭で、縁側を引き出す家（r49 の作り方）
作業場所は /root/engawa（この中のファイルをそのまま置き、tex・pv・fr・ui・out のフォルダを作る）。
道具：pip install --break-system-packages bpy OpenEXR numba scipy opencv-python-headless
1. `templates/reel_kihako/` の oslquery.py・flick.py・tone.py、`templates/reel_kigumi/hinoki.osl`、`templates/reel_kukan/tex.py`（中の /root/kukan を /root/engawa に直す）を写す → `python3 tex.py`（約1分）
2. scene.py … 家（reel_kihako の家を、横に長い丸太から切り出した木目に変えたもの）。deck.py … 縁側・庇・座布団。garden.py … 苔・胞子の柄・霧の木立。sky.py … 光と空
3. anim.py … 動きの表。CK＝カメラ、pull()＝縁側、setup()＝戸・庇・座布団、day()＝日の向き
4. 下見：`python3 still.py 40 6 0,1.3,3,5 pv/a`（1枚 約15秒）／`python3 run.py pv/m 20 4 0:171:5` → `python3 sheet.py pv/m pv/m.jpg 12`
5. 本番：`THR=.04 python3 run.py fr 80 6 0:132:12,6:132:12,3:132:6,1:132:3,2:132:3`（1枚 約50秒）→ `THR=.03 python3 run.py fr 100 10 132:226:4`（止まりかけた後は4コマに1枚。間は comp.py が作る）。描いたコマは飛ばす。STOP というファイルで止まる
6. `python3 uishot.py` → `python3 comp.py v.mp4`／`python3 coverscene.py` → `python3 comp.py cover out/cover.exr cover.jpg`
使い回し：garden.py の苔と霧の木立は、家のほかの物（器・椅子・道具・お菓子）を置く庭としてそのまま使える。胞子の柄は多いと赤い草原に見えるので、苔のかたまりの5〜10%まで。
