# 提案ページ（作り込み版）の作り方 — tools/dm_lp2.py

量産テンプレ（dm_lp.py）は使わない。1店ずつ `spec.json` を書き、`python3 tools/dm_lp2.py spec.json p/<id>-<ランダム>/index.html` で作る。
見本：`templates/dm_lp2_sample.json`（joch）。

## 1. 先に決めること：「その店だけの仕掛け」を1つ
お店の言葉・店名・番地・業種の道具から1つ選び、`word`（大きな英字）・`badge`・`motifSvg`・各見出しの言い回しを全部それで通す。

| お店の手がかり | 仕掛けの例 |
|---|---|
| 「補給所」「エイドステーション」 | ゼッケン（番地）＋コース図、メニュー＝補給メニュー |
| 古着・雑貨 | 値札タグ（badge＝値札）、メニュー＝ラック |
| 立ち食いそば・定食 | 券売機ボタン風のメニュー、badge＝食券 |
| フードトラック | ナンバープレート、出店場所の地図 |
| パン屋 | 焼き上がり時刻の表、badge＝ベーカリーの紙袋スタンプ |
| ネイル・まつげ・エステ | 予約カード（来店日を書くカード）、施術の手順を番号で |
| 花屋 | 花札・タグ、季節の暦 |
| 珈琲・焙煎 | 焙煎度のスケール、豆袋のラベル |
| 宿 | 鍵札（ルームキー）、チェックイン時刻 |

番地・開店年・席数・駅からの分数など、**本当の数字**はbadgeの大きな数字に向いている（joch＝1527）。

## 2. 見た目のルール
- 色は `paper`・`paper2`・`ink`・`muted`・`accent` の5つだけ。アクセントは1色。白文字を載せるなら濃い色（コントラスト4.5以上）。
- 英字は `latFont`（Archivo Black / Bebas Neue / Anton / DM Serif Display / Playfair Display / Fraunces / Cormorant Garamond / Italiana から）、和文は `jpFont`（Zen Kaku Gothic New / Zen Old Mincho / Shippori Mincho / Zen Maru Gothic / Noto Serif JP / M PLUS Rounded 1c から）。業種の空気で選ぶ（和菓子なら明朝、フードトラックなら Anton など）。
- 角丸カード・淡いグラデ・絵文字・「〜のこと」見出しは使わない。
- 灰色の写真枠は `photo` の1つだけ。

## 3. 中身のルール（今までと同じ）
- 栃ナビ・Instagramプロフィールで確かめた事実だけ。新しい方（プロフィール）を優先。
- 値段・番地など分からない所は `[ ]`。効果・効能・ランキングの言い方はしない。
- 営業日は `schedule.open`（0=日〜6=土）と `schedule.some`（たまに営業）で曜日だけ示す。具体的な日付は作らない。「第2・第4火曜は休み」のような曜日は `some` に入れ、`someCell`（マスの短い文字、例「一部」）と `someLabel`（凡例）で言い換える。
- 地図は `access.mapSvg` に略図（事実のある部分だけ：「県道6号側から入る」など）。無ければ省く。

## 4. 確認
- `playwright` で390px幅と1280px幅を撮って、文字のはみ出し・重なりがないか見る。
- push 後に200を確認してからDMを送る。
