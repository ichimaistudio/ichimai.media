#!/usr/bin/env python3
"""写真スタジオのご提案ページ（同じ椅子の上で、年が進んでいく）を作る。

使い方:  python3 tpl/photo-v2/build.py shop.json     … お店ごとのご提案ページ p/<id>/index.html
         python3 tpl/photo-v2/build.py --sample      … src.html を直したあと、見本と template.html を作り直す
shop.json の形は tpl/_engine/build.py の説明と同じ。
"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_engine"))
from slim import main
main(HERE, __doc__)
