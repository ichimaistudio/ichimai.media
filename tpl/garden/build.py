#!/usr/bin/env python3
"""外構・造園のご提案ページ（更地に石が並び、木が育って四季がめぐる）を作る。

使い方:  python3 tpl/garden/build.py shop.json     … お店ごとのご提案ページ p/<id>/index.html
         python3 tpl/garden/build.py --sample      … src.html を直したあと、見本と template.html を作り直す
shop.json の形は tpl/_engine/build.py の説明と同じ。
"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_engine"))
from slim import main
main(HERE, __doc__)
