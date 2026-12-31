# 一枚の和紙が立ち上がって、富士と初日の出になる（r51 の作り方。2027 の明朝と、干支のひつじを足した第2版）
作業場所は /root/nenga（この中のファイルをそのまま置き、tex・pv・fr・ui・out・font のフォルダを作る）。
道具：pip install --break-system-packages bpy OpenEXR numba scipy opencv-python-headless shapely fonttools brotli／font の中で npm i @fontsource/shippori-mincho @fontsource/shippori-mincho-b1 @fontsource/zen-kaku-gothic-new／`templates/reel_kihako/tone.py` を写す
1. `python3 tex.py` … 和紙の繊維・地合い・ちり（約30秒）
2. `python3 geo.py` … 一枚の紙を、切り込みと折り線で部品に分ける。山・雲・日・数字の形はここ。平らにすると、すき間なく一枚に戻る
3. `python3 ink.py` … 墨のことば、富士にしみる藍、金の切箔
4. anim.py … 動きの表。FD＝部品が起きる秒・角度・はやさ、CL＝雲、SF＝日が裏返る秒、CK＝カメラ、SK＝日の向き。紙は「根もとが先、先のほうが少し遅れる」ように曲がり、少し行きすぎてから止まる
5. scene.py … 材質（表は生成り、裏は朱）、黒い机、夜明けの空、日ざし。窓の影の動きは GBX
6. 下見：`python3 run.py pv/m 20 6 0:120:4` → `python3 view.py pv/m.jpg 330 10 pv/m/*.exr`
7. 本番：main.sh（動く所は80%の大きさで全部、ことばの所は2コマに1枚、止まった後は等倍で4コマに1枚。1枚 約33秒）。描いたコマは飛ばす。STOP というファイルで止まる
8. `python3 uishot.py` → `python3 comp.py v.mp4`／音は `python3 music.py out/bgm.wav`（紙の折れる音つき）
使い回し：geo.py の形とことばを替えると、季節のご挨拶・お店の案内状・メニューなど、紙が立ち上がる別の画になる。裏の色（SHU）と空の色（dawn）を替えるだけでも印象が変わる。
数字：geo.py の DF で書体を選ぶ（b1＝Shippori Mincho B1 の太字。ほかは DF=zen／noto／zo を付けて動かすと比べられる。その書体も npm で入れる）。細い所は 0.0045 太らせ、高さと底をそろえ、0 と 7 は底を平らに切って折り線につなぐ
ひつじ：sheep.py … 輪郭・毛の渦（CUR）・巻き角（horn）・場所（SX）・大きさ（SC）。丘Bの右の頂に、足もとでつながる。anim.py の ST0＝起きる秒、shang＝角度。待つ間は丘のうしろへ垂らして隠す（水平に寝かせると、丘のふちに切れ端のように見える）。顔と足のうすい藍は ink.py の FW、角の金は scene.py の GOLDF
確認：pk.py＝部品図、zoom.py 出力.exr 秒 倍率＝ひつじの大写し、prev.py 絵.exr 出力.jpg＝文字入りの1枚。別の干支にするときは、sheep.py の輪郭と毛・角を替える
