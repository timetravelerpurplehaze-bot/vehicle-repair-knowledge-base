#!/usr/bin/env python3
"""Collect public BMW 3/5 Series DIY metadata.

Live bimmerpost, Pelican, and Reddit pages often return 403 to this
environment. Listing pages are read from the Internet Archive when the
live request fails. Titles, URLs, applicability lines, reply counts,
attachment counts, figure captions, and tool phrases are taken from the
retrieved HTML. Nothing is filled in when it is not on the page.

Outputs (under datasets/oem-access-diy-eval/diy/):
  corpus.jsonl     kept write-ups
  excluded.jsonl   threads dropped as safety defeat, emissions defeat, or piracy
  facts.jsonl      short excerpts used to ground the eval set
  crawl_log.jsonl  one line per fetched URL
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

ROOT = Path(__file__).resolve().parents[1]
DIY = ROOT / "diy"
CACHE = Path("/tmp/oem-diy-cache")
CACHE.mkdir(parents=True, exist_ok=True)
DIY.mkdir(parents=True, exist_ok=True)

RETRIEVED = "2026-11-25"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

ENGINE_RE = re.compile(
    r"\b(M10|M20|M30|M40|M42|M43|M44|M50|M52TU|M52|M54|M56|M57|M62|"
    r"N42|N46|N47|N51|N52|N54|N55|N20|N26|N62|N63|"
    r"B46|B47|B48|B57|B58|S54|S55|S58|S62|S63)\b"
)
CHASSIS_RE = re.compile(
    r"\b(E21|E30|E36|E46|E90|E91|E92|E93|F30|F31|F32|F34|F36|G20|G21|G22|"
    r"E12|E28|E34|E39|E60|E61|F10|F11|G30|G31|G60)\b",
    re.I,
)

EXCLUDE_RULES = [
    (
        re.compile(
            r"airbag.{0,30}bypass|occupancy sensor bypass|seat.?occupancy bypass|"
            r"seatbelt bypass|bypass the airbag",
            re.I,
        ),
        "safety_defeat_restraint",
    ),
    (
        re.compile(
            r"\b(catless|de-?cat|cat delete|delete (?:the )?(?:cats|catalytic)|"
            r"sap delete|secondary air.{0,20}delete|dpf delete|egr delete|"
            r"o2 spacer|cel (?:delete|off)|straight[- ]pipe|defeat device)\b",
            re.I,
        ),
        "emissions_defeat",
    ),
    (
        re.compile(
            r"\b(fsc generator|token master|ista\+?\s*(?:free|download)|"
            r"free (?:download|ista)|keygen|warez)\b",
            re.I,
        ),
        "circumventing_access_or_pirated_software",
    ),
    (
        re.compile(
            r"immobilizer (?:delete|bypass|defeat)|key clone|clone (?:the )?key",
            re.I,
        ),
        "security_defeat",
    ),
]

PROCEDURE_HINT = re.compile(
    r"\b(diy|how to|guide|replac\w+|install\w*|retrofit|rebuild|repair|"
    r"remov\w+|swap|chang\w+|adjust\w*|bleed|flush|torque|service)\b",
    re.I,
)

TOOL_RE = re.compile(
    r"\b(\d+(?:\.\d+)?\s*mm(?:\s+\w+){0,2}\s+(?:socket|wrench|allen|triple square|torx)|"
    r"\bT\d{2}\s+torx|\btorque wrench\b|\bflathead screwdriver\b|\bjack stands?\b|"
    r"\bfloor jack\b|\btrim tool\b|\bhose clamp pliers\b|\bscan tool\b|"
    r"\bOBD(?:-?II)? scanner\b)",
    re.I,
)

QUANTITY_RE = re.compile(
    r"([^.!?\n]{0,70}\b(?:\d+(?:\.\d+)?\s*(?:Nm|N·m|ft-?lbs?|lb-?ft|quarts?|liters?|litres?))\b[^.!?\n]{0,70})",
    re.I,
)


def curl(url: str, timeout: int = 45) -> tuple[int, str]:
    key = hashlib.sha256(url.encode()).hexdigest()[:20]
    dest = CACHE / f"{key}.html"
    code_path = CACHE / f"{key}.code"
    if dest.exists() and dest.stat().st_size > 400 and code_path.exists():
        return int(code_path.read_text().strip() or "0"), dest.read_text(errors="replace")
    proc = subprocess.run(
        [
            "curl",
            "-sS",
            "--http1.1",
            "-L",
            "--compressed",
            "-A",
            UA,
            "-H",
            "Accept: text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
            "-m",
            str(timeout),
            "-o",
            str(dest),
            "-w",
            "%{http_code}",
            url,
        ],
        capture_output=True,
        text=True,
    )
    code_txt = (proc.stdout or "0").strip()[-3:]
    try:
        code = int(code_txt)
    except ValueError:
        code = 0
    code_path.write_text(str(code))
    if proc.returncode != 0 or not dest.exists():
        return code, ""
    raw = dest.read_bytes()
    if raw[:2] == b"\x1f\x8b":
        import gzip

        try:
            raw = gzip.decompress(raw)
        except OSError:
            pass
    text = raw.decode("utf-8", "replace")
    dest.write_text(text)
    return code, text


BLOCKED_HOSTS = (
    "pelicanparts.com",
    "bimmerpost.com",
    "5post.com",
    "e90post.com",
    "e46fanatics.com",
    "bimmerforums.com",
    "realoem.com",
    "reddit.com",
)


def usable_html(text: str) -> bool:
    if len(text) < 4000:
        return False
    head = text[:2500].lower()
    if "just a moment" in head or "access denied" in head:
        return False
    if "wayback machine has not archived" in head or "robotcheck" in head:
        return False
    if "<title>wayback machine" in head and "diy" not in text.lower() and "technical" not in text.lower():
        return False
    return True


def wayback(url: str) -> tuple[str, str]:
    """Return (fetched_url, html). Live first, except hosts that block this client."""
    host = urlparse(url).netloc.lower()
    if not any(blocked in host for blocked in BLOCKED_HOSTS):
        code, text = curl(url, timeout=25)
        if code == 200 and usable_html(text):
            return url, text
    # A year-prefix Wayback URL redirects to the closest capture.
    for year in ("2026", "2024", "2021", "2018"):
        archive = f"https://web.archive.org/web/{year}/{url}"
        code, text = curl(archive, timeout=50)
        if code == 200 and usable_html(text):
            return archive, text
    return "", ""


def strip_tags(fragment: str) -> str:
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    fragment = html.unescape(fragment)
    return re.sub(r"\s+", " ", fragment).strip()


def exclusion_reason(title: str) -> str | None:
    for pattern, reason in EXCLUDE_RULES:
        if pattern.search(title):
            return reason
    return None


def engines_in(text: str) -> list[str]:
    found = []
    for match in ENGINE_RE.findall(text or ""):
        if match not in found:
            found.append(match)
    return found


def chassis_in(text: str) -> list[str]:
    found = []
    for match in CHASSIS_RE.findall(text or ""):
        code = match.upper()
        if code not in found:
            found.append(code)
    return found


def quality_tier(record: dict) -> str:
    kind = record.get("source_kind")
    replies = record.get("replies")
    if kind in {"pelican", "fcpeuro", "publisher"}:
        if record.get("applies_to") or record.get("photo_count"):
            return "A"
        return "B"
    title = record.get("title") or ""
    sticky = bool(record.get("sticky"))
    procedural = bool(PROCEDURE_HINT.search(title))
    if not procedural:
        return "D"
    if sticky and (replies or 0) >= 20:
        return "A"
    if (replies or 0) >= 15 or (sticky and procedural):
        return "B"
    if (replies or 0) >= 3 or procedural:
        return "C"
    return "D"


def log(entry: dict, handle) -> None:
    handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    handle.flush()


def parse_vbulletin(page_html: str, base: str) -> list[dict]:
    rows = []
    for match in re.finditer(r'id="thread_title_(\d+)"[^>]*>(.*?)</a>', page_html, re.I | re.S):
        tid = match.group(1)
        title = strip_tags(match.group(2))
        if len(title) < 6:
            continue
        window_before = page_html[max(0, match.start() - 400) : match.start()]
        window_after = page_html[match.end() : match.end() + 1800]
        sticky = "Sticky:" in window_before or "Sticky:" in window_after[:200]
        stats = re.search(r'title="Replies:\s*([\d,]+),\s*Views:\s*([\d,]+)"', window_after)
        replies = int(stats.group(1).replace(",", "")) if stats else None
        views = int(stats.group(2).replace(",", "")) if stats else None
        attach = re.search(r'title="(\d+)\s+Attachment', window_before + window_after)
        rows.append(
            {
                "thread_id": tid,
                "title": title,
                "sticky": sticky,
                "replies": replies,
                "views": views,
                "attachments_visible": int(attach.group(1)) if attach else None,
                "path": f"showthread.php?t={tid}",
            }
        )
    # de-dupe by thread id, keep first
    seen = set()
    out = []
    for row in rows:
        if row["thread_id"] in seen:
            continue
        seen.add(row["thread_id"])
        out.append(row)
    return out


def parse_xenforo(page_html: str) -> list[dict]:
    rows = []
    blocks = re.split(r'<h3 class="structItem-title">', page_html)
    for block in blocks[1:]:
        link = re.search(r'href="([^"]*threads/[^"]+)"[^>]*>(.*?)</a>', block, re.I | re.S)
        if not link:
            continue
        title = strip_tags(link.group(2))
        if len(title) < 6:
            continue
        href = html.unescape(link.group(1))
        replies_m = re.search(r'title="([\d,]+)\s+Replies"', block)
        views_m = re.search(r'title="([\d,]+)\s+Views"', block)
        sticky = "Pinned" in block[:1500] or 'title="Sticky"' in block[:1500]
        rows.append(
            {
                "thread_id": href.rstrip("/").split("/")[-1],
                "title": title,
                "href": href,
                "sticky": sticky,
                "replies": int(replies_m.group(1).replace(",", "")) if replies_m else None,
                "views": int(views_m.group(1).replace(",", "")) if views_m else None,
                "attachments_visible": None,
            }
        )
    seen = set()
    out = []
    for row in rows:
        if row["thread_id"] in seen:
            continue
        seen.add(row["thread_id"])
        out.append(row)
    return out


def record_from_thread(source: dict, row: dict, archive_url: str, page_url: str) -> dict:
    title = row["title"]
    if source["parser"] == "vbulletin":
        url = source["thread_url"].format(tid=row["thread_id"])
    else:
        url = canonical_url(row["href"], source["origin"] + "/")
        if not url or url.rstrip("/") == source["origin"].rstrip("/"):
            return None
    chassis = list(source["chassis"])
    for code in chassis_in(title):
        if code not in chassis:
            chassis.append(code)
    return {
        "id": f"{source['id']}-{row['thread_id']}",
        "source_id": source["id"],
        "source_kind": "forum",
        "publisher": source["publisher"],
        "section": source["section"],
        "url": url,
        "listing_url": page_url,
        "retrieved_via": archive_url if "web.archive.org" in archive_url else page_url,
        "retrieved": RETRIEVED,
        "title": title,
        "procedure": re.sub(r"^(?:\[DIY\]|DIY|How to)\s*[:\-]\s*", "", title, flags=re.I).strip(),
        "series": source["series"],
        "chassis": chassis,
        "engines": engines_in(title),
        "applies_to": [],
        "tools": [],
        "photo_count": None,
        "attachments_visible": row.get("attachments_visible"),
        "replies": row.get("replies"),
        "views": row.get("views"),
        "sticky": row.get("sticky"),
        "project_time": None,
        "license_note": (
            "Forum post is copyrighted by its author. This record stores the public "
            "title, URL, and listing counters only."
        ),
    }


VB_SOURCES = [
    {
        "id": "e90post-diy",
        "parser": "vbulletin",
        "publisher": "E90Post",
        "section": "DIY Guides",
        "series": "3 Series",
        "chassis": ["E90", "E91", "E92", "E93"],
        "origin": "https://www.e90post.com",
        "page_url": "https://www.e90post.com/forums/forumdisplay.php?f=172&order=desc&page={page}",
        "thread_url": "https://www.e90post.com/forums/showthread.php?t={tid}",
    },
    {
        "id": "f30post-diy",
        "parser": "vbulletin",
        "publisher": "F30Post",
        "section": "F30 DIYs and Coding Discussions",
        "series": "3 Series",
        "chassis": ["F30", "F31", "F32", "F34", "F36"],
        "origin": "https://f30.bimmerpost.com",
        "page_url": "https://f30.bimmerpost.com/forums/forumdisplay.php?f=429&order=desc&page={page}",
        "thread_url": "https://f30.bimmerpost.com/forums/showthread.php?t={tid}",
    },
    {
        "id": "g20post-diy",
        "parser": "vbulletin",
        "publisher": "g20.bimmerpost",
        "section": "DIYs and Coding Discussions",
        "series": "3 Series",
        "chassis": ["G20", "G21", "G22"],
        "origin": "https://g20.bimmerpost.com",
        "page_url": "https://g20.bimmerpost.com/forums/forumdisplay.php?f=785&order=desc&page={page}",
        "thread_url": "https://g20.bimmerpost.com/forums/showthread.php?t={tid}",
    },
    {
        "id": "g30post-diy",
        "parser": "vbulletin",
        "publisher": "g30.bimmerpost",
        "section": "DIY Discussions / Guides / Instructions",
        "series": "5 Series",
        "chassis": ["G30", "G31"],
        "origin": "https://g30.bimmerpost.com",
        "page_url": "https://g30.bimmerpost.com/forums/forumdisplay.php?f=687&order=desc&page={page}",
        "thread_url": "https://g30.bimmerpost.com/forums/showthread.php?t={tid}",
    },
]

XE_SOURCES = [
    {
        "id": "e46fanatics-diy",
        "parser": "xenforo",
        "publisher": "E46 Fanatics",
        "section": "DIY Guides",
        "series": "3 Series",
        "chassis": ["E46"],
        "origin": "https://www.e46fanatics.com",
        "page_url": "https://www.e46fanatics.com/forums/diy-guides.27/{page}",
        "thread_url": "",
    }
]


def page_variants(source: dict, page: int) -> str:
    if source["parser"] == "xenforo":
        if page == 1:
            return "https://www.e46fanatics.com/forums/diy-guides.27/"
        return f"https://www.e46fanatics.com/forums/diy-guides.27/page-{page}"
    return source["page_url"].format(page=page)


def crawl_forum(source: dict, max_pages: int, log_handle) -> list[dict]:
    records = []
    seen_ids: set[str] = set()
    for page in range(1, max_pages + 1):
        page_url = page_variants(source, page)
        archive_url, text = wayback(page_url)
        n_threads = 0
        new_rows = []
        if text:
            rows = parse_vbulletin(text, source["origin"]) if source["parser"] == "vbulletin" else parse_xenforo(text)
            n_threads = len(rows)
            for row in rows:
                if row["thread_id"] in seen_ids:
                    continue
                seen_ids.add(row["thread_id"])
                record = record_from_thread(source, row, archive_url, page_url)
                if record:
                    new_rows.append(record)
        log(
            {
                "kind": "forum_page",
                "source": source["id"],
                "page": page,
                "page_url": page_url,
                "archive_url": archive_url,
                "threads_on_page": n_threads,
                "new_threads": len(new_rows),
            },
            log_handle,
        )
        print(f"  {source['id']} p{page}: {len(new_rows)} new / {n_threads} parsed", flush=True)
        if not new_rows:
            break
        records.extend(new_rows)
        time.sleep(0.25)
    return records


PELICAN_INDEXES = [
    ("e21", "3 Series", ["E21"], "https://www.pelicanparts.com/BMW/techarticles/tech_main_e21.htm"),
    ("e12", "5 Series", ["E12"], "https://www.pelicanparts.com/BMW/techarticles/tech_main_e12.htm"),
    ("e30", "3 Series", ["E30"], "https://www.pelicanparts.com/BMW/techarticles/tech_main_e30.htm"),
    ("e36", "3 Series", ["E36"], "https://www.pelicanparts.com/BMW/techarticles/tech_main_e36.htm"),
    ("e46", "3 Series", ["E46"], "https://www.pelicanparts.com/BMW/techarticles/tech_main_e46.htm"),
    ("e90", "3 Series", ["E90", "E91", "E92", "E93"], "https://www.pelicanparts.com/BMW/techarticles/tech_main_e90.htm"),
    ("f30", "3 Series", ["F30", "F31", "F32", "F34"], "https://www.pelicanparts.com/techarticles/BMW_F30_Tech.htm"),
    ("e28", "5 Series", ["E28"], "https://www.pelicanparts.com/BMW/techarticles/tech_main_e28.htm"),
    ("e34", "5 Series", ["E34"], "https://www.pelicanparts.com/BMW/techarticles/tech_main_e34.htm"),
    ("e39", "5 Series", ["E39"], "https://www.pelicanparts.com/BMW/techarticles/tech_main_E39.htm"),
    ("e60", "5 Series", ["E60", "E61"], "https://www.pelicanparts.com/BMW/techarticles/tech_main_e60.htm"),
    ("f10", "5 Series", ["F10", "F11"], "https://www.pelicanparts.com/techarticles/BMW_F10_Tech.htm"),
    ("g30", "5 Series", ["G30", "G31"], "https://www.pelicanparts.com/techarticles/BMW_G30_Tech.htm"),
]


# Wayback rewrites links to /web/<timestamp>/https://original or /web/<timestamp>id_/https://original.
WAYBACK_ORIGINAL = re.compile(r"/web/\d+(?:[a-z]{2}_)?/(https?://.+)", re.I)


def canonical_url(href: str, base: str) -> str:
    """Turn a Wayback-rewritten href back into the original public URL."""
    href = html.unescape(href).strip()
    match = WAYBACK_ORIGINAL.search(href)
    if match:
        href = match.group(1)
    elif href.startswith("/web/"):
        return ""
    if href.startswith("http://") and "pelicanparts.com" in href:
        href = "https://" + href[len("http://") :]
    if href.startswith("http"):
        return href.split("#")[0].split("?")[0]
    if not href or href.startswith(("javascript:", "mailto:")):
        return ""
    joined = urljoin(base, href)
    return joined.split("#")[0].split("?")[0]


def parse_pelican_index(page_html: str, index_url: str, series: str, chassis: list[str]) -> list[dict]:
    records = []
    category = ""
    # Walk h2 category headers and article cards in document order.
    for match in re.finditer(
        r'<h2 class="h4_formatted[^"]*"[^>]*>(.*?)</h2>|<a href="([^"]+\.htm)"[^>]*>\s*(.*?)</a>',
        page_html,
        re.I | re.S,
    ):
        if match.group(1) is not None:
            category = strip_tags(match.group(1))
            category = re.sub(r"\(\d+\)\s*$", "", category).strip()
            continue
        href, inner = match.group(2), match.group(3)
        if "techarticle" not in href.lower() and "/BMW/" not in href and "BMW" not in href:
            # model indexes mix catalog links; keep only tech article paths
            if not re.search(r"/(?:BMW/techarticles|techarticles)/", href, re.I):
                continue
        h3 = re.search(r"<h3[^>]*>(.*?)</h3>", inner, re.I | re.S)
        if not h3:
            continue
        title = strip_tags(h3.group(1))
        if len(title) < 4:
            continue
        url = canonical_url(href, index_url)
        if url.rstrip("/").endswith(urlparse(index_url).path.rstrip("/")):
            continue
        time_m = re.search(r"Project Time:\s*([^<]+)", inner, re.I)
        applies = [
            strip_tags(line)
            for line in re.findall(r"Applies to:\s*(?:<br\s*/?>)?(.*?)(?:<br|</div>)", inner, re.I | re.S)
        ]
        # The index often puts each model on its own <br>.
        applies = []
        apply_block = re.search(r"Applies to:\s*(.*?)</div>", inner, re.I | re.S)
        if apply_block:
            chunk = apply_block.group(1)
            applies = [strip_tags(part) for part in re.split(r"<br\s*/?>", chunk) if strip_tags(part)]
        if not url or url.rstrip("/") == index_url.rstrip("/"):
            continue
        if re.search(r"tech_main(?:_[A-Za-z0-9]+)?\.htm$", url, re.I):
            continue
        records.append(
            {
                "title": title,
                "url": url,
                "category": category,
                "project_time": strip_tags(time_m.group(1)) if time_m else None,
                "applies_to": [a for a in applies if a and not a.lower().startswith("applies")],
                "series": series,
                "chassis": chassis,
            }
        )
    if len(records) >= 3:
        return records
    # Older Pelican indexes are a bullet list of anchors, not h3 cards.
    for href, inner in re.findall(r'href="([^"]+\.htm)"[^>]*>\s*(.*?)</a>', page_html, re.I | re.S):
        if "techarticle" not in href.lower():
            continue
        url = canonical_url(href, index_url)
        if not url or re.search(r"tech_main(?:_[A-Za-z0-9]+)?\.htm$", url, re.I):
            continue
        title = strip_tags(inner)
        if len(title) < 3 or title.lower() in {"bmw how to articles"}:
            slug = url.rstrip("/").rsplit("/", 1)[-1].replace(".htm", "")
            slug = re.sub(r"^\d+[-_]", "", slug).replace("_", " ").replace("-", " ")
            title = re.sub(r"\s+", " ", slug).strip()
        if len(title) < 3:
            continue
        records.append(
            {
                "title": title,
                "url": url,
                "category": "",
                "project_time": None,
                "applies_to": [],
                "series": series,
                "chassis": chassis,
            }
        )
    return records


def content_photo_count(article_html: str, article_url: str) -> int | None:
    slug = urlparse(article_url).path.rsplit("/", 1)[-1].replace(".htm", "")
    pics = set()
    for src in re.findall(r'(?:src|data-src)="([^"]+)"', article_html, re.I):
        src = re.sub(r"https://web\.archive\.org/web/\d+\w*_/", "", html.unescape(src))
        if slug[:24] not in src and "/images_" not in src:
            continue
        name = re.search(r"(pic\d+)\.(?:jpe?g|png|webp)", src, re.I)
        if name:
            pics.add(name.group(1).lower())
    return len(pics) if pics else None


def figure_captions(article_html: str) -> list[dict]:
    text = re.sub(r"<script[\s\S]*?</script>", " ", article_html, flags=re.I)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    captions = []
    for match in re.finditer(r"Figure\s+(\d+)\s+(.{12,180}?)(?=Figure\s+\d+\s+|Parts Required:|Comments and Suggestions|$)", text):
        caption = match.group(2).strip(" -:")
        if len(caption) < 12:
            continue
        captions.append({"n": int(match.group(1)), "excerpt": caption[:180]})
        if len(captions) >= 8:
            break
    return captions


def quantity_excerpts(article_html: str) -> list[str]:
    text = re.sub(r"<script[\s\S]*?</script>", " ", article_html, flags=re.I)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    found = []
    for match in QUANTITY_RE.finditer(text):
        sentence = match.group(1).strip()
        if len(sentence) < 12 or sentence in found:
            continue
        # Drop archive chrome and script leftovers.
        if "function" in sentence or "http" in sentence or "wayback" in sentence.lower():
            continue
        found.append(sentence[:200])
        if len(found) >= 6:
            break
    return found


def visible_tools(article_html: str) -> list[str]:
    text = re.sub(r"<script[\s\S]*?</script>", " ", article_html, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(re.sub(r"\s+", " ", text))
    tools = []
    for match in TOOL_RE.finditer(text):
        tool = re.sub(r"\s+", " ", match.group(1)).strip()
        if tool.lower() not in {t.lower() for t in tools}:
            tools.append(tool)
        if len(tools) >= 8:
            break
    return tools


IN_SCOPE = re.compile(
    r"\b(3[\s-]?Series|5[\s-]?Series|E21|E30|E36|E46|E90|E91|E92|E93|F30|F31|F32|"
    r"G20|G21|E12|E28|E34|E39|E60|E61|F10|F11|G30|G31|G60|"
    r"318i|320i|323i|325i|328i|330i|335i|340i|525i|528i|530i|535i|540i|550i|M3|M5)\b",
    re.I,
)


def in_scope_article(applies_to: list[str], title: str, fallback_chassis: list[str]) -> bool:
    text = " ".join(applies_to) + " " + title
    if applies_to and not IN_SCOPE.search(text):
        return False
    if not applies_to and not fallback_chassis:
        return False
    return True


def crawl_pelican(log_handle, fact_handle, enrich_budget: int = 220) -> list[dict]:
    records = []
    seen_urls = set()
    enriched = 0
    for gen, series, chassis, index_url in PELICAN_INDEXES:
        archive_url, text = wayback(index_url)
        parsed = parse_pelican_index(text, index_url, series, chassis) if text else []
        log(
            {
                "kind": "pelican_index",
                "generation": gen,
                "index_url": index_url,
                "archive_url": archive_url,
                "articles": len(parsed),
            },
            log_handle,
        )
        print(f"  pelican {gen}: {len(parsed)} articles", flush=True)
        if not parsed:
            continue
        for item in parsed:
            if not item["url"] or item["url"] in seen_urls:
                continue
            if not in_scope_article(item["applies_to"], item["title"], chassis):
                continue
            seen_urls.add(item["url"])
            art_archive, art_html = "", ""
            if enriched < enrich_budget:
                art_archive, art_html = wayback(item["url"])
                enriched += 1
                if enriched % 20 == 0:
                    print(f"    enriched {enriched}", flush=True)
            photos = content_photo_count(art_html, item["url"]) if art_html else None
            captions = figure_captions(art_html) if art_html else []
            tools = visible_tools(art_html) if art_html else []
            quantities = quantity_excerpts(art_html) if art_html else []
            title = item["title"]
            if art_html:
                h1 = re.search(r"<h1[^>]*>(.*?)</h1>", art_html, re.I | re.S)
                if h1:
                    h1_text = strip_tags(h1.group(1))
                    if 4 < len(h1_text) < 140:
                        title = h1_text
            record = {
                "id": "pelican-" + hashlib.sha1(item["url"].encode()).hexdigest()[:12],
                "source_id": f"pelican-{gen}",
                "source_kind": "pelican",
                "publisher": "Pelican Parts",
                "section": item["category"] or gen,
                "url": item["url"],
                "listing_url": index_url,
                "retrieved_via": art_archive or archive_url,
                "retrieved": RETRIEVED,
                "title": title,
                "procedure": title,
                "series": series,
                "chassis": list(dict.fromkeys(chassis_in(title + " " + " ".join(item["applies_to"])) or chassis)),
                "engines": engines_in(title + " " + " ".join(item["applies_to"])),
                "applies_to": item["applies_to"],
                "tools": tools,
                "photo_count": photos,
                "attachments_visible": None,
                "replies": None,
                "views": None,
                "sticky": False,
                "project_time": item["project_time"],
                "figure_count_visible": len(captions) if captions else None,
                "license_note": (
                    "Pelican Parts technical article. Copyright Pelican Parts. "
                    "Record stores the public index title, applicability line, URL, "
                    "visible tool phrases, and a photo count. Procedure text is not copied."
                ),
            }
            record["quality_tier"] = quality_tier(record)
            records.append(record)
            if captions or quantities:
                fact_handle.write(
                    json.dumps(
                        {
                            "url": item["url"],
                            "title": title,
                            "series": series,
                            "chassis": record["chassis"],
                            "engines": record["engines"],
                            "applies_to": item["applies_to"],
                            "retrieved": RETRIEVED,
                            "retrieved_via": art_archive,
                            "figures": captions,
                            "quantities": quantities,
                            "tools": tools,
                            "photo_count": photos,
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )
            if art_html:
                time.sleep(0.05)
    return records


def crawl_fcp(log_handle, fact_handle, max_pages: int = 12) -> list[dict]:
    records = []
    seen = set()
    for page in range(1, max_pages + 1):
        url = "https://www.fcpeuro.com/blog/tag/bmw" if page == 1 else f"https://www.fcpeuro.com/blog/tag/bmw?page={page}"
        code, text = curl(url, timeout=30)
        links = re.findall(r'href="(https://www\.fcpeuro\.com/blog/[^"?#]+|/blog/[^"?#]+)"[^>]*>(.*?)</a>', text or "", re.I | re.S)
        if not links:
            links = re.findall(r'href="(/blog/[^"?#]+)"', text or "")
            links = [(href, "") for href in links]
        new = 0
        for href, inner in links:
            full = href if href.startswith("http") else "https://www.fcpeuro.com" + href
            if full.rstrip("/") in {"https://www.fcpeuro.com/blog", "https://www.fcpeuro.com/blog/tag/bmw"}:
                continue
            if any(part in full for part in ["/tag/", "/page/", "/author/", "/category/"]):
                continue
            if full in seen:
                continue
            title = strip_tags(inner) if inner else ""
            if len(title) < 8:
                # title may live in a heading near the href; skip empties and fill on article fetch
                title = ""
            seen.add(full)
            if not re.search(r"bmw|e46|e90|e39|e60|f30|g20|g30|n5[245]|n20|b58|b48", full + " " + title, re.I):
                # tag page should already be BMW; keep it
                pass
            code_a, art = curl(full, timeout=30)
            if code_a != 200 or len(art) < 2000:
                log({"kind": "fcp_article_miss", "url": full, "code": code_a}, log_handle)
                continue
            h1 = re.search(r"<h1[^>]*>(.*?)</h1>", art, re.I | re.S)
            if h1:
                title = strip_tags(h1.group(1)) or title
            if len(title) < 8:
                continue
            if not re.search(r"\bBMW\b|E46|E90|E39|E60|F30|G20|G30|3 Series|5 Series", art[:8000], re.I):
                continue
            photos = len(
                {
                    re.search(r"/([^/?]+\.(?:jpe?g|png|webp))", html.unescape(src), re.I).group(1)
                    for src in re.findall(r'<img[^>]+src="([^"]+)"', art, re.I)
                    if re.search(r"\.(?:jpe?g|png|webp)", src, re.I)
                    and not re.search(r"logo|icon|sprite|avatar|badge", src, re.I)
                }
            )
            tools = visible_tools(art)
            captions = figure_captions(art)
            quantities = quantity_excerpts(art)
            record = {
                "id": "fcp-" + hashlib.sha1(full.encode()).hexdigest()[:12],
                "source_id": "fcpeuro-blog",
                "source_kind": "fcpeuro",
                "publisher": "FCP Euro",
                "section": "BMW blog tag",
                "url": full,
                "listing_url": url,
                "retrieved_via": full,
                "retrieved": RETRIEVED,
                "title": title,
                "procedure": title,
                "series": "3 Series" if re.search(r"\b(3 series|e46|e90|e36|e30|f30|g20)\b", title, re.I) else (
                    "5 Series" if re.search(r"\b(5 series|e39|e60|f10|g30)\b", title, re.I) else "BMW"
                ),
                "chassis": chassis_in(title + " " + art[:4000]),
                "engines": engines_in(title + " " + art[:4000]),
                "applies_to": [],
                "tools": tools,
                "photo_count": photos or None,
                "attachments_visible": None,
                "replies": None,
                "views": None,
                "sticky": False,
                "project_time": None,
                "figure_count_visible": len(captions) if captions else None,
                "license_note": (
                    "FCP Euro blog article. Copyright FCP Euro. Record stores title, URL, "
                    "visible tool phrases, and a photo count."
                ),
            }
            record["quality_tier"] = quality_tier(record)
            # How-to articles are the ones we keep. News posts stay at tier D and are filtered later.
            if not PROCEDURE_HINT.search(title) and "how" not in title.lower() and "diy" not in title.lower() and "replac" not in title.lower():
                record["quality_tier"] = "D"
            records.append(record)
            if captions or quantities:
                fact_handle.write(
                    json.dumps(
                        {
                            "url": full,
                            "title": title,
                            "series": record["series"],
                            "chassis": record["chassis"],
                            "engines": record["engines"],
                            "applies_to": [],
                            "retrieved": RETRIEVED,
                            "retrieved_via": full,
                            "figures": captions,
                            "quantities": quantities,
                            "tools": tools,
                            "photo_count": photos or None,
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )
            new += 1
            time.sleep(0.1)
        log({"kind": "fcp_page", "url": url, "code": code, "kept": new}, log_handle)
        print(f"  fcp page {page}: kept {new}", flush=True)
        if new == 0:
            break
    return records


def discover_more_forums(log_handle) -> list[dict]:
    """Pull DIY subforum URLs from archived bimmerforums and f10.5post homepages."""
    discovered = []
    seeds = [
        ("https://www.bimmerforums.com/forum/", "bimmerforums"),
        ("https://f10.5post.com/forums/", "f10post"),
        ("https://www.5post.com/", "5post"),
    ]
    for url, name in seeds:
        archive_url, text = wayback(url)
        log({"kind": "discover", "name": name, "url": url, "archive_url": archive_url, "bytes": len(text)}, log_handle)
        if not text:
            print(f"  discover {name}: no page", flush=True)
            continue
        hrefs = re.findall(r'href="([^"]*forumdisplay\.php\?[^"]+)"[^>]*>(.*?)</a>', text, re.I | re.S)
        for href, inner in hrefs:
            label = strip_tags(inner)
            if not re.search(r"DIY|do.it.yourself|common problems", label, re.I):
                continue
            full = urljoin(url, html.unescape(href))
            full = re.sub(r"&amp;", "&", full)
            full = re.sub(r"[&?]s=[^&]+", "", full)
            chassis = chassis_in(label + " " + full)
            series = "5 Series" if re.search(r"\b5\b|E39|E60|E34|E28|E12|F10|G30|G60", label) else (
                "3 Series" if re.search(r"\b3\b|E46|E36|E30|E90|F30|G20", label) else "BMW"
            )
            if not chassis and series == "BMW":
                continue
            parsed = urlparse(full)
            origin = f"{parsed.scheme}://{parsed.netloc}"
            base = full.split("?")[0].rsplit("/", 1)[0]
            discovered.append(
                {
                    "id": name + "-" + hashlib.sha1(full.encode()).hexdigest()[:8],
                    "parser": "vbulletin",
                    "publisher": "Bimmerforums" if "bimmerforums" in full else name,
                    "section": label[:120],
                    "series": series,
                    "chassis": chassis or (["F10", "F11"] if "f10" in full else []),
                    "origin": origin,
                    "page_url": full + ("&" if "?" in full else "?") + "page={page}",
                    "thread_url": base + "/showthread.php?t={tid}",
                }
            )
        print(f"  discover {name}: {len(discovered)} diy forums so far", flush=True)
    # unique by page url template
    uniq = []
    seen = set()
    for item in discovered:
        key = item["page_url"].split("page=")[0]
        if key in seen:
            continue
        seen.add(key)
        uniq.append(item)
    return uniq[:8]


def main() -> None:
    log_path = DIY / "crawl_log.jsonl"
    fact_path = DIY / "facts.jsonl"
    with log_path.open("w") as log_handle, fact_path.open("w") as fact_handle:
        print("Pelican indexes", flush=True)
        pelican = crawl_pelican(log_handle, fact_handle)
        print("FCP Euro BMW tag", flush=True)
        fcp = crawl_fcp(log_handle, fact_handle)
        print("Named DIY forums", flush=True)
        forum_records = []
        for source in VB_SOURCES + XE_SOURCES:
            forum_records.extend(crawl_forum(source, max_pages=18, log_handle=log_handle))
        print("Discover more DIY forums", flush=True)
        extra = discover_more_forums(log_handle)
        for source in extra:
            forum_records.extend(crawl_forum(source, max_pages=8, log_handle=log_handle))

    kept = []
    excluded = []
    for record in pelican + fcp + forum_records:
        record.setdefault("quality_tier", quality_tier(record))
        reason = exclusion_reason(record["title"])
        if reason:
            excluded.append(
                {
                    "url": record["url"],
                    "title": record["title"],
                    "source_id": record["source_id"],
                    "reason": reason,
                    "retrieved": RETRIEVED,
                }
            )
            continue
        if record["quality_tier"] == "D" and record["source_kind"] == "forum":
            # Keep procedural D threads; drop bare questions from the main corpus.
            if not PROCEDURE_HINT.search(record["title"]):
                continue
        if record["quality_tier"] == "D" and record["source_kind"] == "fcpeuro":
            continue
        kept.append(record)

    # Stable order: publishers first, then forums.
    kept.sort(key=lambda r: (r["source_kind"], r["series"], r["title"].lower()))
    corpus_path = DIY / "corpus.jsonl"
    with corpus_path.open("w") as handle:
        for record in kept:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    with (DIY / "excluded.jsonl").open("w") as handle:
        for record in excluded:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    by_source = {}
    by_tier = {}
    photos = 0
    for record in kept:
        by_source[record["source_id"]] = by_source.get(record["source_id"], 0) + 1
        by_tier[record["quality_tier"]] = by_tier.get(record["quality_tier"], 0) + 1
        if record.get("photo_count"):
            photos += 1
    stats = {
        "retrieved": RETRIEVED,
        "corpus_records": len(kept),
        "excluded_records": len(excluded),
        "records_with_photo_count": photos,
        "by_source": by_source,
        "by_tier": by_tier,
    }
    (DIY / "stats.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
