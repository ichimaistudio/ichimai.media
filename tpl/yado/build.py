#!/usr/bin/env python3
"""小さな宿・ゲストハウス・ペンションの型（朝から夜までの1日を、時計と写真で見せる）。
使い方:  python3 tpl/yado/build.py shop.json
shop.json の形と決まりは tpl/_engine/build.py の説明のとおり（cta を省くと「空室を問い合わせる」）。
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "_engine"))
import build as engine
engine.run(pathlib.Path(__file__).resolve().parent, sys.argv[1])
