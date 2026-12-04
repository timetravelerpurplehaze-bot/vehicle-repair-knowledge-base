"""Classify BMW model strings and map them onto catalog generations.

Generation windows and engine-code candidates are read from
makes/bmw/{3,5}-series/*/generation.yaml in this repository. Those files
record production spans, not a VIN-decoded chassis. Overlapping spans stay
ambiguous unless the model badge matches variants of only one candidate.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

CHASSIS_SERIES = {
    "E21": "3-series",
    "E30": "3-series",
    "E36": "3-series",
    "E46": "3-series",
    "E90": "3-series",
    "E91": "3-series",
    "E92": "3-series",
    "E93": "3-series",
    "F30": "3-series",
    "F31": "3-series",
    "F34": "3-series",
    "F80": "3-series",
    "G20": "3-series",
    "G21": "3-series",
    "G28": "3-series",
    "G80": "3-series",
    "E12": "5-series",
    "E28": "5-series",
    "E34": "5-series",
    "E39": "5-series",
    "E60": "5-series",
    "E61": "5-series",
    "F07": "5-series",
    "F10": "5-series",
    "F11": "5-series",
    "F18": "5-series",
    "G30": "5-series",
    "G31": "5-series",
    "G38": "5-series",
    "F90": "5-series",
    "G60": "5-series",
    "G61": "5-series",
    "G90": "5-series",
    "G99": "5-series",
}

# Badge body of a 3 Series or 5 Series passenger-car designation.
_BADGE_RE = re.compile(
    r"^(3(?:1[5-8]|2[0-8]|3[0-5]|40)|5(?:18|2[0-8]|3[035]|4[05]|5[05]))([A-Z]*)$"
)
_OTHER_SERIES_RE = re.compile(r"^[124678](?:1[5-8]|2[0-8]|3[0-9]|4[0-9]|5[0-9]|6[0-9]|7[0-9]|8[0-9]|9[0-9])")
_MOTO_RE = re.compile(
    r"^(?:R|K|F|S|G|C|HP|CE|XM|IX|X|Z)\b|^(?:R|K|F|S|G|C|HP|CE|XM|IX|X|Z)\d"
)


def normalize_model(model: str) -> str:
    text = re.sub(r"[^A-Z0-9]+", " ", (model or "").upper()).strip()
    # "E 36 SERIES" and "E46 SERIES" are chassis labels, not a separate model line.
    return re.sub(r"\b([EFG])\s+(\d{2})\b", r"\1\2", text)


def _fuel_letter(rest: str) -> str:
    """Return i, d, e, or '' from the letters glued to a badge number."""
    r = rest.upper()
    if not r:
        return ""
    if "D" in r:
        return "d"
    if r.startswith("E"):
        return "e"
    return "i"


def badge_key(model: str) -> str:
    """Stable engine/badge bucket: 328i, 328d, 330e, m3, m340i, i5, or unspecified."""
    s = normalize_model(model)
    if not s:
        return "unspecified"
    compact = s.replace(" ", "")
    if compact.startswith("I5") or s == "I5" or s.startswith("I5 "):
        return "i5"
    if s.startswith("M340"):
        return "m340i"
    if s.startswith("M550"):
        return "m550i"
    if re.match(r"^M3\b", s):
        return "m3"
    if re.match(r"^M5\b", s):
        return "m5"
    if "ACTIVEHYBRID3" in compact or s.startswith("ACTIVE HYBRID 3"):
        return "activehybrid3"
    if "ACTIVEHYBRID5" in compact or "535I ACTIVEHYBRID" in s or s.startswith("ACTIVE HYBRID 5"):
        return "activehybrid5"
    tok = s.split()[0]
    m = _BADGE_RE.match(tok)
    if not m:
        return "unspecified"
    letter = _fuel_letter(m.group(2))
    if not letter:
        return m.group(1).lower()
    return f"{m.group(1).lower()}{letter}"


def _series_from_phrase(s: str) -> set[str]:
    found: set[str] = set()
    for n, series in (("3", "3-series"), ("5", "5-series")):
        if re.search(rf"\b{n}\s+SERIES\b", s):
            found.add(series)
    # "3 6 7 SER" style investigation labels.
    if "SER" in s:
        nums = set(re.findall(r"\b([1-8])\b", s))
        if "3" in nums:
            found.add("3-series")
        if "5" in nums:
            found.add("5-series")
        if nums - {"3", "5"}:
            found.add("other")
    return found


def _classify_token(token: str) -> str | None:
    """Classify one comma-separated token. Return series or 'other' or None."""
    s = normalize_model(token)
    if not s:
        return None
    toks = s.split()
    if toks and toks[0] in CHASSIS_SERIES and (
        len(toks) == 1 or set(toks[1:]).issubset({"SERIES", "SER"})
    ):
        return CHASSIS_SERIES[toks[0]]
    if s in CHASSIS_SERIES:
        return CHASSIS_SERIES[s]
    if s in {"MINI"} or s.startswith("MINI "):
        return "other"
    compact = s.replace(" ", "")
    if s.startswith("I5 ") or s == "I5" or compact.startswith("I5"):
        # iX3 / i4 must not fall through. "I5" only.
        if re.match(r"^I5(?:\b|[A-Z])", s) and not s.startswith("I "):
            if s == "I5" or s.startswith("I5 "):
                return "5-series"
    if s.startswith("M340"):
        return "3-series"
    if s.startswith("M550"):
        return "5-series"
    if re.match(r"^M3\b", s):
        return "3-series"
    if re.match(r"^M5\b", s):
        return "5-series"
    if "ACTIVEHYBRID3" in compact:
        return "3-series"
    if "ACTIVEHYBRID5" in compact or "535I ACTIVEHYBRID" in s:
        return "5-series"
    phrase = _series_from_phrase(s)
    if phrase:
        if "other" in phrase or len(phrase) > 1:
            return "multi" if ("3-series" in phrase or "5-series" in phrase) else "other"
        return next(iter(phrase))
    if s.startswith("ALPINA"):
        if re.search(r"\bB3\b", s):
            return "3-series"
        if re.search(r"\bB5\b", s):
            return "5-series"
        return "other"
    if re.match(r"^M[2468]\b", s) or re.match(r"^M[2468]\d", s):
        return "other"
    if re.match(r"^[124678]\s+SERIES\b", s):
        return "other"
    tok = s.split()[0]
    if _OTHER_SERIES_RE.match(tok):
        return "other"
    if _MOTO_RE.match(s) or s.startswith("ACC ") or "ACCESSORY" in s or "MOTORCYCLE" in s:
        return "other"
    if tok in {"3", "3ER"}:
        return "3-series"
    if tok in {"5", "5ER"}:
        return "5-series"
    if _BADGE_RE.match(tok):
        return "3-series" if tok.startswith("3") else "5-series"
    if tok in {"1", "2", "4", "6", "7", "8"} or tok in {f"{n}ER" for n in "124678"}:
        return "other"
    return None


def classify_model(model: str) -> dict | None:
    """Return a classification dict, or None when the string is not a 3/5 Series.

    Multi-series strings (KBA lists, a few ODI labels) are returned with
    series='multi' so they can be stored without being forced onto one chassis.
    """
    raw = model or ""
    if not raw.strip():
        return None
    # KBA and a few NHTSA labels list several series in one cell.
    parts = [p.strip() for p in re.split(r"[,;/]", raw) if p.strip()]
    if len(parts) > 1:
        hits = []
        for part in parts:
            kind = _classify_token(part)
            if kind:
                hits.append(kind)
        series = sorted({h for h in hits if h in {"3-series", "5-series"}})
        if not series:
            return None
        others = any(h in {"other", "multi"} for h in hits) or len(series) > 1
        # A token that did not classify at all, next to a 3/5 token, is still
        # another product in a combined KBA cell ("3, X5" — X5 is 'other').
        if any(_classify_token(p) == "other" for p in parts):
            others = True
        specific = sorted(
            {
                badge_key(p)
                for p in parts
                if badge_key(p) not in {"", "unspecified"}
                and _classify_token(p) in {"3-series", "5-series"}
            }
        )
        badge = specific[0] if len(specific) == 1 and not others else "unspecified"
        return {
            "series": "multi" if others else series[0],
            "series_list": series,
            "multi": others,
            "badge": badge,
            "gran_turismo": False,
            "chassis_override": None,
        }

    kind = _classify_token(raw)
    if kind not in {"3-series", "5-series"}:
        return None
    s = normalize_model(raw)
    gt = bool(re.search(r"\bGRAN TURISMO\b", s) or re.search(r"\bGT\b", s))
    first = s.split()[0] if s else ""
    override = first if first in CHASSIS_SERIES else None
    return {
        "series": kind,
        "series_list": [kind],
        "multi": False,
        "badge": badge_key(raw),
        "gran_turismo": gt,
        "chassis_override": override,
    }


def _variant_keys(name: str) -> set[str]:
    u = normalize_model(name)
    keys: set[str] = set()
    if re.search(r"\bM340", u):
        keys.add("m340i")
    if re.search(r"\bM550", u):
        keys.add("m550i")
    if re.search(r"\bM3\b", u):
        keys.add("m3")
    if re.search(r"\bM5\b", u):
        keys.add("m5")
    if re.search(r"\bI5\b", u):
        keys.add("i5")
    compact = u.replace(" ", "")
    if "ACTIVEHYBRID3" in compact:
        keys.add("activehybrid3")
    if "ACTIVEHYBRID5" in compact:
        keys.add("activehybrid5")
    for m in re.finditer(
        r"\b(3(?:1[5-8]|2[0-8]|3[0-5]|40)|5(?:18|2[0-8]|3[035]|4[05]|5[05]))\s*([IDE])?",
        u,
    ):
        letter = (m.group(2) or "I").lower()
        keys.add(f"{m.group(1).lower()}{letter}")
    return keys


def load_generations(repo_root: Path) -> list[dict]:
    gens = []
    for series_dir, series in (("3-series", "3-series"), ("5-series", "5-series")):
        base = repo_root / "makes" / "bmw" / series_dir
        if not base.is_dir():
            continue
        for path in sorted(base.glob("*/generation.yaml")):
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
            prod = data.get("production") or {}
            variants = []
            for v in data.get("variants") or []:
                codes = v.get("engine_codes") or []
                codes = [c for c in codes if c]
                variants.append(
                    {
                        "name": v.get("name") or "",
                        "engine_codes": codes,
                        "keys": sorted(_variant_keys(v.get("name") or "")),
                        "chassis_codes": v.get("chassis_codes") or [],
                    }
                )
            note_bits = [
                data.get("name") or "",
                (prod.get("notes") or ""),
                data.get("notes") or "",
            ]
            for v in data.get("variants") or []:
                note_bits.append(v.get("name") or "")
                note_bits.append(v.get("notes") or "")
            gens.append(
                {
                    "id": data.get("id"),
                    "series": series,
                    "code": (data.get("generation_code") or path.parent.name).lower(),
                    "chassis_codes": data.get("chassis_codes") or [],
                    "start_year": prod.get("start_year"),
                    "end_year": prod.get("end_year"),
                    "ongoing": bool(prod.get("ongoing")),
                    "variants": variants,
                    "source": str(path.relative_to(repo_root)),
                    "text": "\n".join(note_bits),
                }
            )
    return gens


def _year_in(gen: dict, year: int) -> bool:
    start = gen.get("start_year")
    end = gen.get("end_year")
    if start is None:
        return False
    if year < start:
        return False
    if gen.get("ongoing") or end is None:
        return True
    return year <= end


def _codes_for(gen: dict, badge: str) -> list[str]:
    found: list[str] = []
    for v in gen["variants"]:
        keys = set(v["keys"])
        if badge in keys or (badge.isdigit() and any(k.startswith(badge) for k in keys)):
            for code in v["engine_codes"]:
                if code not in found:
                    found.append(code)
    return found


def _gen_matches_badge(gen: dict, badge: str) -> bool:
    if badge in {"", "unspecified"}:
        return False
    for v in gen["variants"]:
        keys = set(v["keys"])
        if badge in keys:
            return True
        if badge.isdigit() and any(k.startswith(badge) for k in keys):
            return True
    return False


def _mentions_badge(gen: dict, badge: str) -> bool:
    """True when the catalog text names this badge even if engine codes were not filled in."""
    if badge in {"", "unspecified"}:
        return False
    text = (gen.get("text") or "").upper()
    if badge == "m3":
        return bool(re.search(r"\bM3\b", text))
    if badge == "m5":
        return bool(re.search(r"\bM5\b", text))
    if badge == "m340i":
        return "M340" in text
    if badge == "m550i":
        return "M550" in text
    if badge == "i5":
        return bool(re.search(r"\bI5\b", text))
    if badge == "activehybrid3":
        return "ACTIVEHYBRID 3" in text or "ACTIVE HYBRID 3" in text
    if badge == "activehybrid5":
        return "ACTIVEHYBRID 5" in text or "ACTIVE HYBRID 5" in text
    if badge[:3].isdigit():
        num, letter = badge[:3], badge[3:]
        if letter:
            return bool(re.search(rf"\b{num}\s*{letter.upper()}\b", text))
        return bool(re.search(rf"\b{num}\b", text))
    return False


def assign_generation(classification: dict, year: int | None, generations: list[dict]) -> dict:
    """Map a classified model and model year onto catalog generations."""
    series_list = classification.get("series_list") or []
    badge = classification.get("badge") or "unspecified"
    override = classification.get("chassis_override")
    if override:
        matched = [
            g
            for g in generations
            if override in (g.get("chassis_codes") or []) and g["series"] in series_list
        ]
        return _pack(matched, badge, "chassis_code_in_model", classification)

    if classification.get("multi"):
        return _pack([], badge, "multi_series", classification)

    if year is None or year <= 0 or year == 9999:
        return _pack([], badge, "unknown_year", classification)

    candidates = [g for g in generations if g["series"] in series_list and _year_in(g, year)]

    # Gran Turismo is a body in a known chassis family in the catalog.
    if classification.get("gran_turismo"):
        gt_codes = {"F34"} if "3-series" in series_list else {"F07"}
        gt = [g for g in candidates if gt_codes & set(g.get("chassis_codes") or [])]
        if gt:
            candidates = gt

    # i5, ActiveHybrid, M340, and M550 are named on one generation's variant list.
    forced = {
        "i5": "g60",
        "activehybrid3": "f30",
        "activehybrid5": "f10",
        "m340i": "g20",
        "m550i": "g30",
    }
    if badge in forced:
        forced_gens = [
            g
            for g in generations
            if g["code"] == forced[badge] and g["series"] in series_list and _year_in(g, year)
        ]
        if forced_gens:
            candidates = forced_gens

    # Drop a year-window generation only when the badge is absent from both its
    # variant list and its catalog text. A generation that names the car (for
    # example E90 M3) stays even when engine codes were left blank.
    narrowed = [g for g in candidates if _gen_matches_badge(g, badge) or _mentions_badge(g, badge)]
    if narrowed and len(narrowed) < len(candidates):
        candidates = narrowed

    if len(candidates) == 1:
        resolution = "unique"
    elif len(candidates) > 1:
        resolution = "ambiguous"
    else:
        resolution = "unresolved"
    packed = _pack(candidates, badge, resolution, classification)
    if classification.get("gran_turismo") and packed["generation_candidates"]:
        prefer = "F34" if "3-series" in series_list else "F07"
        packed["chassis_codes"] = [prefer]
        packed["body_style"] = "gran_turismo"
    return packed


def _pack(candidates: list[dict], badge: str, resolution: str, classification: dict) -> dict:
    engine = []
    chassis = []
    for g in candidates:
        codes = _codes_for(g, badge)
        engine.append({"generation": g["code"], "engine_codes": codes, "source": g["source"]})
        for c in g.get("chassis_codes") or []:
            if c not in chassis:
                chassis.append(c)
    return {
        "series": classification.get("series"),
        "series_list": classification.get("series_list") or [],
        "badge": badge,
        "generation": candidates[0]["code"] if len(candidates) == 1 else None,
        "generation_candidates": [g["code"] for g in candidates],
        "generation_resolution": resolution,
        "chassis_codes": chassis,
        "engine_code_candidates": engine,
        "generation_sources": [g["source"] for g in candidates],
    }
