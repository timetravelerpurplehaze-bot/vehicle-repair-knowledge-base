#!/usr/bin/env python3
"""Re-download the public PDFs this catalog quotes.

Writes under /tmp/bmw-specs-fetch by default so copyrighted BMW and ZF PDFs
are not committed. Prints HTTP status and size. Does not parse new numbers;
re-run compile_catalog.py only after a human checks that the quoted snippets
are still in the files.
"""

from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

OUT = Path("/tmp/bmw-specs-fetch")
URLS = [
    "https://aftermarket.zf.com/lubricants-datasheets/lifeguardfluid-6/pds_zf-lgf_6_20250214_en.pdf",
    "https://aftermarket.zf.com/lubricants-datasheets/lifeguardfluid-8/pds_zf_lifeguardfluid_8_en_20170920.pdf",
    "https://aftermarket.zf.com/lubricants/en/te-ml_11-en.pdf",
    "https://www.meeknet.co.uk/E64/BMW_Operating_Fluids.pdf",
    "https://billswebspace.com/BMWOperatingFluidsFinalDrive331108.pdf",
    "https://bmwtechinfo.bmwgroup.com/tisUI/assets/site_information.pdf",
    "https://static.nhtsa.gov/odi/tsbs/2020/MC-10181214-9999.pdf",
    "https://www.bmwusa.com/content/dam/bmw/marketUS/common/warranty-books/2015/2015-BMW-3Series-5Series-7Series-Service-Warranty-Information.pdf",
    "https://www.bmwusa.com/content/dam/bmw/marketUS/common/warranty-books/2026/BMW_MY26_All_Models_Maintenance_with_BEVs_2025-09-25_ADA.pdf",
    "https://bentleypubs.com/product/b311/",
]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    failed = 0
    for url in URLS:
        name = url.rstrip("/").split("/")[-1].split("?")[0] or "index.html"
        dest = OUT / name
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 specs-catalog"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
                status = resp.status
        except Exception as exc:  # noqa: BLE001 — report and continue
            print(f"FAIL {url} {exc}")
            failed += 1
            continue
        dest.write_bytes(data)
        print(f"{status} {len(data)} {dest}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
