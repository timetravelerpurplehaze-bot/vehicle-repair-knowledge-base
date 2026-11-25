#!/usr/bin/env python3
"""Validate every catalog YAML file against schema/ and check cross-references."""

from __future__ import annotations

import sys

from catalog import (
    COLLECTION_FILES,
    RECORD_KEYS,
    ROOT,
    SCHEMA_VERSION,
    format_error,
    iter_catalog_files,
    load_yaml,
    rel,
    schema_registry,
    validator_for,
)

ID_FIELDS = {
    "sources.yaml": "sources",
    "videos.yaml": "videos",
    "warning_lights.yaml": "warning_lights",
    "procedures.yaml": "procedures",
}


def main() -> int:
    registry = schema_registry()
    errors: list[str] = []
    ids: dict[str, str] = {}
    documents: list[tuple] = []

    files = list(iter_catalog_files())
    if not files:
        print("No catalog YAML files found under makes/", file=sys.stderr)
        return 1

    generation_validator = validator_for("generation.schema.json", registry)
    collection_validators = {
        name: validator_for(schema, registry) for name, schema in COLLECTION_FILES.items()
    }

    for path, kind in files:
        try:
            document = load_yaml(path)
        except Exception as exc:  # noqa: BLE001 - report parse problems as validation errors
            errors.append(f"{rel(path)}: YAML parse error: {exc}")
            continue
        documents.append((path, kind, document))
        validator = generation_validator if kind == "generation" else collection_validators[kind]
        for error in sorted(validator.iter_errors(document), key=lambda item: list(item.absolute_path)):
            errors.append(format_error(path, error))
        if not isinstance(document, dict):
            continue
        if document.get("schema_version") not in (None, SCHEMA_VERSION) and kind != "generation":
            errors.append(f"{rel(path)}: schema_version must be {SCHEMA_VERSION}")
        _collect_ids(path, kind, document, ids, errors)
        _check_scope(path, kind, document, errors)

    source_ids = _ids_of_kind(documents, "sources.yaml")
    video_ids = _ids_of_kind(documents, "videos.yaml")
    procedure_ids = _ids_of_kind(documents, "procedures.yaml")
    warning_ids = _ids_of_kind(documents, "warning_lights.yaml")
    known_refs = source_ids | video_ids | procedure_ids | warning_ids | _ids_of_kind(documents, "generation")

    for path, kind, document in documents:
        if not isinstance(document, dict):
            continue
        for inherited in document.get("inherits") or []:
            target = ROOT / inherited
            if not target.is_file():
                errors.append(f"{rel(path)}: inherits missing file {inherited}")
        if kind == "generation":
            _check_generation_refs(path, document, source_ids, errors)
        else:
            _check_record_refs(
                path,
                document.get(RECORD_KEYS[kind], []),
                source_ids,
                video_ids,
                procedure_ids,
                warning_ids,
                errors,
            )

    if errors:
        print(f"{len(errors)} catalog validation error(s):", file=sys.stderr)
        for line in errors:
            print(f"  {line}", file=sys.stderr)
        return 1

    print(f"Validated {len(files)} files, {len(known_refs)} records.")
    return 0


def _collect_ids(path, kind, document, ids, errors) -> None:
    if kind == "generation":
        record_id = document.get("id")
        if isinstance(record_id, str):
            _add_id(record_id, path, ids, errors)
        return
    key = ID_FIELDS[kind]
    for index, record in enumerate(document.get(key) or []):
        if isinstance(record, dict) and isinstance(record.get("id"), str):
            _add_id(record["id"], path, ids, errors, suffix=f"{key}[{index}]")


def _add_id(record_id, path, ids, errors, suffix="") -> None:
    where = rel(path) if not suffix else f"{rel(path)} {suffix}"
    previous = ids.get(record_id)
    if previous:
        errors.append(f"duplicate id {record_id} in {where} (already in {previous})")
    else:
        ids[record_id] = where


def _check_scope(path, kind, document, errors) -> None:
    if not isinstance(document, dict):
        return
    parts = path.relative_to(ROOT).parts
    # makes/<make>/<model>/<generation>/file or makes/<make>/common/file
    # or makes/<make>/<model>/file
    if len(parts) < 4 or parts[0] != "makes":
        errors.append(f"{rel(path)}: expected path under makes/<make>/...")
        return
    make_slug = parts[1]
    normalized_make = "".join(ch for ch in str(document.get("make", "")).lower() if ch.isalnum())
    if normalized_make and normalized_make != make_slug:
        errors.append(f"{rel(path)}: make {document.get('make')!r} does not match folder {make_slug}")
    folder = path.parent.name
    if kind == "generation":
        code = document.get("generation_code")
        if code and code != folder:
            errors.append(
                f"{rel(path)}: generation_code {code!r} does not match folder {folder!r}"
            )
    else:
        scope = document.get("scope")
        if scope and scope != folder:
            errors.append(f"{rel(path)}: scope {scope!r} does not match folder {folder!r}")


def _ids_of_kind(documents, kind) -> set[str]:
    found = set()
    for _path, file_kind, document in documents:
        if file_kind != kind or not isinstance(document, dict):
            continue
        if kind == "generation":
            if isinstance(document.get("id"), str):
                found.add(document["id"])
            continue
        key = RECORD_KEYS[kind]
        for record in document.get(key) or []:
            if isinstance(record, dict) and isinstance(record.get("id"), str):
                found.add(record["id"])
    return found


def _check_generation_refs(path, document, source_ids, errors) -> None:
    for source_id in document.get("source_ids") or []:
        if source_id not in source_ids:
            errors.append(f"{rel(path)}: unknown source_id {source_id}")
    _walk_source_ids(path, document, source_ids, errors)


def _walk_source_ids(path, node, source_ids, errors, trail=""):
    if isinstance(node, dict):
        if "source_id" in node and node["source_id"] not in source_ids:
            errors.append(f"{rel(path)}: {trail}source_id {node['source_id']} not found")
        for key, value in node.items():
            if key == "source_ids" and isinstance(value, list):
                for source_id in value:
                    if source_id not in source_ids:
                        errors.append(f"{rel(path)}: {trail}{key} contains unknown {source_id}")
            elif key != "source_id":
                _walk_source_ids(path, value, source_ids, errors, trail + f"{key}/")
    elif isinstance(node, list):
        for index, item in enumerate(node):
            _walk_source_ids(path, item, source_ids, errors, trail + f"{index}/")


def _check_record_refs(path, records, source_ids, video_ids, procedure_ids, warning_ids, errors):
    if not isinstance(records, list):
        return
    for record in records:
        if not isinstance(record, dict):
            continue
        record_id = record.get("id", "<unknown>")
        for source_id in record.get("source_ids") or []:
            if source_id not in source_ids:
                errors.append(f"{rel(path)}: {record_id} unknown source_id {source_id}")
        for video_id in record.get("video_ids") or []:
            if video_id not in video_ids:
                errors.append(f"{rel(path)}: {record_id} unknown video_id {video_id}")
        for related in record.get("related_procedure_ids") or []:
            if related not in procedure_ids:
                errors.append(f"{rel(path)}: {record_id} unknown related_procedure_id {related}")
        override = record.get("overrides_id")
        if override and override not in warning_ids:
            errors.append(f"{rel(path)}: {record_id} unknown overrides_id {override}")
        _walk_source_ids(path, record, source_ids, errors, trail=f"{record_id}/")


if __name__ == "__main__":
    sys.exit(main())
