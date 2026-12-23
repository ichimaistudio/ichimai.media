#!/usr/bin/env python3
"""写真スタジオの型（1枚の写真ができるまで：ファインダー→ピント→シャッター→プリント→額装）。
使い方:  python3 tpl/photo/build.py shop.json
shop.json の形と決まりは tpl/_engine/build.py の説明のとおり（cta を省くと「撮影を予約する」）。
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "_engine"))
import build as engine
engine.run(pathlib.Path(__file__).resolve().parent, sys.argv[1])
