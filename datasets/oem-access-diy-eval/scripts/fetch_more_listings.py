#!/usr/bin/env python3
"""Add forum pages and FCP Euro articles that the first crawl missed.

Uses Wayback `2020id_` style URLs, which resolve to the nearest stored
forum page. Stops a forum when a page has no thread titles. Merges into
diy/corpus.jsonl by URL.
"""

from __future__ import annotations

import importlib.util
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("diy_crawl", SCRIPTS / "fetch_diy_corpus.py")
crawl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(crawl)

FORUMS = [
    {
        "id": "e90post-diy",
        "parser": "vbulletin",
        "publisher": "E90Post",
        "section": "DIY Guides",
        "series": "3 Series",
        "chassis": ["E90", "E91", "E92", "E93"],
        "origin": "https://www.e90post.com",
        "thread_url": "https://www.e90post.com/forums/showthread.php?t={tid}",
        "pages": lambda n: "https://www.e90post.com/forums/forumdisplay.php?f=172&order=desc"
        if n == 1
        else f"https://www.e90post.com/forums/forumdisplay.php?f=172&order=desc&page={n}",
        "prefixes": ("2020id_/", "2018id_/", "2016id_/"),
    },
    {
        "id": "f30post-diy",
        "parser": "vbulletin",
        "publisher": "F30Post",
        "section": "F30 DIYs and Coding Discussions",
        "series": "3 Series",
        "chassis": ["F30", "F31", "F32", "F34", "F36"],
        "origin": "https://f30.bimmerpost.com",
        "thread_url": "https://f30.bimmerpost.com/forums/showthread.php?t={tid}",
        "pages": lambda n: "https://f30.bimmerpost.com/forums/forumdisplay.php?f=429&order=desc"
        if n == 1
        else f"https://f30.bimmerpost.com/forums/forumdisplay.php?f=429&order=desc&page={n}",
        "prefixes": ("2020id_/", "2018id_/", "2016id_/"),
    },
    {
        "id": "g20post-diy",
        "parser": "vbulletin",
        "publisher": "g20.bimmerpost",
        "section": "DIYs and Coding Discussions",
        "series": "3 Series",
        "chassis": ["G20", "G21", "G22"],
        "origin": "https://g20.bimmerpost.com",
        "thread_url": "https://g20.bimmerpost.com/forums/showthread.php?t={tid}",
        "pages": lambda n: "https://g20.bimmerpost.com/forums/forumdisplay.php?f=785&order=desc"
        if n == 1
        else f"https://g20.bimmerpost.com/forums/forumdisplay.php?f=785&order=desc&page={n}",
        "prefixes": ("2022id_/", "2020id_/", "2019id_/"),
    },
    {
        "id": "g30post-diy",
        "parser": "vbulletin",
        "publisher": "g30.bimmerpost",
        "section": "DIY Discussions / Guides / Instructions",
        "series": "5 Series",
        "chassis": ["G30", "G31"],
        "origin": "https://g30.bimmerpost.com",
        "thread_url": "https://g30.bimmerpost.com/forums/showthread.php?t={tid}",
        "pages": lambda n: "https://g30.bimmerpost.com/forums/forumdisplay.php?f=687&order=desc"
        if n == 1
        else f"https://g30.bimmerpost.com/forums/forumdisplay.php?f=687&order=desc&page={n}",
        "prefixes": ("2019id_/", "2018id_/", "2017id_/"),
    },
    {
        "id": "e46fanatics-diy",
        "parser": "xenforo",
        "publisher": "E46 Fanatics",
        "section": "DIY Guides",
        "series": "3 Series",
        "chassis": ["E46"],
        "origin": "https://www.e46fanatics.com",
        "thread_url": "",
        "pages": lambda n: "https://www.e46fanatics.com/forums/diy-guides.27/"
        if n == 1
        else f"https://www.e46fanatics.com/forums/diy-guides.27/page-{n}",
        "prefixes": ("2020id_/", "2018id_/", "2024id_/"),
    },
]


EXACT_PAGES = {
    ("e90post-diy", 1): "https://web.archive.org/web/20241229122836id_/https://www.e90post.com/forums/forumdisplay.php?f=172",
    ("f30post-diy", 1): "https://web.archive.org/web/20250708175355id_/https://f30.bimmerpost.com/forums/forumdisplay.php?f=429",
    ("g30post-diy", 1): "https://web.archive.org/web/20201112023206id_/https://g30.bimmerpost.com/forums/forumdisplay.php?f=687",
}


def fetch_archived(url: str, prefixes: tuple[str, ...], exact: str = "") -> tuple[str, str]:
    if exact:
        code, text = crawl.curl(exact, timeout=45)
        if code == 200 and ("thread_title_" in text or "structItem-title" in text):
            return exact, text
    for prefix in prefixes:
        archive = f"https://web.archive.org/web/{prefix}{url}"
        code, text = crawl.curl(archive, timeout=45)
        has_threads = "thread_title_" in text or "structItem-title" in text
        if code != 200 or not has_threads:
            continue
        if "<title>Wayback Machine" in text[:500] and "thread_title_" not in text:
            continue
        return archive, text
    return "", ""


def forum_records(max_pages: int = 28) -> list[dict]:
    found = []
    for source in FORUMS:
        empty_run = 0
        for page in range(1, max_pages + 1):
            page_url = source["pages"](page)
            archive, text = fetch_archived(page_url, source["prefixes"], EXACT_PAGES.get((source["id"], page), ""))
            if source["parser"] == "vbulletin":
                rows = crawl.parse_vbulletin(text, source["origin"]) if text else []
            else:
                rows = crawl.parse_xenforo(text) if text else []
            print(f"  {source['id']} p{page}: {len(rows)}", flush=True)
            if not rows:
                empty_run += 1
                if empty_run >= 3:
                    break
                continue
            empty_run = 0
            for row in rows:
                record = crawl.record_from_thread(source, row, archive, page_url)
                if record:
                    found.append(record)
            time.sleep(0.15)
    return found


def fcp_records(max_pages: int = 8) -> list[dict]:
    records = []
    seen = set()
    for page in range(1, max_pages + 1):
        url = "https://www.fcpeuro.com/blog/tag/bmw" if page == 1 else f"https://www.fcpeuro.com/blog/tag/bmw?page={page}"
        code, text = crawl.curl(url, timeout=30)
        hrefs = re.findall(r'href="(https://www\.fcpeuro\.com/blog/[^"?#]+|/blog/[^"?#]+)"', text or "")
        added = 0
        for href in hrefs:
            full = href if href.startswith("http") else "https://www.fcpeuro.com" + href
            if "/tag/" in full or full.rstrip("/").endswith("/blog"):
                continue
            if full in seen:
                continue
            seen.add(full)
            code_a, art = crawl.curl(full, timeout=30)
            if code_a != 200 or len(art) < 3000:
                continue
            h1 = re.search(r"<h1[^>]*>(.*?)</h1>", art, re.I | re.S)
            title = crawl.strip_tags(h1.group(1)) if h1 else ""
            if len(title) < 8:
                continue
            blob = title + " " + art[:5000]
            if not re.search(r"\bBMW\b|E46|E90|E39|E60|F30|G20|G30|3 Series|5 Series", blob):
                continue
            if not crawl.PROCEDURE_HINT.search(title):
                continue
            photos = len(
                {
                    name.group(1)
                    for src in re.findall(r'<img[^>]+src="([^"]+)"', art, re.I)
                    if (name := re.search(r"/([^/?]+\.(?:jpe?g|png|webp))", src, re.I))
                    and not re.search(r"logo|icon|sprite|avatar", src, re.I)
                }
            )
            record = {
                "id": "fcp-" + __import__("hashlib").sha1(full.encode()).hexdigest()[:12],
                "source_id": "fcpeuro-blog",
                "source_kind": "fcpeuro",
                "publisher": "FCP Euro",
                "section": "BMW blog tag",
                "url": full,
                "listing_url": url,
                "retrieved_via": full,
                "retrieved": crawl.RETRIEVED,
                "title": title,
                "procedure": title,
                "series": "5 Series" if re.search(r"5 series|e39|e60|f10|g30", title, re.I) else "3 Series"
                if re.search(r"3 series|e30|e36|e46|e90|f30|g20", title, re.I)
                else "BMW",
                "chassis": crawl.chassis_in(blob),
                "engines": crawl.engines_in(blob),
                "applies_to": [],
                "tools": crawl.visible_tools(art),
                "photo_count": photos or None,
                "attachments_visible": None,
                "replies": None,
                "views": None,
                "sticky": False,
                "project_time": None,
                "license_note": "FCP Euro blog. Copyright FCP Euro. Title, URL, tool phrases and photo count only.",
            }
            record["quality_tier"] = crawl.quality_tier(record)
            records.append(record)
            added += 1
            time.sleep(0.05)
        print(f"  fcp page {page}: {added}", flush=True)
        if added == 0 and page > 1:
            break
    return records


def main() -> None:
    corpus_path = ROOT / "diy" / "corpus.jsonl"
    existing = []
    if corpus_path.exists():
        existing = [json.loads(line) for line in corpus_path.read_text().splitlines() if line.strip()]
    bare_hosts = {
        "https://www.e46fanatics.com",
        "https://www.e90post.com",
        "https://f30.bimmerpost.com",
        "https://g20.bimmerpost.com",
        "https://g30.bimmerpost.com",
    }
    existing = [row for row in existing if row.get("url", "").rstrip("/") not in bare_hosts]
    by_url = {row["url"]: row for row in existing}
    print(f"existing {len(by_url)}", flush=True)
    fresh = forum_records() + fcp_records()
    excluded = []
    added = 0
    for record in fresh:
        reason = crawl.exclusion_reason(record["title"])
        if reason:
            excluded.append({"url": record["url"], "title": record["title"], "reason": reason, "retrieved": crawl.RETRIEVED})
            continue
        record.setdefault("quality_tier", crawl.quality_tier(record))
        if record["quality_tier"] == "D" and not crawl.PROCEDURE_HINT.search(record["title"]):
            continue
        if record["url"] in by_url:
            continue
        by_url[record["url"]] = record
        added += 1
    rows = sorted(by_url.values(), key=lambda row: (row.get("source_kind", ""), row.get("series", ""), row.get("title", "").lower()))
    with corpus_path.open("w") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    excluded_path = ROOT / "diy" / "excluded.jsonl"
    previous = []
    if excluded_path.exists():
        previous = [json.loads(line) for line in excluded_path.read_text().splitlines() if line.strip()]
    with excluded_path.open("w") as handle:
        for row in previous + excluded:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    by_source, by_tier = {}, {}
    photos = 0
    for row in rows:
        by_source[row["source_id"]] = by_source.get(row["source_id"], 0) + 1
        by_tier[row["quality_tier"]] = by_tier.get(row["quality_tier"], 0) + 1
        if row.get("photo_count"):
            photos += 1
    stats = {
        "retrieved": crawl.RETRIEVED,
        "corpus_records": len(rows),
        "excluded_records": len(previous) + len(excluded),
        "records_with_photo_count": photos,
        "added_this_pass": added,
        "by_source": by_source,
        "by_tier": by_tier,
    }
    (ROOT / "diy" / "stats.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
