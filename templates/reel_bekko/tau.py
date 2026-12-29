"""止まりぎわ。139 コマ目から40コマかけて、なめらかに止まる（コマ番号 → 時間表のコマ）"""
F0,F1=139,179
def tau(f):
    if f<=F0:return float(f)
    n=min(f,F1)-F0;return F0+n-n*n/80.
