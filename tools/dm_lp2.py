"""営業DM用 提案ページ（作り込み版）。量産テンプレ（dm_lp.py）の代わりに使う。
使い方: python3 tools/dm_lp2.py <spec.json> p/<id>-<ランダム>/index.html
考え方：
  - お店の言葉・番地・業種の道具から「その店だけの仕掛け」を1つ決め、ページ全体をそれで通す。
    例）joch＝エイドステーション→ゼッケン（番地1527）とコース図／古着屋→値札タグ／立ち食いそば→券売機ボタン。
  - 色は 紙色・墨色・アクセント1色だけ。角丸カード・淡いグラデ・絵文字は使わない。
  - 灰色の写真枠は1つだけ（photo）。足りない所は文字組みと線で見せる。
  - 事実だけを書く。分からない値段・番地は [ ] のまま。効果・効能の言い方はしない。
spec.json の形は templates/dm_lp2_sample.json を参照。
"""
import json, sys, os, html
E = html.escape

def gf(jp, lat):
    fams = []
    for f in (jp, lat):
        if f and f not in fams: fams.append(f)
    W = {'Zen Kaku Gothic New': 'wght@400;700;900', 'Zen Old Mincho': 'wght@400;700;900', 'Shippori Mincho': 'wght@500;700;800',
         'Zen Maru Gothic': 'wght@400;700;900', 'Noto Serif JP': 'wght@400;700;900', 'M PLUS Rounded 1c': 'wght@400;700;800',
         'Cormorant Garamond': 'wght@500;600;700', 'Playfair Display': 'wght@500;700;900', 'Fraunces': 'wght@600;900',
         'Archivo Black': '', 'Dela Gothic One': '', 'DM Serif Display': '', 'Bebas Neue': '', 'Anton': '', 'Italiana': ''}
    q = '&'.join('family=' + f.replace(' ', '+') + (':' + W[f] if W.get(f) else '') for f in fams)
    return (f'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            f'<link href="https://fonts.googleapis.com/css2?{q}&display=swap" rel="stylesheet">')

DAYS = ['日', '月', '火', '水', '木', '金', '土']

def badge(b):
    if not b: return ''
    return (f'<div class="badge"><div class="bt"><span>{E(b.get("top",""))}</span><i></i></div>'
            f'<div class="bb">{E(b["big"])}</div><div class="bs">{E(b.get("bottom",""))}</div></div>')

def build(s):
    c = s['colors']; jp = s.get('jpFont', 'Zen Kaku Gothic New'); lat = s.get('latFont', 'Archivo Black')
    JP = f"'{jp}','Hiragino Sans','Yu Gothic',sans-serif"; LAT = f"'{lat}','Arial Black',sans-serif"
    o = []
    nav = ''.join(f'<a href="#s{i+1}">{E(n)}</a>' for i, n in enumerate(s.get('nav', [])))
    o.append(f'<header class="top wrap"><div class="logo"><span class="lt">{E(s["logo"])}</span>'
             + (f'<span class="lk">{E(s["logoSub"])}</span>' if s.get('logoSub') else '') +
             f'</div><nav>{nav}<a class="btn" href="#s1">{E(s["cta"])}</a></nav></header>')
    chips = ''.join(f'<span class="chip {k}">{E(t)}</span>' for t, k in s.get('chips', []))
    motif = s.get('motifSvg', '')
    o.append(f'''<section class="hero wrap"><div class="hl">
<div class="kick"><i></i>{E(s["kicker"])}</div>
<div class="word">{s["word"]}</div>
<h1>{s["h1"]}</h1>
<p class="lead">{s["lead"]}</p>
<div class="chips">{chips}</div></div>
<div class="hr">{motif}{badge(s.get("badge"))}</div></section>
<div class="tape" aria-hidden="true"></div>''')
    if s.get('photo'):
        o.append(f'<section class="wrap pad"><div class="photo">{E(s["photo"])}</div>'
                 f'<div class="cap"><span>{E(s.get("photoCap",""))}</span><span>{E(s.get("photoCap2",""))}</span></div></section>')
    n = 0
    sc = s.get('schedule')
    if sc:
        n += 1
        cells = ''.join(f'<div class="dh">{d}</div>' for d in DAYS)
        st = {i: 'on' for i in sc.get('open', [])}; st.update({i: 'some' for i in sc.get('some', [])})
        cells += ''.join(f'<div class="dc {st.get(i,"off")}">{"営業" if st.get(i)=="on" else (sc.get("someCell","たまに") if st.get(i)=="some" else "")}</div>' for i in range(7))
        legend = '<div class="lg"><span><i class="on"></i>営業日</span>' + ('<span><i class="some"></i>' + E(sc.get("someLabel","たまに営業")) + '</span>' if sc.get('some') else '') + '</div>'
        o.append(f'''<section class="alt" id="s{n}"><div class="wrap pad two">
<div class="tx"><div class="no">0{n} — {E(sc.get("label","SCHEDULE"))}</div><h2>{sc["h"]}</h2><p>{sc["p"]}</p>{legend}</div>
<div class="box"><div class="bh"><span class="hours">{E(sc["hours"])}</span><span class="muted">{E(sc.get("note",""))}</span></div>
<div class="week">{cells}</div></div></div></section>''')
    mn = s.get('menu')
    if mn:
        n += 1
        rows = ''.join(f'<div class="mr"><span class="mc">{E(a)}</span><span class="mn">{E(b)}</span><span class="mp">{E(p)}</span></div>' for a, b, p in mn['items'])
        o.append(f'''<section class="ink" id="s{n}"><div class="wrap pad">
<div class="mh"><div><div class="no">0{n} — {E(mn.get("label","MENU"))}</div><h2>{mn["h"]}</h2></div><div class="muted2">{E(mn.get("note","料金はお店の確認後に入ります"))}</div></div>
<div class="menu">{rows}</div></div></section>''')
    ac = s.get('access')
    if ac:
        n += 1
        rules = ''.join(f'<div class="rule"><span class="rn">0{i+1}</span><span>{r}</span></div>' for i, r in enumerate(ac.get('rules', [])))
        info = '<br>'.join(ac.get('info', []))
        mapsvg = ac.get('mapSvg', '')
        right = (f'<div class="box">{mapsvg}<div class="muted sm">{E(ac.get("mapNote","略図（イメージ）｜正確な位置は地図アプリでご確認ください"))}</div></div>' if mapsvg else '')
        o.append(f'''<section id="s{n}"><div class="wrap pad two">
<div class="tx"><div class="no">0{n} — {E(ac.get("label","ACCESS"))}</div><h2>{ac["h"]}</h2>{('<div class="rules">'+rules+'</div>') if rules else ''}<p class="info">{info}</p></div>
{right}</div></section>''')
    en = s['end']
    links = f'<a class="btn big" href="#s1">{E(en["b1"])}</a>' + (f'<a class="btn ghost big" href="#">{E(en["b2"])}</a>' if en.get('b2') else '')
    o.append(f'''<section class="end"><div class="wrap pad"><div class="word endw">{en["word"]}</div><p class="endl">{en["line"]}</p><div class="links">{links}</div></div></section>
<footer>ご提案用イメージ（写真・文章・料金は仮のものです）｜制作：ICHIMAI.</footer>''')
    A, P1, P2, K, M = c['accent'], c['paper'], c['paper2'], c['ink'], c['muted']
    css = f"""
*{{box-sizing:border-box}} body{{margin:0;background:{P1};color:{K};font-family:{JP};font-feature-settings:'palt';-webkit-font-smoothing:antialiased;line-height:1.8;word-break:auto-phrase}}
a{{color:inherit}} h1,h2,p{{margin:0}} .wrap{{width:100%;max-width:1120px;margin:0 auto;padding-left:22px;padding-right:22px}} .pad{{padding-top:64px;padding-bottom:64px}}
.top{{display:flex;justify-content:space-between;align-items:center;gap:16px;padding-top:16px;padding-bottom:16px}}
.logo{{display:flex;align-items:baseline;gap:10px}} .lt{{font-family:{LAT};font-size:26px;letter-spacing:-.01em}} .lk{{font-size:11px;font-weight:700;letter-spacing:.2em;color:{M}}}
nav{{display:flex;align-items:center;gap:22px;font-size:14px;font-weight:700}} nav a{{text-decoration:none}} nav a:not(.btn){{display:none}}
.btn{{display:inline-block;text-decoration:none;background:{K};color:{P1};padding:13px 18px;font-weight:700;font-size:14px;min-height:44px}}
.btn.ghost{{background:transparent;color:{K};border:2px solid {K}}} .btn.big{{padding:17px 24px;font-size:15px}}
.hero{{display:grid;gap:36px;padding-top:18px;padding-bottom:56px;align-items:center}}
.kick{{display:flex;align-items:center;gap:10px;font-size:12px;font-weight:700;letter-spacing:.16em}} .kick i{{width:28px;height:3px;background:{A}}}
.hl{{display:flex;flex-direction:column;gap:18px}}
.word{{font-family:{LAT};font-size:clamp(58px,15vw,104px);line-height:.9;letter-spacing:-.03em}}
h1{{font-size:clamp(24px,6.4vw,40px);line-height:1.45;font-weight:900;letter-spacing:.02em;text-wrap:pretty}}
.lead{{font-size:15px;line-height:1.95;max-width:30em;text-wrap:pretty}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;font-weight:700;font-size:13px}} .chip{{border:2px solid {K};padding:8px 12px}} .chip.dashed{{border-style:dashed}} .chip.ink{{background:{K};color:{P1};font-family:{LAT};letter-spacing:.06em}}
.hr{{display:flex;flex-direction:column;gap:18px;align-items:flex-start}} .hr svg{{width:100%;max-width:520px;height:auto;display:block}}
.badge{{background:#fff;border:3px solid {K};box-shadow:7px 7px 0 {K};transform:rotate(-2deg);padding:14px 18px;display:flex;flex-direction:column;gap:2px;min-width:200px}}
.bt{{display:flex;justify-content:space-between;align-items:center;gap:12px;font-family:{LAT};font-size:11px;letter-spacing:.16em}} .bt i{{width:11px;height:11px;border-radius:50%;border:2px solid {K}}}
.bb{{font-family:{LAT};font-size:64px;line-height:1;color:{A};letter-spacing:-.02em}} .bs{{font-size:12px;font-weight:700;letter-spacing:.06em}}
.tape{{height:26px;background:repeating-linear-gradient(-45deg,{A} 0 18px,{P1} 18px 36px)}}
.photo{{width:100%;aspect-ratio:16/10;background:{P2};display:flex;align-items:center;justify-content:center;color:{M};font-size:14px;font-weight:700;text-align:center;padding:20px}}
.cap{{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:12px;font-size:12px;color:{M};font-weight:700;letter-spacing:.08em}}
.alt{{background:{P2}}} .two{{display:grid;gap:40px;align-items:start}} .tx{{display:flex;flex-direction:column;gap:16px}}
.no{{font-family:{LAT};font-size:13px;letter-spacing:.2em;color:{M}}} h2{{font-size:clamp(24px,5.6vw,34px);line-height:1.45;font-weight:900}}
.tx p{{font-size:15px;line-height:1.95;text-wrap:pretty}} .muted{{color:{M};font-size:13px;font-weight:700}} .sm{{font-size:12px;margin-top:10px}}
.lg{{display:flex;gap:18px;flex-wrap:wrap;font-size:13px;font-weight:700}} .lg span{{display:flex;align-items:center;gap:8px}} .lg i{{width:18px;height:18px;display:inline-block}} .lg i.on{{background:{K}}} .lg i.some{{border:2px dashed {K}}}
.box{{background:#fff;border:3px solid {K};padding:18px;display:flex;flex-direction:column;gap:12px}} .bh{{display:flex;justify-content:space-between;align-items:baseline;gap:10px;flex-wrap:wrap}}
.hours{{font-family:{LAT};font-size:22px;letter-spacing:.02em}}
.week{{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:5px}} .dh{{text-align:center;font-weight:700;font-size:13px;color:{M}}}
.dc{{height:64px;display:flex;align-items:flex-end;justify-content:center;padding-bottom:8px;font-size:10px;font-weight:700;letter-spacing:0}} .dc.on{{background:{K};color:{P1}}} .dc.some{{outline:2px dashed {K};outline-offset:-4px}} .dc.off{{background:{P2}}}
.ink{{background:{K};color:{P1}}} .ink .no,.muted2{{color:#B8B3A7;font-size:13px}} .mh{{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:26px}}
.menu{{border-top:2px solid {P1};border-bottom:2px solid {P1}}} .mr{{display:grid;grid-template-columns:88px 1fr auto;gap:14px;align-items:center;padding:20px 0;border-top:1px solid #4D4A45}} .mr:first-child{{border-top:0}}
.mc{{font-family:{LAT};font-size:11px;letter-spacing:.14em;color:#B8B3A7}} .mn{{font-size:19px;font-weight:900;line-height:1.5}} .mp{{font-family:{LAT};font-size:16px}}
.rules{{border-top:2px solid {K};border-bottom:2px solid {K}}} .rule{{display:grid;grid-template-columns:44px 1fr;gap:12px;padding:16px 0;border-top:1px solid {K};font-weight:700;font-size:15px;line-height:1.8}} .rule:first-child{{border-top:0}} .rn{{font-family:{LAT};font-size:22px;color:{A};line-height:1.3}}
.info{{font-size:14px;line-height:2}} .box svg{{width:100%;height:auto;display:block}}
.end{{border-top:3px solid {K}}} .endw{{font-size:clamp(44px,12vw,76px)}} .endl{{margin:18px 0 24px;font-size:16px;font-weight:700}} .links{{display:flex;flex-wrap:wrap;gap:12px}}
footer{{background:{K};color:#B8B3A7;font-size:11px;padding:16px 22px}}
@media (min-width:860px){{ nav a:not(.btn){{display:inline}} .hero{{grid-template-columns:1fr 1fr;padding-top:40px;padding-bottom:80px}} .two{{grid-template-columns:1fr 1fr;gap:56px}} .pad{{padding-top:88px;padding-bottom:88px}} .photo{{aspect-ratio:21/9}} .mr{{grid-template-columns:140px 1fr auto}} .mn{{font-size:24px}} .wrap{{padding-left:48px;padding-right:48px}} }}
"""
    title = f'{s["name"]}様 ホームページのご提案イメージ｜ICHIMAI.'
    return f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{E(title)}</title><meta property="og:title" content="{E(title)}">
{gf(jp, lat)}<style>{css}</style></head><body>{"".join(o)}</body></html>'''

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    open(out, 'w').write(build(spec))
    print('wrote', out)
