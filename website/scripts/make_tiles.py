"""Render the square (1200x1200) and wide (1200x627) link tiles for the website toolbox.
Usage: python3 -I make_tiles.py <stock_over_time.json> <out_dir>  (then screenshot with headless Chrome)"""
import json, sys
d = json.load(open(sys.argv[1])); out = sys.argv[2]
years = d['years']; T = d['data']['0']['type']
ORDER = [0,1,2,8,9,3,4,5,6,7,10]
COL = ['#2c3b4d','#4f6680','#94a5b8','#5b4f45','#a3968a','#ffb162','#f2d2ab','#e3a089','#c8a27c','#a35139','#d4ccbc']
HL = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 40' preserveAspectRatio='none'%3E"
      "%3Cpath d='M3 9 C40 4 90 7 140 5 S190 6 197 8 L198 31 C160 35 110 33 70 36 S15 34 2 33 Z' fill='%23FFB162'/%3E%3C/svg%3E\")")

def chart(w, h):
    tot = [sum(T[c][i] for c in range(11)) for i in range(len(years))]
    ymax = 4_000_000; x0, x1 = years[0], 2023
    X = lambda y: (y - x0) / (x1 - x0) * w
    Y = lambda v: h - v / ymax * h
    base = [0]*len(years); paths = []
    for pos, c in enumerate(ORDER):
        top = [base[i] + T[c][i] for i in range(len(years))]
        pts = [f"{X(y):.1f},{Y(top[i]):.1f}" for i, y in enumerate(years)]
        pts += [f"{X(y):.1f},{Y(base[i]):.1f}" for i, y in reversed(list(enumerate(years)))]
        paths.append(f'<polygon points="{" ".join(pts)}" fill="{COL[pos]}" stroke="#eee9df" stroke-width="1.5"/>')
        base = top
    grid = ''.join(f'<line x1="0" x2="{w}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#c9c1b1" stroke-dasharray="4 6"/>' for v in (1e6, 2e6, 3e6))
    ticks = ''.join(f'<text x="{X(y):.1f}" y="{h+34}" text-anchor="{a}" font-size="22" fill="#4a5664">{y}</text>' for y, a in ((1991,'start'),(2023,'end')))
    return (f'<svg width="{w}" height="{h+44}" viewBox="0 0 {w} {h+44}" style="overflow:visible">{grid}{"".join(paths)}'
            f'<line x1="0" x2="{w}" y1="{h}" y2="{h}" stroke="#1b2632" stroke-width="3"/>{ticks}</svg>')

CSS = f"""@import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400..700&display=swap');
*{{box-sizing:border-box;margin:0}} html,body{{background:#eee9df;color:#1b2632;font-family:'Instrument Sans',sans-serif}}
.t{{position:relative;overflow:hidden;background:#eee9df}}
h1{{font-weight:500;letter-spacing:-.02em;line-height:1.04}}
.hl{{padding:0 .1em;margin:0 -.1em;background-image:{HL};background-repeat:no-repeat;background-size:100% 52%;background-position:0 92%}}
p{{color:#4a5664;font-weight:400}}
.btn{{position:absolute;display:inline-flex;align-items:center;gap:22px;background:#2c3b4d;color:#eee9df;font-weight:600;text-transform:uppercase;letter-spacing:.16em}}
.chart{{position:absolute}}"""
ARROW = '<svg width="46" height="16" viewBox="0 0 46 16"><path d="M0 8h44M37 1l7 7-7 7" fill="none" stroke="#eee9df" stroke-width="2.2"/></svg>'
HEAD = "NYC’s housing<br>stock, <span class=\"hl\">1991–2023</span>"
SUB = "Every Housing and Vacancy<br>Survey, by type of home"

sq = f"""<!DOCTYPE html><meta charset=utf-8><style>{CSS}
.t{{width:1200px;height:1200px}} h1{{position:absolute;left:74px;top:82px;font-size:96px}}
p{{position:absolute;left:74px;top:404px;font-size:30px;line-height:44px}}
.chart{{left:590px;top:418px}} .btn{{left:72px;top:1052px;height:76px;padding:0 34px;font-size:26px}}</style>
<div class=t><h1>{HEAD}</h1><p>{SUB}</p><div class=chart>{chart(550, 710)}</div><a class=btn>Explore the chart {ARROW}</a></div>"""

wide = f"""<!DOCTYPE html><meta charset=utf-8><style>{CSS}
.t{{width:1200px;height:627px}} h1{{position:absolute;left:64px;top:70px;font-size:78px}}
p{{position:absolute;left:64px;top:340px;font-size:26px;line-height:38px}}
.chart{{left:720px;top:96px}} .btn{{left:64px;top:500px;height:66px;padding:0 28px;font-size:22px}}</style>
<div class=t><h1>{HEAD}</h1><p>{SUB}</p><div class=chart>{chart(420, 430)}</div><a class=btn>Explore the chart {ARROW}</a></div>"""
open(f'{out}/square.html','w').write(sq); open(f'{out}/wide.html','w').write(wide)
