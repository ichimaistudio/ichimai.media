# 業種ごとの型（動くLP）

ご提案ページは、業種に型があれば必ず型で作る（2026-12-24 あろんさん「業種が同じであればそのLPを使ってください」）。

どの業種にどの型を使うかは `tpl/index.json`（shops の category → フォルダ）で確かめる。

| category | 型 | 見本 |
|---|---|---|
| 工務店・リフォーム | `tpl/koumuten/build.py` | sample/kinowa/ |
| 小さな宿・ペンション／小さな宿・ゲストハウス | `tpl/yado/build.py` | sample/soyogi/ |
| 写真スタジオ | `tpl/photo/build.py` | sample/hidamari/ |
| ピラティス・ヨガ | `tpl/pilates/build.py` | sample/nagi/ |

使い方：`python3 tpl/<フォルダ>/build.py shop.json`（shop.json の形は `tpl/_engine/build.py` の説明）。
表に無い業種（パーソナルジム・外構・ペット・整体・エステなど）は、まだ型が無いので今までどおり1件ずつ作る。
tpl/ の中は営業タスクから直さない。
