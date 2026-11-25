#!/usr/bin/env python3
"""Check HTTP status for every catalog URL.

Confirmed missing pages (404 and 410) fail the run. Bot challenges (401, 403),
rate limits (429), and network timeouts are reported and do not fail the run,
because several OEM and publisher sites block datacenter clients while the URL
itself is valid. Use --strict to fail on those as well.
"""

from __future__ import annotations

import argparse
import json
import ssl
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

from catalog import iter_catalog_files, load_yaml, rel

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36 "
    "vehicle-repair-catalog/1.0"
)
DEAD = {404, 410}


def collect_urls() -> list[dict]:
    found: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for path, kind in iter_catalog_files():
        document = load_yaml(path)
        if not isinstance(document, dict):
            continue
        if kind == "generation":
            continue
        for key in ("sources", "videos"):
            for record in document.get(key) or []:
                if not isinstance(record, dict) or "url" not in record:
                    continue
                marker = (record["url"], record.get("id", ""))
                if marker in seen:
                    continue
                seen.add(marker)
                found.append(
                    {
                        "id": record.get("id"),
                        "url": record["url"],
                        "path": rel(path),
                        "title": record.get("title"),
                    }
                )
    return found


def check_one(entry: dict, timeout: float) -> dict:
    result = dict(entry)
    request = urllib.request.Request(
        entry["url"],
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/pdf,application/xhtml+xml,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        },
        method="GET",
    )
    context = ssl.create_default_context()
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
            result["status"] = response.status
            result["final_url"] = response.geturl()
            result["ok"] = 200 <= response.status < 400
            response.read(64)
    except urllib.error.HTTPError as exc:
        result["status"] = exc.code
        result["final_url"] = exc.geturl()
        result["ok"] = exc.code not in DEAD and exc.code < 500
        result["error"] = str(exc.reason)
    except Exception as exc:  # noqa: BLE001 - network failures are data, not bugs
        result["status"] = None
        result["ok"] = False
        result["error"] = f"{type(exc).__name__}: {exc}"
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, default=25.0)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--report", default="catalog/link-check-report.json")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail on any non-2xx/3xx result, including bot blocks and timeouts.",
    )
    args = parser.parse_args()

    entries = collect_urls()
    if not entries:
        print("No URLs to check.", file=sys.stderr)
        return 1

    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(check_one, entry, args.timeout) for entry in entries]
        for future in as_completed(futures):
            results.append(future.result())
    retry = [item for item in results if item.get("status") is None or item.get("status") == 406]
    if retry:
        retried = []
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(check_one, item, args.timeout + 15) for item in retry]
            for future in as_completed(futures):
                retried.append(future.result())
        by_url = {item["url"]: item for item in results}
        for item in retried:
            by_url[item["url"]] = item
        results = list(by_url.values())
    results.sort(key=lambda item: (item["status"] is None, item["status"] or 0, item["url"]))

    dead = [item for item in results if item.get("status") in DEAD]
    blocked = [item for item in results if item.get("status") in {401, 403, 429}]
    server = [item for item in results if item.get("status") and item["status"] >= 500]
    network = [item for item in results if item.get("status") is None]
    ok = [item for item in results if item.get("status") and 200 <= item["status"] < 400]

    report = {
        "checked": len(results),
        "ok": len(ok),
        "dead": len(dead),
        "blocked": len(blocked),
        "server_error": len(server),
        "network_error": len(network),
        "results": results,
    }
    from pathlib import Path

    output = Path(args.report)
    if not output.is_absolute():
        output = Path(__file__).resolve().parents[1] / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(
        f"Checked {len(results)} URLs: {len(ok)} ok, {len(dead)} dead, "
        f"{len(blocked)} blocked, {len(server)} server errors, {len(network)} network errors."
    )
    print(f"Report: {output}")
    for item in dead:
        print(f"  DEAD {item['status']} {item['url']} ({item['id']})")
    for item in network:
        print(f"  NETWORK {item['url']} ({item.get('error')})")
    for item in blocked:
        print(f"  BLOCKED {item['status']} {item['url']}")

    if dead:
        return 1
    if args.strict and (blocked or server or network):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
