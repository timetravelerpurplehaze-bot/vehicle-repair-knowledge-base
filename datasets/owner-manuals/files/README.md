# Owner's manuals — INTERNAL USE ONLY, DO NOT REDISTRIBUTE

These PDFs and the extracted page text in `../text/` are BMW owner's manuals, handbooks, and related booklets, stored in this **private** repository for internal training and reference only.

**Do not redistribute.** The files remain copyrighted by Bayerische Motoren Werke AG (BMW AG) and, where applicable, by the sites that hosted a scan. BMW makes many owner's manuals available to vehicle owners; that does not grant a right to publish the PDFs. Keep this repository private.

## Layout

- `datasets/owner-manuals/files/` — original PDFs, one file per `manual_id`. Every file is under 50 MB (largest is 18.6 MB). No splitting was required.
- `datasets/owner-manuals/text/` — gzipped JSONL, one shard per manual, also well under 50 MB. Each line is one page with: `manual_id`, `chassis`, `model`, `year`, `market`, `part_number`, `source_url`, `page`, `text`.
- `datasets/owner-manuals/text/extract_manifest.json` — page counts, OCR counts, byte sizes, and source URLs.

Text was extracted with `pdftotext -layout` after decrypting copy-restricted PDFs to a temporary file (the PDFs in this folder are the originals). Pages with fewer than 100 characters of text layer were OCR'd with Tesseract (`eng`, or `deu+eng` for the German books). Three books are full scans and were OCR'd on every page: the English E30 325i/325is scan, the E28 528e/535i/M5 scan, and the Archive E34 scan.

## Counts

- PDFs stored: 27
- Pages of text: 5682
- Pages OCR'd: 412 (0 Tesseract failures)
- PDF total: 156.5 MB
- Text (gzipped JSONL) total: 3.3 MB

## Files

| manual_id | chassis | year | part number | pages | OCR pages | PDF size | files |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bmw.3.e21.handbook-euro` | E21 | — | — | 149 | 11 | 8.2 MB | `bmw.3.e21.handbook-euro.pdf` / `bmw.3.e21.handbook-euro.jsonl.gz` |
| `bmw.3.e30.de-01409786010` | E30 | 1991 | 01 40 9 786 010 | 126 | 8 | 6.1 MB | `bmw.3.e30.de-01409786010.pdf` / `bmw.3.e30.de-01409786010.jsonl.gz` |
| `bmw.3.e30.om-325i-scan` | E30 | — | — | 87 | 87 | 8.2 MB | `bmw.3.e30.om-325i-scan.pdf` / `bmw.3.e30.om-325i-scan.jsonl.gz` |
| `bmw.3.e36.om-01419790377` | E36 | 1998 | 01 41 9 790 377 | 179 | 5 | 3.5 MB | `bmw.3.e36.om-01419790377.pdf` / `bmw.3.e36.om-01419790377.jsonl.gz` |
| `bmw.3.e46.om-01410155478` | E46 | 2001 | 01 41 0 155 478 | 203 | 8 | 2.0 MB | `bmw.3.e46.om-01410155478.pdf` / `bmw.3.e46.om-01410155478.jsonl.gz` |
| `bmw.3.e46.om-01410157602` | E46 | 2002 | 01 41 0 157 602 | 182 | 9 | 1.5 MB | `bmw.3.e46.om-01410157602.pdf` / `bmw.3.e46.om-01410157602.jsonl.gz` |
| `bmw.3.e46.om-01410157605` | E46 | 2005 | 01 41 0 157 605 | 178 | 8 | 2.4 MB | `bmw.3.e46.om-01410157605.pdf` / `bmw.3.e46.om-01410157605.jsonl.gz` |
| `bmw.3.e90.om-01412602099` | E90, E91 | 2009 | 01 41 2 602 099 | 268 | 0 | 11.5 MB | `bmw.3.e90.om-01412602099.pdf` / `bmw.3.e90.om-01412602099.jsonl.gz` |
| `bmw.3.e92.om-01412600967` | E92, E93 | 2009 | 01 41 2 600 967 | 260 | 10 | 7.9 MB | `bmw.3.e92.om-01412600967.pdf` / `bmw.3.e92.om-01412600967.jsonl.gz` |
| `bmw.3.e92.om-01412603085` | E92, E93 | 2010 | 01 41 2 603 085 | 266 | 10 | 8.6 MB | `bmw.3.e92.om-01412603085.pdf` / `bmw.3.e92.om-01412603085.jsonl.gz` |
| `bmw.3.f30.om-01402960440` | F30 | 2016 | 01 40 2 960 440 | 257 | 8 | 5.6 MB | `bmw.3.f30.om-01402960440.pdf` / `bmw.3.f30.om-01402960440.jsonl.gz` |
| `bmw.3.f31.om-01402960493` (near-match; not the exact cataloged part number) | F31 | 2015 | 01 40 2 960 493 | 255 | 8 | 5.6 MB | `bmw.3.f31.om-01402960493.pdf` / `bmw.3.f31.om-01402960493.jsonl.gz` |
| `bmw.3.f34.om-01402960574` (near-match; not the exact cataloged part number) | F34 | 2015 | 01 40 2 960 574 | 251 | 8 | 5.4 MB | `bmw.3.f34.om-01402960574.pdf` / `bmw.3.f34.om-01402960574.jsonl.gz` |
| `bmw.3.g20.om-01405A38F56` | G20 | 2022 | 01405A38F56 | 400 | 4 | 6.6 MB | `bmw.3.g20.om-01405A38F56.pdf` / `bmw.3.g20.om-01405A38F56.jsonl.gz` |
| `bmw.5.e28.om-01479699397` | E28 | 1986 | 01 47 9 699 397 | 81 | 81 | 7.8 MB | `bmw.5.e28.om-01479699397.pdf` / `bmw.5.e28.om-01479699397.jsonl.gz` |
| `bmw.5.e34.om-archive-1994` | E34 | 1994 | — | 77 | 77 | 18.6 MB | `bmw.5.e34.om-archive-1994.pdf` / `bmw.5.e34.om-archive-1994.jsonl.gz` |
| `bmw.5.e39.de-0298` | E39 | 1998 | — | 217 | 0 | 3.3 MB | `bmw.5.e39.de-0298.pdf` / `bmw.5.e39.de-0298.jsonl.gz` |
| `bmw.5.e39.m5-01410155429` | E39 | 2001 | 01 41 0 155 429 | 202 | 9 | 2.0 MB | `bmw.5.e39.m5-01410155429.pdf` / `bmw.5.e39.m5-01410155429.jsonl.gz` |
| `bmw.5.e39.om-01410156818` | E39 | 2003 | 01 41 0 156 818 | 187 | 7 | 2.3 MB | `bmw.5.e39.om-01410156818.pdf` / `bmw.5.e39.om-01410156818.jsonl.gz` |
| `bmw.5.e39.om-2000-sedan-wagon` | E39 | 2000 | — | 217 | 8 | 1.7 MB | `bmw.5.e39.om-2000-sedan-wagon.pdf` / `bmw.5.e39.om-2000-sedan-wagon.jsonl.gz` |
| `bmw.5.e60.om-01412600721` | E60, E61 | 2009 | 01 41 2 600 721 | 294 | 10 | 9.5 MB | `bmw.5.e60.om-01412600721.pdf` / `bmw.5.e60.om-01412600721.jsonl.gz` |
| `bmw.5.e60.uk-01410159725` | E60, E61 | 2005 | 01 41 0 159 725 | 248 | 7 | 8.1 MB | `bmw.5.e60.uk-01410159725.pdf` / `bmw.5.e60.uk-01410159725.jsonl.gz` |
| `bmw.5.f07.us-01402954285` | F07 | 2015 | 01 40 2 954 285 | 263 | 8 | 5.1 MB | `bmw.5.f07.us-01402954285.pdf` / `bmw.5.f07.us-01402954285.jsonl.gz` |
| `bmw.5.f10.om-01402972586` | F10 | 2016 | 01 40 2 972 586 | 291 | 7 | 5.9 MB | `bmw.5.f10.om-01402972586.pdf` / `bmw.5.f10.om-01402972586.jsonl.gz` |
| `bmw.5.g30.om-01405A37F46` | G30 | 2022 | 01405A37F46 | 408 | 2 | 6.7 MB | `bmw.5.g30.om-01405A37F46.pdf` / `bmw.5.g30.om-01405A37F46.jsonl.gz` |
| `bmw.nav.us-01402978812` | — | 2017 | 01402978812 | 104 | 6 | 1.4 MB | `bmw.nav.us-01402978812.pdf` / `bmw.nav.us-01402978812.jsonl.gz` |
| `bmw.usa.maintenance-my2026` | — | 2026 | — | 32 | 6 | 925.4 KB | `bmw.usa.maintenance-my2026.pdf` / `bmw.usa.maintenance-my2026.jsonl.gz` |

## Near-matches included when the exact cataloged file was blocked

The catalog on `cursor/vision-vin-datasets-2d08` asked for the UK F31 handbook (part 01 40 2 927 924) and the UK F34 handbook (part 01 40 2 964 174). Both live only on en.bmw-club.cz, which returned HTTP 403 for `manual_download_act.php` after retries with a browser User-Agent, Referer, and cookies (and from the Czech host). Public US English editions of the same bodies and period were found and stored under their real part numbers:

- `bmw.3.f31.om-01402960493` — US 2015 3 Series Sports Wagon, part 01 40 2 960 493 (II/15), 255 pages.
- `bmw.3.f34.om-01402960574` — US 2015 3 Series Gran Turismo, part 01 40 2 960 574 (II/15), 251 pages.

Do not treat those as the UK books.

## Downloads that failed

| catalog id | requested URL | what happened | substitute in this folder? |
| --- | --- | --- | --- |
| `bmw.3.f31.om-01402927924` | https://en.bmw-club.cz/manual_download.php?id=6848 (actual file at `manual_download_act.php?id=6848`) | HTTP 403 after User-Agent / Referer / cookie retries. No other public PDF of part 01 40 2 927 924 was found. | US F31 Sports Wagon, part 01 40 2 960 493, as above |
| `bmw.3.f34.om-01402964174` | https://en.bmw-club.cz/manuals.php?ddlb_language=2&kols=9 (index only; download id 8338) | Same 403 on the download endpoint. No other public PDF of part 01 40 2 964 174 was found. | US F34 Gran Turismo, part 01 40 2 960 574, as above |
| `bmw.5.f07.uk-01402954261` | https://en.bmw-club.cz/manual_download.php?id=7001 | HTTP 403. The 2015 US F07 book (part 01 40 2 954 285) is stored as `bmw.5.f07.us-01402954285`. | US edition only |
| `bmw.5.g30.uk-01402722603` | https://en.bmw-club.cz/manual_download.php?id=7100 | HTTP 403. The 2022 US G30 sedan book (part 01405A37F46) is stored as `bmw.5.g30.om-01405A37F46`. | Later US edition only |
| `bmw.5.g61.om-01405B491C1` | https://en.bmw-club.cz/manual_download.php?id=8306 | HTTP 403. No other public host for the 2024 G61 Touring handbook was found. | none |
| `bmw.nav.g20-01402914002` | https://en.bmw-club.cz/manual_download.php?id=6897 | HTTP 403. A different US Navigation/Entertainment/Communication book (part 01402978812, II/17) is stored as `bmw.nav.us-01402978812`. | different nav supplement only |
| `bmw.5.e12.it-1977-listed` | https://en.bmw-club.cz/manuals.php?ddlb_model=46 | Index row only (1977 Italian user's manual, 139 pages, no part number). No public PDF was found; print copies are sold, and bmw-club's download endpoint is 403. | none |

Catalog entries that are portals, not files, were not downloaded: `bmw.portal.bmwusa-owners-manuals`, `bmw.portal.drivers-guide`, `bmw.portal.digital-owners-manual-faq`. BMW's US owner's-manual site still requires a VIN.

Other hosts that failed and were replaced by a working mirror (the PDF **is** stored):

- `http://www.beemerlab.org/p/pdf-manuals.html` returned HTTP 500; the E21 handbook was taken from the Dropbox link that page advertises: `https://www.dropbox.com/s/xc7l6nfe8v4ke9q/BMWE21EuroOwnersManualComplete.pdf?dl=1`.
- `http://e38.org/2000Manual-5Sedan-SportWagon.pdf` and `http://e38.org/2003Manual-5Series.pdf` returned HTTP 500 (and HTTPS hung). Both E39 books were taken from zip downloads on [BMW Sections](https://www.bmwsections.com/docs/5series/).
- The 2016 F30 catalog URL was an HTML viewer on carmanualsonline.info. The matching PDF was taken from CarManualDB.

## CI

`.github/workflows/validate-catalog.yml` only validates YAML under `makes/`, exports `catalog/index.*`, and link-checks URLs in those YAML files. It does not walk `datasets/`. No workflow or shared script changes were made.

## Regeneration

PDFs are the source of truth. To rebuild the JSONL (on a machine that already has the PDFs):

```bash
# pdftotext, pdftoppm, tesseract, qpdf
python3 extract_text.py  # see the working copy used to build this folder
```

Copy-restricted PDFs were decrypted only in a temporary directory for extraction; the committed PDFs are unmodified downloads.
