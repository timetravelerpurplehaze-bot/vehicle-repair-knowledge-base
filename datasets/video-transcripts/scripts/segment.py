"""Split English caption cues into ordered procedure steps.

Every step, tool, part, torque, and warning is a span of the caption text.
Labels are truncated quotes, not paraphrases. A spoken torque is
`spoken_unverified` unless the number and fastener words line up with a
torque_specs entry already cited in makes/bmw procedures.yaml.
"""

from __future__ import annotations

import re

from discover import chassis_pattern, engine_pattern, mentions_engines, mentions_target_chassis

NM_PER_FT_LB = 1.3558179483
NM_PER_IN_LB = 0.112984829

TRANSITION_RE = re.compile(
    r"^(?:(?:so|alright|all right|okay|ok|now|then|next|finally|lastly|first|second|third|fourth|fifth)\b[\s,:-]*)+"
    r"|^(?:step\s+(?:number\s+)?(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b)"
    r"|^(?:the\s+)?(?:first|next|last|final)\s+(?:thing|step)\b",
    re.I,
)
START_ACTION_RE = re.compile(
    r"^(?:so |now |then |next |and then |after that |alright |okay |ok )?"
    r"(?:i'm going to |im going to |we're going to |we are going to |we need to |you need to |"
    r"you want to |you're going to |youre going to |go ahead and |let's |lets )?"
    r"(?:remove|loosen|tighten|install|replace|disconnect|unbolt|drain|jack|lift|support|"
    r"torque|bleed|refill|reconnect|reinstall|pull|pry|unscrew|unclip|undo|bolt|unplug)\b",
    re.I,
)
INTRO_RE = re.compile(
    r"\b(welcome|what'?s up|whats up|hey guys|hey everyone|subscribe|in this video|today we)\b",
    re.I,
)
OUTRO_RE = re.compile(r"\b(thanks for watching|subscribe|see you|thumbs up|like and subscribe)\b", re.I)

TORQUE_RE = re.compile(
    r"(?P<val>\d+(?:\.\d+)?)\s*(?P<unit>"
    r"newton[\s-]?met(?:er|re)s?"
    r"|n\.?\s?m"
    r"|\bnm\b"
    r"|foot[\s-]?pounds?"
    r"|ft\.?\s?-?\s?lbs?"
    r"|lbs?\.?\s?-?\s?ft"
    r"|inch[\s-]?pounds?"
    r"|in\.?\s?-?\s?lbs?"
    r")",
    re.I,
)
TORQUE_BARE_RE = re.compile(
    r"\btorque(?:\s+it|\s+them|\s+that|\s+the|\s+to|\s+down)?(?:\s+\w+){0,4}\s+to\s+(?P<val>\d+(?:\.\d+)?)\b",
    re.I,
)

STOPWORDS = {
    "bolt", "bolts", "screw", "screws", "fastener", "fasteners", "torque", "spec",
    "specs", "with", "from", "that", "this", "replace", "replacement", "into",
    "your", "them", "they", "then", "when", "have", "will", "just", "about",
}

TOOL_PATTERNS = [
    ("torque wrench", r"torque wrenches|torque wrench"),
    ("breaker bar", r"breaker bars|breaker bar"),
    ("jack stand", r"jack stands|jack stand"),
    ("floor jack", r"floor jacks|floor jack"),
    ("filter wrench", r"(?:oil[\s-]*)?filter wrenches|(?:oil[\s-]*)?filter wrench"),
    ("trim tool", r"trim tools|trim tool|plastic pry"),
    ("pry bar", r"pry bars|pry bar"),
    ("scan tool", r"scan tools|scan tool|code readers|code reader|\bobd2?\b|\binpa\b|\bista\b"),
    ("multimeter", r"multimeters|multimeter"),
    ("drain pan", r"drain pans|drain pan|oil pan drain|catch pan"),
    ("funnel", r"funnels|funnel"),
    ("screwdriver", r"screwdrivers|screwdriver"),
    ("needle-nose pliers", r"needle[\s-]?nose pliers"),
    ("pliers", r"\bpliers\b"),
    ("ratchet", r"ratchets|ratchet"),
    ("extension", r"\bextensions?\b"),
    ("socket", r"\bsockets?\b"),
    ("allen key", r"allen keys|allen key|hex keys|hex key"),
    ("torx", r"\btorx\b|e-torx|external torx"),
    ("impact wrench", r"impact wrenches|impact wrench|impact guns|impact gun"),
    ("pick", r"\bpick tool\b|\bpicks\b"),
    ("coolant vacuum filler", r"vacuum fillers|vacuum filler|coolant vacuum"),
    ("engine support bar", r"engine support"),
    ("fan clutch tool", r"fan clutch tool"),
    ("serpentine belt tool", r"belt tool|serpentine tool"),
    ("torque angle gauge", r"torque angle"),
    ("jack", r"\bjacks?\b"),
    ("wrench", r"\bwrenches\b|\bwrench\b"),
]
TOOL_COMPILED = [(name, re.compile(pattern, re.I)) for name, pattern in TOOL_PATTERNS]
SIZE_TOOL_RE = re.compile(r"\b(\d{1,2}\s?mm)\s+(socket|wrench|allen|hex|bolt)\b", re.I)
TORX_SIZE_RE = re.compile(r"\b([TE]\d{1,2})\b(?:\s+(torx|bit|socket|bolt))?", re.I)

PART_PATTERNS = [
    ("oil filter housing gasket", r"oil filter housing gaskets|oil filter housing gasket|\bofhg\b"),
    ("oil filter housing", r"oil filter housings|oil filter housing|filter housing"),
    ("oil filter", r"oil filters|oil filter"),
    ("drain plug", r"drain plugs|drain plug"),
    ("valve cover gasket", r"valve cover gaskets|valve cover gasket"),
    ("valve cover", r"valve covers|valve cover"),
    ("water pump", r"water pumps|water pump"),
    ("thermostat", r"thermostats|thermostat"),
    ("radiator", r"radiators|radiator"),
    ("expansion tank", r"expansion tanks|expansion tank"),
    ("coolant hose", r"coolant hoses|coolant hose"),
    ("spark plug", r"spark plugs|spark plug"),
    ("ignition coil", r"ignition coils|ignition coil|coil packs|coil pack"),
    ("brake pad", r"brake pads|brake pad"),
    ("brake rotor", r"brake rotors|brake rotor|brake discs|brake disc"),
    ("brake caliper", r"brake calipers|brake caliper"),
    ("brake fluid", r"brake fluid"),
    ("serpentine belt", r"serpentine belts|serpentine belt|drive belt|accessory belt"),
    ("belt tensioner", r"belt tensioners|belt tensioner|tensioner"),
    ("idler pulley", r"idler pulleys|idler pulley"),
    ("alternator", r"alternators|alternator"),
    ("starter", r"starters|starter motor|\bstarter\b"),
    ("battery", r"\bbatteries\b|\bbattery\b"),
    ("VANOS solenoid", r"vanos solenoids|vanos solenoid"),
    ("VANOS", r"\bvanos\b"),
    ("DISA valve", r"\bdisa\b"),
    ("control arm", r"control arms|control arm"),
    ("ball joint", r"ball joints|ball joint"),
    ("tie rod", r"tie rods|tie rod"),
    ("sway bar link", r"sway bar links|end links|sway bar link|end link"),
    ("wheel bearing", r"wheel bearings|wheel bearing"),
    ("window regulator", r"window regulators|window regulator"),
    ("oxygen sensor", r"oxygen sensors|oxygen sensor|o2 sensors|o2 sensor"),
    ("high-pressure fuel pump", r"\bhpfp\b|high pressure fuel pumps|high pressure fuel pump"),
    ("fuel injector", r"fuel injectors|fuel injector|\binjectors\b|\binjector\b"),
    ("timing chain", r"timing chains|timing chain"),
    ("timing belt", r"timing belts|timing belt"),
    ("rod bearing", r"rod bearings|rod bearing"),
    ("guibo", r"\bguibo\b|flex discs|flex disc"),
    ("driveshaft", r"driveshafts|drive shafts|driveshaft|drive shaft"),
    ("motor mount", r"motor mounts|engine mounts|motor mount|engine mount"),
    ("valve stem seal", r"valve stem seals|valve stem seal"),
    ("charge pipe", r"charge pipes|charge pipe"),
    ("eccentric shaft sensor", r"eccentric shaft sensors|eccentric shaft sensor"),
    ("valvetronic actuator", r"valvetronic actuator|valvetronic motor"),
    ("oil pan gasket", r"oil pan gaskets|oil pan gasket"),
    ("rear main seal", r"rear main seals|rear main seal"),
    ("crankcase vent valve", r"\bccv\b|\bpcv\b|crankcase vent"),
    ("cabin air filter", r"cabin filters|cabin filter|cabin air filter|microfilter"),
    ("engine air filter", r"air filters|air filter"),
    ("transfer case", r"transfer cases|transfer case"),
    ("differential", r"differentials|differential|\bdiff\b"),
    ("mechatronic sleeve", r"mechatronic"),
    ("expansion tank cap", r"coolant cap|expansion tank cap"),
    ("fan clutch", r"fan clutch"),
    ("subframe", r"subframes|subframe"),
    ("clutch", r"\bclutch\b"),
    ("fuel pump", r"fuel pumps|fuel pump"),
    ("wheel speed sensor", r"wheel speed sensors|abs sensors|wheel speed sensor|abs sensor"),
    ("parking brake actuator", r"parking brake"),
    ("strut", r"\bstruts\b|\bstrut\b"),
    ("shock absorber", r"shock absorbers|\bshocks\b|\bshock\b"),
    ("trailing arm bushing", r"trailing arm"),
    ("oil cooler", r"oil coolers|oil cooler"),
    ("intake manifold", r"intake manifolds|intake manifold"),
    ("valve cover bolt", r"valve cover bolts"),
]
PART_COMPILED = [(name, re.compile(pattern, re.I)) for name, pattern in PART_PATTERNS]

SAFETY_PATTERNS = [
    ("jack stands", r"jack stands|jack stand|support the (?:car|vehicle) with stands|never rely on (?:the |a )?jack alone"),
    ("hot coolant", r"hot coolant|don'?t open (?:the |a )?(?:hot )?cooling|do not open (?:the |a )?(?:hot )?cool|let (?:it|the engine|the coolant) cool|cooling system is pressurized"),
    ("disconnect battery", r"disconnect the battery|disconnect battery|negative terminal"),
    ("eye protection", r"safety glasses|eye protection|wear glasses"),
    ("gloves", r"\bgloves\b|wear gloves"),
    ("wheel chocks", r"wheel chocks|chock the wheels"),
    ("fuel fire", r"fuel pressure|fire hazard|no smoking|flammable"),
    ("crush", r"pinch point|crush(?:ing)? hazard|keep (?:your )?fingers clear"),
    ("high voltage", r"high voltage|orange cable|hybrid system|do not cut the orange"),
    ("spring compressor", r"spring compress"),
    ("airbag", r"\bairbags?\b"),
    ("support the engine", r"support the engine|engine support bar"),
    ("hot exhaust", r"exhaust (?:is |will be )?hot|hot exhaust"),
    ("asbestos", r"\basbestos\b"),
    ("rotating assembly", r"do not rotate the engine|don't rotate the crank|timing (?:is|will be) off"),
]
SAFETY_COMPILED = [(name, re.compile(pattern, re.I)) for name, pattern in SAFETY_PATTERNS]


def _to_nm(value: float, unit: str) -> float | None:
    key = re.sub(r"[^a-z]", "", unit.lower())
    if key in {"nm", "nm", "newtonmeter", "newtonmeters", "newtonmetre", "newtonmetres"}:
        return value
    if key in {"ftlb", "ftlbs", "footpound", "footpounds", "lbft", "lbsft"}:
        return value * NM_PER_FT_LB
    if key in {"inlb", "inlbs", "inchpound", "inchpounds"}:
        return value * NM_PER_IN_LB
    return None


def _canonical_unit(unit: str) -> str:
    key = re.sub(r"[^a-z]", "", unit.lower())
    if key.startswith("newton") or key in {"nm"}:
        return "Nm"
    if "inch" in key or key.startswith("in"):
        return "in-lb"
    if "foot" in key or "ft" in key or key.endswith("ft"):
        return "ft-lb"
    return unit


def _tokens(text: str) -> set[str]:
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if len(word) > 3 and word not in STOPWORDS}


def _sentences(cues: list[dict]) -> list[dict]:
    sentences = []
    bucket: list[dict] = []

    def flush():
        if not bucket:
            return
        text = " ".join(cue["text"] for cue in bucket)
        text = re.sub(r"\s+", " ", text).strip()
        sentences.append({"start": bucket[0]["start"], "end": bucket[-1]["end"], "text": text, "cues": list(bucket)})
        bucket.clear()

    for cue in cues:
        if bucket and cue["start"] - bucket[-1]["end"] > 1.1:
            flush()
        bucket.append(cue)
        if re.search(r"[.?!][\"']?$", cue["text"]):
            flush()
    flush()
    return sentences


def _split_steps(sentences: list[dict]) -> list[dict]:
    if not sentences:
        return []
    groups: list[list[dict]] = []
    current: list[dict] = [sentences[0]]
    for sentence in sentences[1:]:
        duration = sentence["start"] - current[0]["start"]
        boundary = bool(TRANSITION_RE.match(sentence["text"]) or START_ACTION_RE.match(sentence["text"]))
        if duration >= 20 and boundary:
            groups.append(current)
            current = [sentence]
        elif duration >= 85:
            groups.append(current)
            current = [sentence]
        else:
            current.append(sentence)
    groups.append(current)
    # Keep a short fragment only when the previous step is still short. A
    # sub-8-second sentence after an 85-second cut should start the next step,
    # not glue the long step back together.
    merged: list[list[dict]] = []
    for group in groups:
        span = group[-1]["end"] - group[0]["start"]
        if merged:
            prev_span = merged[-1][-1]["end"] - merged[-1][0]["start"]
            if span < 8 and prev_span < 70:
                merged[-1].extend(group)
                continue
        merged.append(group)
    steps = []
    for group in merged:
        text = " ".join(sentence["text"] for sentence in group)
        text = re.sub(r"\s+", " ", text).strip()
        cues = [cue for sentence in group for cue in sentence["cues"]]
        steps.append({"start": group[0]["start"], "end": group[-1]["end"], "text": text, "cues": cues})
    return steps


def _kind(index: int, total: int, text: str) -> str:
    if index == 0 and INTRO_RE.search(text) and not START_ACTION_RE.search(text[:80]):
        return "intro"
    if index == total - 1 and index > 0 and OUTRO_RE.search(text) and len(text) < 400:
        return "outro"
    return "step"


def _first_hits(cues: list[dict], compiled, include_sizes: bool = False) -> list[dict]:
    found = []
    seen = set()
    for cue in cues:
        for name, pattern in compiled:
            if name in seen:
                continue
            if pattern.search(cue["text"]):
                seen.add(name)
                found.append({"name": name, "start": cue["start"], "end": cue["end"], "evidence": cue["text"]})
    if not include_sizes:
        return found
    for cue in cues:
        for match in SIZE_TOOL_RE.finditer(cue["text"]):
            name = f"{match.group(1).replace(' ', '')} {match.group(2).lower()}"
            if name in seen:
                continue
            seen.add(name)
            found.append({"name": name, "start": cue["start"], "end": cue["end"], "evidence": cue["text"]})
        for match in TORX_SIZE_RE.finditer(cue["text"]):
            name = match.group(1).upper() + " Torx"
            if name in seen:
                continue
            # Require a tool-ish neighbor so a lone model code is not a tool.
            if not re.search(r"torx|bit|socket|bolt|screw", cue["text"], re.I):
                continue
            seen.add(name)
            found.append({"name": name, "start": cue["start"], "end": cue["end"], "evidence": cue["text"]})
    return found


def _safety(cues: list[dict]) -> list[dict]:
    found = []
    seen = set()
    for cue in cues:
        for name, pattern in SAFETY_COMPILED:
            if name in seen:
                continue
            if pattern.search(cue["text"]):
                seen.add(name)
                found.append({"warning": name, "start": cue["start"], "end": cue["end"], "evidence": cue["text"]})
    return found


def _torques_in_cues(cues: list[dict]) -> list[dict]:
    found = []
    for cue in cues:
        for match in TORQUE_RE.finditer(cue["text"]):
            value = float(match.group("val"))
            unit = _canonical_unit(match.group("unit"))
            found.append(
                {
                    "spoken_text": match.group(0),
                    "value": value,
                    "unit": unit,
                    "start": cue["start"],
                    "end": cue["end"],
                    "evidence": cue["text"],
                    "unit_explicit": True,
                }
            )
        if not TORQUE_RE.search(cue["text"]):
            for match in TORQUE_BARE_RE.finditer(cue["text"]):
                found.append(
                    {
                        "spoken_text": match.group(0),
                        "value": float(match.group("val")),
                        "unit": None,
                        "start": cue["start"],
                        "end": cue["end"],
                        "evidence": cue["text"],
                        "unit_explicit": False,
                    }
                )
    return found


def _families(codes: set[str]) -> set[str]:
    found = set()
    for code in codes:
        match = re.match(r"^[A-Z]\d{2}", str(code).upper())
        if match:
            found.add(match.group(0))
    return found


def _numbers_agree(spoken_value: float, spoken_unit: str, spec_value: float, spec_unit: str) -> bool:
    spoken_nm = _to_nm(spoken_value, spoken_unit)
    spec_nm = _to_nm(spec_value, spec_unit)
    if spoken_nm is None or spec_nm is None or spec_nm == 0:
        return False
    if _canonical_unit(spoken_unit) == _canonical_unit(spec_unit) and abs(spoken_value - spec_value) < 0.051:
        return True
    return abs(spoken_nm - spec_nm) / spec_nm <= 0.05


def _match_spec(torque: dict, window_text: str, video_chassis: set[str], video_engines: set[str], specs: list[dict]) -> dict | None:
    if not torque.get("unit_explicit") or torque.get("unit") is None:
        return None
    window_tokens = _tokens(window_text)
    best = None
    best_score = 0
    for spec in specs:
        try:
            spec_value = float(spec["value"])
        except (TypeError, ValueError):
            continue
        if not _numbers_agree(torque["value"], torque["unit"], spec_value, str(spec["unit"])):
            continue
        spec_chassis = {code.upper() for code in spec.get("chassis_codes") or []}
        spec_engines = {code.upper() for code in spec.get("engines") or []}
        video_chassis_u = {code.upper() for code in video_chassis}
        video_engines_u = {code.upper() for code in video_engines}
        # Cited specs are scoped to a chassis in procedures.yaml. Do not attach
        # one to a video that does not name that chassis.
        if spec_chassis and spec_chassis.isdisjoint(video_chassis_u):
            continue
        if spec_engines and video_engines_u and _families(spec_engines).isdisjoint(_families(video_engines_u)):
            continue
        overlap = _tokens(spec.get("fastener") or "") & window_tokens
        if not overlap:
            continue
        score = len(overlap)
        if score > best_score:
            best_score = score
            best = spec
    return best


def _label(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if len(cleaned) <= 180:
        return cleaned
    return cleaned[:177].rstrip() + "..."


def _spoken_codes(cues: list[dict], pattern, mention) -> list[dict]:
    found = []
    seen = set()
    for cue in cues:
        for code in mention(cue["text"], pattern):
            if code in seen:
                continue
            seen.add(code)
            found.append({"code": code, "start": cue["start"], "end": cue["end"], "evidence": cue["text"]})
    return found


def segment_video(video: dict, transcript: dict, specs: list[dict], chassis_re, engine_re) -> dict:
    cues = sorted(transcript.get("cues") or [], key=lambda cue: (cue["start"], cue["end"]))
    sentences = _sentences(cues)
    raw_steps = _split_steps(sentences)
    title_chassis = set(video.get("applicability_from_title", {}).get("chassis_codes") or [])
    title_engines = set(video.get("applicability_from_title", {}).get("engines") or [])
    spoken_chassis = _spoken_codes(cues, chassis_re, mentions_target_chassis)
    spoken_engines = _spoken_codes(cues, engine_re, mentions_engines)
    video_chassis = title_chassis | {item["code"] for item in spoken_chassis}
    video_engines = title_engines | {item["code"] for item in spoken_engines}

    steps = []
    procedure_index = 0
    for index, raw in enumerate(raw_steps):
        kind = _kind(index, len(raw_steps), raw["text"])
        if kind == "step":
            procedure_index += 1
        torques = []
        for torque in _torques_in_cues(raw["cues"]):
            spec = _match_spec(torque, torque.get("evidence") or "", video_chassis, video_engines, specs)
            item = {
                "spoken_text": torque["spoken_text"],
                "value": torque["value"],
                "unit": torque["unit"],
                "unit_explicit": torque["unit_explicit"],
                "start": torque["start"],
                "end": torque["end"],
                "evidence": torque["evidence"],
                "status": "spoken_unverified",
            }
            if spec:
                item["status"] = "matches_cited_spec"
                item["cited_spec"] = {
                    "procedure_id": spec["procedure_id"],
                    "fastener": spec["fastener"],
                    "value": spec["value"],
                    "unit": spec["unit"],
                    "source_id": spec["source_id"],
                    "source_file": spec["source_file"],
                }
            torques.append(item)
        steps.append(
            {
                "order": index + 1,
                "procedure_index": procedure_index if kind == "step" else None,
                "kind": kind,
                "start": raw["start"],
                "end": raw["end"],
                "spoken_label": _label(raw["text"]),
                "spoken_text": raw["text"],
                "tools": _first_hits(raw["cues"], TOOL_COMPILED, include_sizes=True),
                "parts": _first_hits(raw["cues"], PART_COMPILED),
                "torque_values": torques,
                "safety_warnings": _safety(raw["cues"]),
            }
        )

    return {
        "video_id": video["video_id"],
        "url": video["url"],
        "title": video["title"],
        "channel": video["channel"],
        "tier": video["tier"],
        "origin": video["origin"],
        "catalog_ids": video.get("catalog_ids") or [],
        "procedure_tags": video.get("procedure_tags") or [],
        "retrieved": transcript.get("retrieved"),
        "language": transcript.get("language"),
        "auto_generated": transcript.get("auto_generated"),
        "segmentation": "rule_based_caption_boundaries_v1",
        "applicability": {
            "from_title": video.get("applicability_from_title") or {},
            "from_catalog": video.get("catalog_applies_to") or [],
            "spoken_chassis": spoken_chassis,
            "spoken_engines": spoken_engines,
        },
        "step_count": len(steps),
        "procedure_step_count": sum(1 for step in steps if step["kind"] == "step"),
        "steps": steps,
    }
