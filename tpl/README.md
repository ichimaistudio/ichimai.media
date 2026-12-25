# 業種ごとの型（動くLP）

ご提案ページは、業種に型があれば必ず型で作る（2026-12-24 あろんさん「業種が同じであればそのLPを使ってください」）。
どの業種にどの型を使うかは `tpl/index.json`（shops の category → フォルダ）で確かめる。

| category | 型 | 見せ方 | 見本 |
|---|---|---|---|
| 工務店・リフォーム | `tpl/koumuten-v2/build.py` | 平面図の線が立ち上がり、家が1本ずつ組まれて灯りがともる | sample/kinowa-v2/ |
| 小さな宿・ペンション／小さな宿・ゲストハウス | `tpl/yado/build.py` | 朝から夜までの1日（時計が進み、写真が移り変わる） | sample/soyogi/ |
| 写真スタジオ | `tpl/photo/build.py` | 1枚の写真ができるまで（ピント→シャッター→プリント→額装） | sample/hidamari/ |
| ピラティス・ヨガ | `tpl/pilates/build.py` | スクロールで人の動きと呼吸の円が動く | sample/nagi/ |

使い方：`python3 tpl/<フォルダ>/build.py shop.json`（shop.json の形は `tpl/_engine/build.py` の説明）。
表に無い業種（パーソナルジム・外構・ペット・整体・エステなど）は、まだ型が無いので今までどおり1件ずつ作る。
tpl/ の中は営業タスクから直さない。型を直すときは tpl/<業種>/src.html と config.json を直し、`python3 tpl/_engine/pair.py tpl/<業種>` で見本と型を作り直す。
`tpl/koumuten-v2` を直したときは、pair.py の代わりに `python3 tpl/koumuten-v2/build.py --sample` で作り直す（使う文字だけの軽い書体も一緒に作るため）。
前の型 `tpl/koumuten` と見本 `sample/kinowa` は、作成済みのページが画像を使っているので残す。
