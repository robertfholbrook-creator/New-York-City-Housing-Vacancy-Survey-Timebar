"""Turn the built chart (site/index.html) into the page for buildupstreamsolutions.com/nyc-housing-stock/.
Usage: python3 -I build_site_page.py <site/index.html> <out/index.html>"""
import re, sys
s = open(sys.argv[1]).read()
URL = 'https://buildupstreamsolutions.com/nyc-housing-stock/'
DESC = ("How New York City's housing stock has changed in every Housing and Vacancy Survey from 1991 to 2023, "
        "by type of home, building size and year built, citywide and by borough.")
def sub(old, new, count=1):
    global s
    assert old in s, old[:60]
    s = s.replace(old, new, count)
sub('<html lang="en">', '<html lang="en" data-theme="light">')
s = re.sub(r'<title>.*?</title>', '<title>NYC Housing Stock, 1991–2023 | Build Upstream Solutions</title>', s, count=1)
s = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', s, count=1)
meta = f'''<meta name="description" content="{DESC}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Build Upstream Solutions">
<meta property="og:title" content="NYC's housing stock, 1991–2023">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="https://buildupstreamsolutions.com/images/nyc-housing-stock-share.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta property="og:image:alt" content="Stacked area chart of New York City's homes by type, 1991 to 2023">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">'''
sub('<link rel="preconnect" href="https://fonts.googleapis.com">', meta)
css = ('.suggest{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px 32px;padding:24px;'
       'border:1px solid var(--rule);background:var(--raised)}.suggest h2{margin:0;font-size:20px;line-height:28px;font-weight:500}'
       '.suggest p{margin:8px 0 0;max-width:62ch;color:var(--ink2)}.suggest .link-btn{font-size:12px;line-height:16px;font-weight:600;'
       'letter-spacing:.14em;text-transform:uppercase;color:var(--ink);border:1px solid var(--ctl);padding:11px 18px;text-decoration:none;'
       'white-space:nowrap}.suggest .link-btn:hover{border-color:var(--ink)}\n</style>')
sub('</style>', css)
mail = 'mailto:rob@buildupstreamsolutions.com?subject=NYC%20housing%20stock%20chart%20suggestion'
box = f'''<section class="band">
<div class="wrap">
<section class="suggest" aria-labelledby="suggest-title">
  <div>
    <h2 id="suggest-title">Suggest an improvement</h2>
    <p>Spotted something wrong, or have an idea that would make this chart more useful? Send it to Build Upstream Solutions at <a href="{mail}">rob@buildupstreamsolutions.com</a>.</p>
  </div>
  <a class="link-btn" href="{mail}">Email a suggestion &rarr;</a>
</section>
</div>
</section>

<div id="tip"'''
sub('<div id="tip"', box)
open(sys.argv[2], 'w').write(s)
