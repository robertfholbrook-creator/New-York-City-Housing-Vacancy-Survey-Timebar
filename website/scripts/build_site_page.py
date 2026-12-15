"""Turn the built chart (site/index.html) into the page for buildupstreamsolutions.com/nyc-housing-stock/.
Usage: python3 -I build_site_page.py <site/index.html> <out/index.html>"""
import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
URL = 'https://buildupstreamsolutions.com/nyc-housing-stock/'
# Social preview image: the 1200x627 rectangle, served from the site root's images/ folder (absolute https URL for LinkedIn)
IMG = 'https://buildupstreamsolutions.com/images/nyc-housing-stock-share.png'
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
<meta property="og:locale" content="en_US">
<meta property="og:image" content="{IMG}">
<meta property="og:image:secure_url" content="{IMG}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta property="og:image:alt" content="Stacked area chart of New York City's homes by type, 1991 to 2023">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="NYC's housing stock, 1991–2023">
<meta name="twitter:description" content="{DESC}">
<meta name="twitter:image" content="{IMG}">
<meta name="twitter:image:alt" content="Stacked area chart of New York City's homes by type, 1991 to 2023">
<link rel="preconnect" href="https://fonts.googleapis.com">'''
sub('<link rel="preconnect" href="https://fonts.googleapis.com">', meta)
# The "Suggest an improvement" box is part of template.html, so every version of the page has it.
open(sys.argv[2], 'w', encoding='utf-8', newline='\n').write(s)
