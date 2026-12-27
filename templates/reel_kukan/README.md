# 空っぽの部屋が、宿になるページ（r43 の作り方）
作業場所は /root/kukan（この中のファイルをそのまま置き、tex・out・an・st・rg・ui・f のフォルダを作る）。
道具：pip install --break-system-packages bpy OpenEXR numba scipy opencv-python-headless
1. tex.py … 土壁・モルタル・石・木の模様を計算で作る（写真は使わない・約1分）
2. cloth.py → soft.npz（寝具と掛け布の落ち方）、peb.py → peb.npz（玉砂利の転がり）
3. prev.py（光ごとの下見）、animprev.py（線と形の下見）。小さく描いて見た目を決める。sheet.py で並べて見る
4. animrun.py … 線が走り、形が立ち上がる82枚（1枚約75秒、8サンプル＋ノイズ除去）。clean.py と f56.py は仕上げの差し替え
5. statics.py data,D0,day,sun,step,bed,nic,alc,coveA,coveB,coveC,lamp,r_water,r_throw,r_peb … 光ごとの1枚絵（約4.5分/枚）と、湯・布・玉砂利の動く所だけの切り出し
6. ui.py … 数字・文字を透明の絵にする。comp.py 開始 終了 out.mp4 … 重ね合わせ（全345コマで約4分）。cover.py … 表紙
光は別々に描いて足しているので、灯る順番・明るさ・色・文字・時間は comp.py だけで変えられる（描き直し不要）。
