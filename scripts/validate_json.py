#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from jsonschema import Draft202012Validator

MAPPING = {
    "conceitos.json": "conceito.schema.json",
    "processos.json": "processo.schema.json",
    "manifest.json": "manifest.schema.json",
}

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--schemas", type=Path, required=True)
    args = p.parse_args()
    errors = 0
    for data_name, schema_name in MAPPING.items():
        payload = json.loads((args.data / data_name).read_text(encoding="utf-8"))
        schema = json.loads((args.schemas / schema_name).read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema)
        items = payload if isinstance(payload, list) else [payload]
        for i, item in enumerate(items):
            for err in validator.iter_errors(item):
                errors += 1
                print(f"{data_name}[{i}] {list(err.path)}: {err.message}")
    print(f"Validação concluída. Erros: {errors}")
    return 1 if errors else 0

if __name__ == "__main__":
    raise SystemExit(main())
