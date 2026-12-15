"""Download NYCHVS public use files (1991-2023) and tabulate weighted housing units by raw codes.

Output: data/hvs_1991_2017_rawcodes.csv, data/hvs_1999_rawcodes.csv and data/hvs_2021_2023_rawcodes.csv
        columns: file, boro, units, csr, yb, w   (w = sum of the housing-unit weight)
Run:    python scripts/extract_codes.py [data_dir]

Sources: https://www.nyc.gov/site/hpd/about/research.page
         1999 (not on HPD's site): https://www2.census.gov/programs-surveys/nychvs/datasets/1999/microdata/
         (layouts: https://www2.census.gov/programs-surveys/nychvs/technical-documentation/record-layouts/1999/)
- 1991-2017: fixed-width occupied + vacant files. Housing stock = occupied + vacant records.
  Non-interview records are NOT added (their weight is already redistributed; adding them
  overshoots published totals).
- 2021, 2023: all-units CSV.
Positions (1-based, inclusive) come from each year's record layout PDF (recordlayout_puf_YY.pdf).
Weights have 5 implied decimals in the fixed-width files.
For 2002 and later the revised control status recode (New_CSR) is used; 1991-1996 only have the
original CSR (1999 too).
"""
import csv, io, os, sys, urllib.request
from collections import defaultdict

B = 'https://www.nyc.gov/assets/hpd/downloads/misc/research/'
# year: {file kind: (file name, {field: (start, end)})}; u=units in building, c=control status, y=year built, w=weight
SPEC = {
 '1991': {'o': ('occupied_puf_91.dat', dict(u=(98, 99), c=(170, 171), y=(177, 178), w=(338, 346))),
          'v': ('vacant_puf_91.dat',   dict(u=(29, 30), c=(57, 58),   y=(64, 65),   w=(79, 87)))},
 '1993': {'o': ('occupied_puf_93.dat', dict(u=(98, 99), c=(170, 171), y=(177, 178), w=(282, 290))),
          'v': ('vacant_puf_93.dat',   dict(u=(29, 30), c=(57, 58),   y=(64, 65),   w=(79, 87)))},
 '1996': {'o': ('occupied_puf_96.dat', dict(u=(98, 99), c=(170, 171), y=(177, 178), w=(282, 290))),
          'v': ('vacant_puf_96.dat',   dict(u=(29, 30), c=(57, 58),   y=(64, 65),   w=(79, 87)))},
 '2002': {'o': ('occupied_puf_02.dat', dict(u=(108, 109), c=(35, 36), y=(220, 221), w=(325, 333))),
          'v': ('vacant_puf_02.dat',   dict(u=(33, 34), c=(98, 99),   y=(73, 74),   w=(89, 97)))},
 '2005': {'o': ('occupied_puf_05.dat', dict(u=(140, 141), c=(260, 261), y=(267, 268), w=(377, 385))),
          'v': ('vacant_puf_05.dat',   dict(u=(33, 34), c=(100, 101), y=(73, 74),   w=(91, 99)))},
 '2008': {'o': ('occupied_puf_08.dat', dict(u=(140, 141), c=(412, 413), y=(419, 420), w=(538, 546))),
          'v': ('vacant_puf_08.dat',   dict(u=(33, 34), c=(68, 69),   y=(75, 76),   w=(93, 101)))},
 '2011': {'o': ('occupied_puf_11.txt', dict(u=(140, 141), c=(412, 413), y=(419, 420), w=(538, 546))),
          'v': ('vacant_puf_11.txt',   dict(u=(33, 34), c=(68, 69),   y=(75, 76),   w=(93, 101)))},
 '2014': {'o': ('occupied_puf_14.txt', dict(u=(140, 141), c=(412, 413), y=(419, 420), w=(538, 546))),
          'v': ('vacant_puf_14.txt',   dict(u=(33, 34), c=(68, 69),   y=(75, 76),   w=(93, 101)))},
 '2017': {'o': ('occupied_puf_17.txt', dict(u=(140, 141), c=(412, 413), y=(419, 420), w=(538, 546))),
          'v': ('vacant_puf_17.txt',   dict(u=(33, 34), c=(68, 69),   y=(74, 75),   w=(89, 97)))},
}
C99 = 'https://www2.census.gov/programs-surveys/nychvs/datasets/1999/microdata/'
SPEC_1999 = {'1999': {'o': (C99 + 'occ99ufl99.dat', dict(u=(108, 109), c=(208, 209), y=(215, 216), w=(312, 320))),
                      'v': (C99 + 'vac99ufl99.dat', dict(u=(33, 34),   c=(66, 67),   y=(73, 74),   w=(89, 97)))}}
VACANT_FILES = {'2023': 'https://www.nyc.gov/assets/hpd/data/vacant_puf_23.csv'}
CSV_FILES = {'2021': 'https://www.nyc.gov/assets/hpd/data/allunits_puf_21.csv',
             '2023': 'https://www.nyc.gov/assets/hpd/data/allunits_puf_23.csv'}

def get(url):
    with urllib.request.urlopen(url) as r:
        return r.read().decode('latin-1')

def fixed_width(out, spec=SPEC, fname='hvs_1991_2017_rawcodes.csv'):
    rows = []
    for yr, files in spec.items():
        for kind, (fn, sp) in files.items():
            acc = defaultdict(float)
            for line in get(fn if fn.startswith('http') else B + fn).splitlines():
                if not line.strip():
                    continue
                f = lambda k: line[sp[k][0] - 1:sp[k][1]].strip()
                acc[(line[1], f('u'), f('c'), f('y'))] += int(f('w')) / 1e5
            rows += [[yr + kind, *k, f'{w:.2f}'] for k, w in acc.items()]
            print(yr, kind, f'{sum(acc.values()):,.0f}')
    with open(os.path.join(out, fname), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['file', 'boro', 'units', 'csr', 'yb', 'w']); w.writerows(rows)

def all_units_csv(out):
    rows = []
    for yr, url in CSV_FILES.items():
        acc = defaultdict(float)
        # 2023 codes OCC 3 for both "for sale" and "not available"; the vacant-units file's REASON_NOTAVAIL
        # (-2 = not applicable, i.e. for sale) separates them. Not-available units are written as OCC 4, as in 2021.
        reason = {}
        if yr == '2023':
            for v in csv.DictReader(io.StringIO(get(VACANT_FILES[yr]))):
                reason[v['CONTROL']] = v['REASON_NOTAVAIL']
        for r in csv.DictReader(io.StringIO(get(url))):
            occ = r['OCC']
            if yr == '2023' and occ == '3' and reason[r['CONTROL']] != '-2':
                occ = '4'
            acc[(r['BORO'], r['UNITS'], r['CSR'], r['YEARBUILT'], occ)] += float(r['FW'])
        rows += [[yr + 'a', *k, f'{w:.2f}'] for k, w in acc.items()]
        print(yr, f'{sum(acc.values()):,.0f}')
    with open(os.path.join(out, 'hvs_2021_2023_rawcodes.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['file', 'boro', 'units', 'csr', 'yb', 'occ', 'w']); w.writerows(rows)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'data'
    os.makedirs(out, exist_ok=True)
    fixed_width(out); fixed_width(out, SPEC_1999, 'hvs_1999_rawcodes.csv'); all_units_csv(out)
