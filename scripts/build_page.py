"""Write site/index.html: template.html with data/stock_over_time.json inlined.
Run: python scripts/build_page.py [template] [data json] [output]"""
import sys
t, d, o = (sys.argv[1:] + ['template.html', 'data/stock_over_time.json', 'site/index.html'][len(sys.argv) - 1:])[:3]
open(o, 'w', encoding='utf-8').write(open(t, encoding='utf-8').read().replace('/*DATA*/null', open(d).read().strip()))
print('wrote', o)
