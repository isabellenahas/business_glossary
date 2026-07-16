import json
from pathlib import Path

BASE = Path(__file__).parents[1] / "data" / "processed" / "demo"

def load(name):
    return json.loads((BASE / name).read_text(encoding="utf-8"))

def test_manifest_counts():
    m = load("manifest.json")
    assert m["counts"]["conceitos"] == len(load("conceitos.json"))
    assert m["counts"]["processos"] == len(load("processos.json"))

def test_unique_concept_ids():
    ids = [x["id"] for x in load("conceitos.json")]
    assert len(ids) == len(set(ids))

def test_unique_process_ids():
    ids = [x["id"] for x in load("processos.json")]
    assert len(ids) == len(set(ids))

def test_relationship_targets_exist():
    concepts = {x["id"] for x in load("conceitos.json")}
    processes = {x["id"] for x in load("processos.json")}
    for c in load("conceitos.json"):
        for p in c.get("processosRelacionados", []):
            assert p["id"] in processes
    for p in load("processos.json"):
        for c in p.get("conceitosRelacionados", []):
            assert c["id"] in concepts
