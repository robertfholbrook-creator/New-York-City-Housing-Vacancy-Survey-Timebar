"""Harmonize NYCHVS building size, year built and housing type codes across survey years (1991-2023, incl. 1999).

Input:  data/hvs_1991_2017_rawcodes.csv, data/hvs_1999_rawcodes.csv, data/hvs_2021_2023_rawcodes.csv (from extract_codes.py)
Output: data/stock_by_year.csv   (year, boro, dim, cat, units)
        data/stock_over_time.json (compact data for the page)
Run:    python scripts/harmonize.py [data_dir]

Every recode is listed below; see README.md for the reasoning.
boro: 1 Bronx, 2 Brooklyn, 3 Manhattan, 4 Queens, 5 Staten Island (same order in every year), 0 = citywide.
"""
import csv, json, os, sys
from collections import defaultdict

YEARS = [1991, 1993, 1996, 1999, 2002, 2005, 2008, 2011, 2014, 2017, 2021, 2023]

# ---- Building size: 1, 2, 3-5, 6-12, 13-99, 100+ (closest common cut points to 1, 2, 3-4, 5-10, 11-99, 100+)
SIZE = ['1 unit', '2 units', '3–5 units', '6–12 units', '13–99 units', '100+ units']
SIZE_MAP = {
    # 1991, 1993: 01-02 one unit, 03-04 two, 05 three, 06 4-5, 07 6-9, 08 10-12, 09 13-19, 10 20-49, 11 50-99, 12 100-199, 13 200+
    'A': {'01': 0, '02': 0, '03': 1, '04': 1, '05': 2, '06': 2, '07': 3, '08': 3, '09': 4, '10': 4, '11': 4, '12': 5, '13': 5},
    # 1996, 1999, 2002: same but 12 = 100+
    'B': {'01': 0, '02': 0, '03': 1, '04': 1, '05': 2, '06': 2, '07': 3, '08': 3, '09': 4, '10': 4, '11': 4, '12': 5},
    # 2005-2017: 05 three, 06 four, 07 five, 08 6-9, 09 10-12, 10 13-19, 11 20-49, 12 50-99, 13 100+
    'C': {'01': 0, '02': 0, '03': 1, '04': 1, '05': 2, '06': 2, '07': 2, '08': 3, '09': 3, '10': 4, '11': 4, '12': 4, '13': 5},
    # 2021, 2023 (UNITS): 1 one, 2 two, 3 three, 4 4-5, 5 6-9, 6 10-12, 7 13-19, 8 20-49, 9 50-99, 10 100+
    'D': {'1': 0, '2': 1, '3': 2, '4': 2, '5': 3, '6': 3, '7': 4, '8': 4, '9': 4, '10': 5},
}
SIZE_SCHEME = {1991: 'A', 1993: 'A', 1996: 'B', 1999: 'B', 2002: 'B', 2005: 'C', 2008: 'C', 2011: 'C', 2014: 'C', 2017: 'C', 2021: 'D', 2023: 'D'}

# ---- Year built. Cut points present in every year: 1901, 1920, 1930, 1947, 1960, 1980.
# 1960s and 1970s are merged because 2011+ split at 1974 (1960-73, 1974-79) while earlier years split at 1970.
# 1980+ is split at 2000 where the codes allow; 1999, 2002 and 2005 only have "1990 or later", which goes to 1980-1999.
ERA = ['Before 1901', '1901–1919', '1920–1929', '1930–1946', '1947–1959', '1960–1979', '1980–1999', '2000 or later']
ERA_MAP = {
    # 1991-1996: 01 1980+, 02 1970-79, 03 1960-69, 04 1947-59, 05 1930-46, 06 1920-29, 07 1901-19, 08 <=1900
    'A': {'01': 6, '02': 5, '03': 5, '04': 4, '05': 3, '06': 2, '07': 1, '08': 0},
    # 1999, 2002, 2005: 01 1990+, 02 1980-89, 03 1970-79, 04 1960-69, 05 1947-59, 06 1930-46, 07 1920-29, 08 1901-19, 09 <=1900
    'B': {'01': 6, '02': 6, '03': 5, '04': 5, '05': 4, '06': 3, '07': 2, '08': 1, '09': 0},
    # 2008-2017: 01 2000+, 02 1990-99, 03 1980-89, 04 1970-79 (2008) / 1974-79 (2011+), 05 1960-69 / 1960-73, 06 1947-59, ... 10 <=1900
    'C': {'01': 7, '02': 6, '03': 6, '04': 5, '05': 5, '06': 4, '07': 3, '08': 2, '09': 1, '10': 0},
    # 2021, 2023 (YEARBUILT): 1 <=1900, 2 1901-19, 3 1920-29, 4 1930-46, 5 1947-59, 6 1960-73, 7 1974-79, 8 1980-89, 9 1990-99, 10 2000-09, 11 2010+
    'D': {'1': 0, '2': 1, '3': 2, '4': 3, '5': 4, '6': 5, '7': 5, '8': 6, '9': 6, '10': 7, '11': 7},
}
ERA_SCHEME = {1991: 'A', 1993: 'A', 1996: 'A', 1999: 'B', 2002: 'B', 2005: 'B', 2008: 'C', 2011: 'C', 2014: 'C', 2017: 'C', 2021: 'D', 2023: 'D'}

# ---- Housing type (control status recode), in four families:
#   ownership:      owner-occupied single-family (1-unit building), owner-occupied multifamily (2+ units), vacant for sale
#   rental:         market-rate, rent stabilized, rent controlled, other regulated (occupied), vacant for rent (non-public)
#   public housing: NYCHA occupied, NYCHA vacant for rent
#   off market:     vacant, not available for rent or sale (held for repairs, owner's use, seasonal use, legal issues, etc.)
# 1991-2017: vacant-file records with a rental CSR are vacant for rent; CSR 03/07/17 = for sale; 04 = not available.
# 2021+: OCC 1 occupied, 2 vacant for rent, 3 for sale, 4 not available. The 2023 all-units file codes OCC 3 for both
# for sale and not available; extract_codes.py separates them with REASON_NOTAVAIL from the 2023 vacant-units file
# (-2 = not applicable, i.e. for sale) and writes OCC 4 for the not-available units. Result: 9,378 for sale,
# 230,208 not available (HPD's report: 230,200).
TYPE = ['Owner, single-family', 'Owner, multifamily', 'Vacant, for sale', 'Market-rate rental', 'Rent stabilized', 'Rent controlled',
        'Other regulated', 'Vacant, for rent', 'NYCHA, occupied', 'NYCHA, vacant', 'Vacant, off the market']
TYPE_OLD = {  # 1991-2017 (CSR for 1991-1999, New_CSR from 2002; same codes)
    '01': 0, '02': 0, '12': 0,                      # owner: conventional, private co-op, condo
    '03': 1, '07': 1, '17': 1,                      # vacant for sale (conventional, co-op, condo)
    '80': 2,                                        # other (unregulated) rental
    '30': 3, '31': 3,                               # stabilized pre-1947 / post-1947
    '90': 4,                                        # controlled
    '20': 5, '21': 5, '22': 5, '23': 5, '85': 5, '86': 5, '87': 5, '95': 5,  # Art. 4/5, HUD, Loft Board, Municipal Loan, Mitchell-Lama rental & co-op, In Rem
    '05': 7,                                        # public housing
    '04': 9,                                        # vacant, not available
}
TYPE_NEW = {  # 2021, 2023 (CSR), occupied units
    '02': 0, '06': 0, '12': 0, '80': 2, '32': 3, '90': 4, '96': 5, '97': 5, '05': 7,
}
VAC_NOT_FOR_RENT_OLD = {'03', '04', '07', '17'}
DIMS = {'size': SIZE, 'era': ERA, 'type': TYPE}

def main(d='data'):
    acc = defaultdict(float)
    for fn in ('hvs_1991_2017_rawcodes.csv', 'hvs_1999_rawcodes.csv', 'hvs_2021_2023_rawcodes.csv'):
        for r in csv.DictReader(open(os.path.join(d, fn))):
            yr = int(r['file'][:4]); w = float(r['w'])
            if yr >= 2021:
                s = SIZE_MAP['D'][r['units'].lstrip('0')]; e = ERA_MAP['D'][r['yb'].lstrip('0')]
                t = TYPE_NEW[r['csr'].zfill(2)] if r['occ'] == '1' else {'3': 1, '4': 9}.get(r['occ'], 8 if r['csr'].zfill(2) == '05' else 6)
            else:
                s = SIZE_MAP[SIZE_SCHEME[yr]][r['units']]; e = ERA_MAP[ERA_SCHEME[yr]][r['yb']]
                t = (8 if r['csr'] == '05' else 6) if r['file'].endswith('v') and r['csr'] not in VAC_NOT_FOR_RENT_OLD else TYPE_OLD[r['csr']]
            t = (0 if s == 0 else 1) if t == 0 else t + 1  # split owner-occupied by building size; shift the rest
            for b in (r['boro'], '0'):
                acc[(yr, b, 'size', s)] += w; acc[(yr, b, 'era', e)] += w; acc[(yr, b, 'type', t)] += w
                acc[(yr, b, 'total', 0)] += w
    with open(os.path.join(d, 'stock_by_year.csv'), 'w', newline='') as fh:
        wr = csv.writer(fh); wr.writerow(['year', 'boro', 'dim', 'category', 'units'])
        for (yr, b, dim, c), w in sorted(acc.items()):
            wr.writerow([yr, b, dim, 'All' if dim == 'total' else DIMS[dim][c], round(w)])
    out = {'years': YEARS, 'cats': DIMS, 'data': {}}
    for b in '012345':
        out['data'][b] = {}
        for dim, cats in DIMS.items():
            rows = [[round(acc[(yr, b, dim, i)]) for yr in YEARS] for i in range(len(cats))]
            for j, yr in enumerate(YEARS):  # make rounded groups add up to the rounded total
                diff = round(acc[(yr, b, 'total', 0)]) - sum(r[j] for r in rows)
                if diff: max(rows, key=lambda r: r[j])[j] += diff
            out['data'][b][dim] = rows
    json.dump(out, open(os.path.join(d, 'stock_over_time.json'), 'w'), separators=(',', ':'))
    for yr in YEARS:
        print(yr, f"{acc[(yr, '0', 'total', 0)]:,.0f}")

if __name__ == '__main__':
    main(*sys.argv[1:])
