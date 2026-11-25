"""Shared loader for the vehicle repair knowledge catalog.

The layout is make-agnostic. A generation folder holds generation.yaml plus
the collection files named below. BMW-wide records live in makes/<make>/common/.
Series-level files may sit directly under makes/<make>/<model>/.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schema"
MAKES_DIR = ROOT / "makes"

COLLECTION_FILES = {
    "sources.yaml": "source.schema.json",
    "videos.yaml": "video.schema.json",
    "warning_lights.yaml": "warning_light.schema.json",
    "procedures.yaml": "procedure.schema.json",
}

RECORD_KEYS = {
    "sources.yaml": "sources",
    "videos.yaml": "videos",
    "warning_lights.yaml": "warning_lights",
    "procedures.yaml": "procedures",
}

SCHEMA_VERSION = "1.0.0"


def load_yaml(path: Path):
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if data is None:
        raise ValueError(f"{path} is empty")
    return data


def iter_catalog_files():
    """Yield (path, kind) for every catalog YAML file."""
    if not MAKES_DIR.exists():
        return
    for path in sorted(MAKES_DIR.rglob("*.yaml")):
        if path.name == "generation.yaml":
            yield path, "generation"
        elif path.name in COLLECTION_FILES:
            yield path, path.name


def schema_registry() -> Registry:
    registry = Registry()
    for path in sorted(SCHEMA_DIR.glob("*.json")):
        contents = json.loads(path.read_text(encoding="utf-8"))
        resource = Resource.from_contents(contents)
        schema_id = contents.get("$id")
        if not schema_id:
            raise ValueError(f"{path} is missing $id")
        registry = registry.with_resource(schema_id, resource)
    return registry


def validator_for(schema_name: str, registry: Registry) -> Draft202012Validator:
    schema_path = SCHEMA_DIR / schema_name
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    return Draft202012Validator(schema, registry=registry)


def format_error(path: Path, error: ValidationError) -> str:
    location = "/".join(str(part) for part in error.absolute_path) or "<root>"
    return f"{path.relative_to(ROOT)}: {location}: {error.message}"


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()
