#!/usr/bin/env python3
"""Regenerates src/centoculus/models.py from the OpenAPI document.

    python scripts/generate.py                          # from the committed openapi/centoculus.json
    python scripts/generate.py /tmp/openapi-public.json  # take in a new document first
    python scripts/generate.py https://example.com/openapi-public.json

The document comes from the Centoculus app: ``php artisan centoculus:api:export-public``.
"""
from __future__ import annotations

import json
import keyword
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "openapi" / "centoculus.json"
TARGET = ROOT / "src" / "centoculus" / "models.py"

# Inline answers worth a name of their own: (class name, operationId, path into the 200 answer).
INLINE = [
    ("Location", "v1.locations.index", ["data", "items"]),
    ("Me", "v1.me", ["data"]),
    ("IncidentDetail", "v1.incidents.show", ["data"]),  # merged with IncidentResource below
    ("ServerCreate", "v1.servers.store", None),
    ("MonitorUpdate", "v1.monitors.update", None),
]


def load(source: str | None) -> dict:
    if source:
        if re.match(r"^https?://", source):
            with urllib.request.urlopen(source) as response:  # noqa: S310 - explicit maintainer input
                text = response.read().decode()
        else:
            text = Path(source).read_text()
        document = json.loads(text)
        SPEC.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n")
        print(f"openapi/centoculus.json updated from {source}")
    return json.loads(SPEC.read_text())


class Writer:
    def __init__(self) -> None:
        self.classes: list[str] = []
        self.aliases: list[str] = []
        self.names: set[str] = set()

    def type_of(self, schema: dict, hint: str) -> str:
        if not schema:
            return "Any"
        if "$ref" in schema:
            return schema["$ref"].rsplit("/", 1)[-1]
        if "anyOf" in schema or "oneOf" in schema:
            options = [self.type_of(option, hint) for option in schema.get("anyOf", schema.get("oneOf", []))]
            return self.union(options)
        kinds = schema.get("type", "object")
        kinds = kinds if isinstance(kinds, list) else [kinds]
        nullable = "null" in kinds
        types = []
        for kind in [k for k in kinds if k != "null"]:
            if "enum" in schema and kind in ("string", "integer"):
                values = [v for v in schema["enum"] if v is not None]
                types.append("Literal[" + ", ".join(json.dumps(v) for v in values) + "]" if values else "str")
            elif kind == "string":
                types.append("str")
            elif kind == "integer":
                types.append("int")
            elif kind == "number":
                types.append("float")
            elif kind == "boolean":
                types.append("bool")
            elif kind == "array":
                types.append(f"List[{self.type_of(schema.get('items') or {}, hint + 'Item')}]")
            elif kind == "object":
                if schema.get("properties"):
                    types.append(self.typed_dict(hint, schema))
                else:
                    types.append("Dict[str, Any]")
        result = self.union(types or ["Any"])
        return f"Optional[{result}]" if nullable and result != "Any" else result

    @staticmethod
    def union(options: list[str]) -> str:
        unique = list(dict.fromkeys(options))
        return unique[0] if len(unique) == 1 else "Union[" + ", ".join(unique) + "]"

    def typed_dict(self, name: str, schema: dict) -> str:
        name = re.sub(r"[^A-Za-z0-9]", "", name[:1].upper() + name[1:])
        if name in self.names:
            return name
        self.names.add(name)
        lines = []
        description = (schema.get("description") or "").strip().splitlines()
        lines.append(f"class {name}(TypedDict, total=False):")
        lines.append(f'    """{description[0] if description else name}"""')
        lines.append("")
        properties = schema.get("properties", {})
        functional = any(not key.isidentifier() or keyword.iskeyword(key) for key in properties)
        if functional:
            fields = ", ".join(f"{json.dumps(key)}: {self.type_of(prop, name + self.camel(key))}" for key, prop in properties.items())
            self.classes.append(f'{name} = TypedDict("{name}", {{{fields}}}, total=False)\n')
            return name
        for key, prop in properties.items():
            lines.append(f"    {key}: {self.type_of(prop, name + self.camel(key))}")
        if not properties:
            lines.append("    pass")
        self.classes.append("\n".join(lines) + "\n")
        return name

    @staticmethod
    def camel(key: str) -> str:
        return "".join(part[:1].upper() + part[1:] for part in re.split(r"[^A-Za-z0-9]", key) if part)


def main() -> None:
    document = load(sys.argv[1] if len(sys.argv) > 1 else None)
    writer = Writer()
    for name, schema in sorted(document["components"]["schemas"].items()):
        if schema.get("type") == "object" or "properties" in schema:
            writer.typed_dict(name, schema)
        else:
            writer.aliases.append(f"{name} = {writer.type_of(schema, name)}")
    operations = {op["operationId"]: op for path in document["paths"].values() for op in path.values() if isinstance(op, dict) and "operationId" in op}
    for name, operation_id, path in INLINE:
        operation = operations.get(operation_id)
        if operation is None:
            continue
        if path is None:
            schema = operation.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {})
        else:
            schema = operation["responses"]["200"]["content"]["application/json"]["schema"]
            for step in path:
                schema = schema.get("properties", {}).get(step, schema) if step != "items" else schema.get("items", {})
        if name == "IncidentDetail":
            schema = {**schema, "properties": {**document["components"]["schemas"]["IncidentResource"].get("properties", {}), **schema.get("properties", {})}}
        if "$ref" in schema:
            writer.aliases.append(f"{name} = {schema['$ref'].rsplit('/', 1)[-1]}")
        else:
            writer.typed_dict(name, schema)

    header = '"""Typed shapes of the API answers and request bodies.\n\nGenerated from openapi/centoculus.json by scripts/generate.py. Do not edit by hand.\n"""\n'
    body = "\n".join([
        header,
        "from __future__ import annotations",
        "",
        "from typing import Any, Dict, List, Literal, Optional, TypedDict, Union",
        "",
        *writer.aliases,
        "",
        "",
        "\n\n".join(writer.classes),
    ])
    TARGET.write_text(body.rstrip() + "\n")
    print(f"src/centoculus/models.py regenerated ({len(writer.classes)} types)")


if __name__ == "__main__":
    main()
