#!/usr/bin/env python3
"""Re-fetch the public pages cited by the OEM access report.

Saves HTTP status and a short visible-text excerpt (not the full page) so
prices and terms can be checked again. Full manuals are not stored.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "oem" / "fetch_log.jsonl"
RETRIEVED = "2026-11-25"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

URLS = [
    "https://aos.bmwgroup.com/price-list",
    "https://aos.bmwgroup.com/conditions-of-use",
    "https://aos.bmwna.com/conditions-of-use",
    "https://bmwtechinfo.bmwgroup.com/tisUI/",
    "https://bmwtechinfo.bmwgroup.com/tisUI/assets/site_information.pdf",
    "https://www.alldata.com/us/en/repair",
    "https://www.alldata.com/diy-us/en",
    "https://www.alldata.com/us/en/terms-and-conditions-2026",
    "https://www.buymitchell1.net/mm5/merchant.mvc?Category_Code=PRODEMAND&Screen=CTGY&Store_Code=M1",
    "https://mitchell1.com/ordering-terms-and-conditions/",
    "https://mitchell1.com/resources/api-request/",
    "https://www.identifix.com/terms-use/",
    "https://www.identifix.com/direct-hit/identifix-direct-hit-mobile-app-form/",
    "https://www.motor.com/developer-hub/",
    "https://www.motor.com/products-services/data-products/component-locations/",
    "https://haynesmanualsallaccess.com/en-us/pricing/",
    "https://us.haynes.com/collections/bmw-car-manuals",
    "https://us.haynes.com/pages/end-user-license-agreement",
    "https://bentleypubs.com/bmw/",
    "https://bentleypubs.com/product/b305/",
    "https://www.autodata-group.com/uk/buy-autodata/",
    "https://developer.autodata-group.com/",
    "https://www.autodata-group.com/corporate/what-we-do/",
    "https://vehiclesermi.eu/faq.html",
    "https://eur-lex.europa.eu/eli/reg/2018/858/oj/eng",
    "https://www.autocare.org/docs/default-source/government-affairs/mou_faq.pdf",
]


def visible(text: str) -> str:
    if text[:4] == "%PDF" or text[:5] == "%PDF-":
        return text[:1500]
    body = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
    body = re.sub(r"<style[\s\S]*?</style>", " ", body, flags=re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    body = re.sub(r"\s+", " ", body)
    return body.strip()[:1800]


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w") as handle:
        for url in URLS:
            proc = subprocess.run(
                [
                    "curl",
                    "-sS",
                    "--http1.1",
                    "-L",
                    "--compressed",
                    "-A",
                    UA,
                    "-m",
                    "40",
                    "-w",
                    "\n__CODE__%{http_code}",
                    url,
                ],
                capture_output=True,
            )
            raw = proc.stdout.decode("utf-8", "replace")
            if "__CODE__" in raw:
                body, _, code = raw.rpartition("__CODE__")
            else:
                body, code = raw, "0"
            excerpt = visible(body)
            row = {
                "url": url,
                "retrieved": RETRIEVED,
                "http_code": int(code.strip() or "0"),
                "bytes": len(body),
                "excerpt": excerpt,
                "curl_error": proc.stderr.decode("utf-8", "replace")[:300],
            }
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"{row['http_code']} {row['bytes']:7d} {url}", flush=True)


if __name__ == "__main__":
    main()
