#!/usr/bin/env python3
"""Download NHTSA recall records for BMW 3 Series and 5 Series nameplates.

The recalls API is public domain US government data. Each saved row is the
JSON object NHTSA returned, plus the query that produced it. Campaigns are
not invented and empty years are not stored.
"""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "diy" / "nhtsa_recalls.jsonl"
RETRIEVED = "2026-11-25"

# US nameplates used on the 3 Series and 5 Series, with the model years to ask
# NHTSA about. Years outside a nameplate's actual run come back empty.
MODELS = {
    "318i": (1977, 1998),
    "318is": (1991, 1999),
    "318iC": (1991, 1999),
    "318iS": (1991, 1999),
    "318ti": (1995, 1999),
    "320i": (1977, 2024),
    "323i": (1998, 2000),
    "323is": (1998, 1999),
    "325i": (1984, 2006),
    "325is": (1987, 1995),
    "325iS": (1987, 1995),
    "325ix": (1988, 1991),
    "325xi": (2001, 2006),
    "325Ci": (2001, 2006),
    "328i": (1996, 2018),
    "328is": (1996, 1999),
    "328iS": (1996, 1999),
    "328Ci": (2000, 2000),
    "328xi": (2007, 2016),
    "328d": (2014, 2018),
    "330i": (2001, 2026),
    "330xi": (2001, 2006),
    "330Ci": (2001, 2006),
    "330e": (2016, 2026),
    "335i": (2007, 2015),
    "335is": (2011, 2013),
    "335xi": (2007, 2015),
    "335d": (2009, 2011),
    "340i": (2016, 2018),
    "M3": (1988, 2026),
    "M340i": (2019, 2026),
    "ActiveHybrid 3": (2013, 2015),
    "524td": (1985, 1986),
    "525i": (1982, 2007),
    "525xi": (2006, 2007),
    "528e": (1982, 1988),
    "528i": (1997, 2016),
    "528xi": (2009, 2016),
    "530i": (1975, 2026),
    "530xi": (2006, 2007),
    "530e": (2018, 2026),
    "533i": (1983, 1984),
    "535i": (1985, 2016),
    "535xi": (2009, 2010),
    "535d": (2014, 2016),
    "540i": (1994, 2026),
    "540iA": (1997, 2003),
    "545i": (2004, 2005),
    "550i": (2006, 2016),
    "550e": (2024, 2026),
    "M5": (1988, 2026),
    "M550i": (2018, 2023),
    "ActiveHybrid 5": (2012, 2016),
    "i5": (2024, 2026),
}


def fetch(model: str, year: int) -> dict | None:
    query = urllib.parse.urlencode({"make": "BMW", "model": model, "modelYear": str(year)})
    url = "https://api.nhtsa.gov/recalls/recallsByVehicle?" + query
    try:
        with urllib.request.urlopen(url, timeout=40) as response:
            payload = json.loads(response.read().decode())
    except Exception as exc:  # noqa: BLE001 — recorded and skipped
        return {"error": str(exc), "model": model, "modelYear": year, "url": url}
    results = payload.get("results") or []
    if not results:
        return None
    return {
        "query_url": url,
        "model": model,
        "modelYear": year,
        "retrieved": RETRIEVED,
        "count": payload.get("Count"),
        "results": results,
    }


def main() -> None:
    jobs = [(model, year) for model, (start, end) in MODELS.items() for year in range(start, end + 1)]
    print(f"queries {len(jobs)}", flush=True)
    rows = []
    errors = 0
    started = time.time()
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(fetch, model, year): (model, year) for model, year in jobs}
        done = 0
        for future in as_completed(futures):
            done += 1
            row = future.result()
            if row and "error" in row:
                errors += 1
            elif row:
                rows.append(row)
            if done % 200 == 0:
                print(f"  {done}/{len(jobs)} hits {len(rows)} errors {errors}", flush=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w") as handle:
        for row in sorted(rows, key=lambda item: (item["model"], item["modelYear"])):
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    campaigns = set()
    for row in rows:
        for result in row["results"]:
            campaigns.add(result.get("NHTSACampaignNumber"))
    summary = {
        "retrieved": RETRIEVED,
        "queries": len(jobs),
        "model_years_with_recalls": len(rows),
        "unique_campaigns": len(campaigns),
        "errors": errors,
        "seconds": round(time.time() - started, 1),
        "output": str(OUT),
    }
    (ROOT / "diy" / "nhtsa_stats.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
