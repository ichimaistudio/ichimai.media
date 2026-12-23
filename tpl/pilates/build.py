#!/usr/bin/env python3
"""ピラティス・ヨガの型（部屋にマット・マシンが置かれて整っていく）。
使い方:  python3 tpl/pilates/build.py shop.json
shop.json の形と決まりは tpl/_engine/build.py の説明のとおり（cta を省くと「体験レッスンを予約する」）。
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "_engine"))
import build as engine
engine.run(pathlib.Path(__file__).resolve().parent, sys.argv[1])
