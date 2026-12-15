# New York City's housing stock, 1991–2023

An interactive stacked area chart of every New York City home counted in the
**New York City Housing and Vacancy Survey (NYCHVS)** from 1991 to 2023, and the code
and data behind it, so anyone can check the numbers or build on them.

**See the chart:** [buildupstreamsolutions.com/nyc-housing-stock](https://buildupstreamsolutions.com/nyc-housing-stock/)
(or open [`site/index.html`](site/index.html) from this repo in any browser).

![NYC housing stock by type of home, 1991 to 2023](website/images/nyc-housing-stock-share.png)

The chart covers all 12 survey years with public microdata (1991, 1993, 1996, 1999, 2002,
2005, 2008, 2011, 2014, 2017, 2021, 2023). You can stack the homes by **type of home**
(owned, rented by regulation, public housing, vacant), **building size** or **year built**,
show counts or shares, and look at the whole city or one borough.

## Take part in the 2026 survey

The NYCHVS is the city's main source on rents, vacancy and housing conditions. It
decides whether New York keeps its housing emergency, and with it rent stabilization.
Every number in this chart came from residents who answered the survey.
**The 2026 survey is in the field now.** If your household is contacted, please take
part: your answers are confidential and shape the city's housing policy. Learn more at
[nychvs.cityofnewyork.us](https://nychvs.cityofnewyork.us/).

## What's in this repository

| Path | What it is |
|---|---|
| `scripts/extract_codes.py` | Downloads the public use files and adds up the housing-unit weights by raw survey codes (borough × units in building × control status × year built, plus occupancy status for 2021+). Writes `data/hvs_*_rawcodes.csv`. |
| `scripts/harmonize.py` | Maps each year's codes to groups that mean the same thing in every year. Every recode is written out in the script. Writes `data/stock_by_year.csv` and `data/stock_over_time.json`. |
| `scripts/build_page.py` | Inlines the JSON into `template.html` to make `site/index.html`. |
| `data/hvs_1991_2017_rawcodes.csv`, `data/hvs_1999_rawcodes.csv`, `data/hvs_2021_2023_rawcodes.csv` | Weighted unit counts by raw code, one row per code combination. Small enough to commit, so you can rerun the harmonization without downloading anything. |
| `data/stock_by_year.csv` | The final long table: `year, boro, dim, category, units` (boro 0 = citywide). |
| `data/stock_over_time.json` | The same numbers in the compact form the page reads. |
| `template.html`, `site/index.html` | The chart page (no build tools, no libraries; the built page has the data inlined). |
| `website/` | The version published on Build Upstream Solutions, the script that makes it from `site/index.html`, and the link images. |

The raw public use files are **not** committed. They are published by NYC HPD and the
Census Bureau and the script downloads them from there.

## Data sources

- **1991–2017, 2021, 2023:** public use files from NYC Department of Housing Preservation
  and Development (HPD), [research page](https://www.nyc.gov/site/hpd/about/research.page).
  1991–2017 are fixed-width occupied, vacant, person and non-interview files with a record
  layout PDF; 2021 and 2023 are CSV all-units files with an xlsx record layout.
- **1999:** not on HPD's site. The U.S. Census Bureau, which ran the survey for the City
  through 2017, still serves the files at
  [www2.census.gov/programs-surveys/nychvs/datasets/1999/microdata/](https://www2.census.gov/programs-surveys/nychvs/datasets/1999/microdata/)
  (record layouts under `technical-documentation/record-layouts/1999/`).
- **1978–1987:** archived at ICPSR (study 39267), which lists it as "unavailable
  indefinitely" as of December 2026, so those years are not included.

Only NYCHVS data is used. No other sources are blended in.

## How the numbers were made

### Housing stock = occupied + vacant
- **1991–2017:** every occupied-file record plus every vacant-file record, weighted with the
  final household / housing-unit weight (`FW`, 5 implied decimals). Non-interview records
  are **not** added: their weight is already spread over the interviewed units, and adding
  them overshoots the published totals.
- **2021, 2023:** the all-units CSV, weighted with `FW`.
- Field positions move from year to year (units in building is at columns 98–99 in
  1991–96, 108–109 in 1999–2002, 140–141 from 2005). They are listed in `SPEC` in
  `extract_codes.py`, taken from each year's record layout.
- Borough codes are in alphabetical order in every year: 1 Bronx, 2 Brooklyn,
  3 Manhattan, 4 Queens, 5 Staten Island (not the City Planning order).

Every year's total matches HPD's published count:

| 1991 | 1993 | 1996 | 1999 | 2002 | 2005 | 2008 | 2011 | 2014 | 2017 | 2021 | 2023 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2,980,762 | 2,976,837 | 2,995,276 | 3,038,796 | 3,208,587 | 3,260,856 | 3,328,395 | 3,352,041 | 3,400,093 | 3,469,240 | 3,644,065 | 3,705,251 |

### Matching categories across years

**Building size: 1, 2, 3–5, 6–12, 13–99, 100+ units.** Each break is one the survey itself
codes in every year, so every answer falls in exactly one group with no splitting or
estimating. The codes the survey uses:

| Years | Units-in-building codes |
|---|---|
| 1991, 1993 | 1, 2, 3, 4–5, 6–9, 10–12, 13–19, 20–49, 50–99, 100–199, 200+ |
| 1996–2002 | same, with 100+ as one code |
| 2005–2017 | 3, 4 and 5 coded separately |
| 2021, 2023 | 1, 2, 3, 4–5, 6–9, 10–12, 13–19, 20–49, 50–99, 100+ |

Familiar breaks such as 3–4 vs. 5+ or 5–10 vs. 11+ can't be made in every year (4 and 5 are
combined before 2005, and 10–12 is always one code), so 3–5 and 6–12 are the closest groups
all years support. Units "with business" are counted with their size.

**Year built.** The cut points shared by all years are 1901, 1920, 1930, 1947, 1960 and
1980. The 1960s and 1970s are combined because 2011+ splits at 1974 while earlier years
split at 1970. "2000 or later" is shown separately from 2008 on. In 1999, 2002 and 2005 the
newest code is "1990 or later", so homes built 2000–2005 fall in 1980–1999 in those years.

**Type of home**, from the control status recode (CSR) and, for 2021+, the occupancy code
`OCC`, in four groups:

- **Ownership:** owner-occupied homes, split into single-family (1-unit buildings) and
  multifamily (2+ units: two-family houses, co-ops, condos), plus vacant homes for sale.
- **Rental:** occupied market-rate, rent-stabilized, rent-controlled and other regulated
  units (HUD, Mitchell-Lama, Article 4/5, Loft Board, Municipal Loan, In Rem), plus
  vacant units for rent outside public housing.
- **Public housing:** NYCHA units, occupied and vacant for rent (CSR 05).
- **Off the market:** vacant units not available for rent or sale.

For 1991–2017, vacant-file records with a rental CSR are vacant for rent, CSR 03/07/17 are
for sale and 04 is not available. For 2021+, `OCC` 2 = for rent, 3 = for sale,
4 = not available. From 2002 on the revised CSR is used; 1991–1999 only have the original.

**Check:** vacant for rent ÷ (renter-occupied + vacant for rent) reproduces HPD's published
net rental vacancy rate within about 0.1 point in every year tested (for example 3.60% vs.
3.63% in 2017 and 1.36% vs. 1.41% in 2023).

## Caveats

- **The 2021 redesign.** 2021 brought a new questionnaire, a new sample, a new field
  operation and pandemic-era fieldwork. Some 2017→2021 shifts are partly the survey and not
  the city: one-unit homes jump (399k → 483k) while two-unit homes fall (548k → 476k), and
  vacant units off the market spike to 353k. The chart marks this break.
- **2023 vacancy codes.** The 2023 all-units file gives one code (CSR 04 / `OCC` 3) to both
  "for sale" and "not available". The 2023 vacant-units file separates them: join on
  `CONTROL` and use `REASON_NOTAVAIL` (−2 = not applicable, i.e. for sale). That gives
  9,378 for sale and 230,208 not available (HPD's report: 230,200).
- **The 1999 weighting change.** 1999 introduced a new weighting method, so changes in the
  citywide and borough totals between 1996 and 1999 need care. Shares within a borough are
  not affected.
- **Building size breakpoints.** The groups are set by what every year codes, not by the
  breaks used in rent law or zoning (see above).
- **Vacancy definitions.** "Vacant for rent" is the survey's available-for-rent definition
  behind the net rental vacancy rate. Units held off the market (under repair, held for
  occupancy, legal disputes, seasonal use and so on) are a separate group, and the survey
  changed how it asked about them in 2021.
- **Survey counts are not administrative counts.** The 2023 file has 960,700 occupied
  rent-stabilized homes, the same as HPD's report. HPD's total of 996,600 also counts vacant
  stabilized units, some of which the public file only places in the vacant group.
- **No error bars.** Replicate weights exist only from 2011 on. Earlier years would need the
  generalized variance formulas in each year's source and accuracy statement.

## Rebuild

Python 3.8+ with the standard library only; no packages to install.

```sh
# 1. Download the public use files and tabulate raw codes (a few hundred MB of downloads)
python scripts/extract_codes.py data

# 2. Harmonize the codes across years (works from the committed rawcodes files)
python scripts/harmonize.py data

# 3. Build the page
python scripts/build_page.py template.html data/stock_over_time.json site/index.html
```

Step 2 on the committed `rawcodes` files reproduces `stock_by_year.csv` and
`stock_over_time.json` byte for byte. Step 1 encodes the same reads that produced the
committed files, but the original pull was run from a browser because our build machine
could not reach nyc.gov, so `extract_codes.py` itself has not been run end to end. If you
run it and something differs, please open an issue.

To make the Build Upstream Solutions page: `python website/scripts/build_site_page.py site/index.html website/index.html`.

## Suggestions and corrections

Open an issue here, or email [rob@buildupstreamsolutions.com](mailto:rob@buildupstreamsolutions.com).

## License

Code: MIT (see `LICENSE`). The NYCHVS microdata are public data published by NYC HPD and
the U.S. Census Bureau; the tables in `data/` are derived from them. Please credit the
NYCHVS and HPD when you use these numbers.
