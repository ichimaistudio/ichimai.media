#!/usr/bin/env python3
"""パーソナルジムのご提案ページ（重りが1枚ずつはまり、バーがしなって持ち上がる）を作る。

使い方:  python3 tpl/gym/build.py shop.json     … お店ごとのご提案ページ p/<id>/index.html
         python3 tpl/gym/build.py --sample      … src.html を直したあと、見本と template.html を作り直す
shop.json の形は tpl/_engine/build.py の説明と同じ。
"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_engine"))
from slim import main
main(HERE, __doc__)
