# 低い位置から見る、宿の灯り（r46 の作り方）
reel_kukan（r43）の部屋を、行灯の大写し → 水面すれすれまで離れるカメラで描き直したもの。
作業場所は /root/kukan。先に templates/reel_kukan/ の中身をすべて置き、tex・out・ui のフォルダを作って tex.py（1分）・cloth.py（4分）・peb.py（2分）を動かす。そのあと、このフォルダの中身を足す。
手桶と手ぬぐいの場所だけ変える：`sed -i 's/px,py=-1.18,-.12; ns=18/px,py=-1.00,-.26; ns=18/' scene.py`
1. `python3 pv2.py 0,1,2,3,5,7.4 25 8 q` → `python3 view.py out/q.jpg out/q*.exr` … 小さい下見（1枚6秒）
2. `python3 lowrun.py` … 本番（0〜4.5秒は80%の大きさで1枚約48秒、4.5秒からは4コマおきに100%で約98秒。描いたコマは飛ばす。STOP というファイルを置くと止まる）
3. `python3 lowui.py` … 文字の絵／`python3 lowcomp.py 0 999 out/v.mp4` … 重ね合わせ（約5分）。足りないコマは前後のコマの動きから作る
4. `python3 lowflick.py out/v.mp4` … 明るさの飛びの確認
5. `python3 lowcover.py out/cover.exr 36 100` → `python3 lowcovc.py` … 表紙
- low2.py：ON＝灯りがともる順番と秒、P0/P1/T0/T1/L0/L1＝カメラの始めと終わり。灯りの順番はコマに描き込むので、変えたら描き直し
- 行灯は、紙に影を落とさせず（visible_shadow=False）中の光を外へ出すと、まわりの石と壁が本物らしく照らされる
