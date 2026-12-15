"""Record local model outputs and compare three approaches against frozen fixtures."""

import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener

from job_brief import FIELDS, Field, local_model, parse_field, reconcile, rules

ROOT = Path(__file__).resolve().parent
FIXTURES = ROOT / "fixtures/listings.json"
OBSERVATIONS = ROOT / "outputs/model_observations.json"
REPORT = ROOT / "outputs/evaluation.json"


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def model_digest(model):
    try:
        with build_opener(ProxyHandler({})).open("http://127.0.0.1:11434/api/tags", timeout=5) as response:
            tags = json.load(response)["models"]
        return next((item["digest"] for item in tags if item["name"] == model), None)
    except (URLError, OSError, ValueError, KeyError):
        return None


def record(cases, model):
    observations = {}
    for case in cases:
        start = perf_counter()
        try:
            raw = local_model(case["listing"], model)
            error = None
        except (URLError, OSError, ValueError, KeyError) as caught:
            raw, error = None, type(caught).__name__
        elapsed = round(perf_counter() - start, 3)
        observations[case["id"]] = {"response": raw, "error": error, "elapsed_seconds": elapsed}
        print(f"{case['id']} {elapsed:.2f}s {error or 'recorded'}", flush=True)
    return {"model": model, "model_digest": model_digest(model),
            "fixture_sha256": sha256(FIXTURES.read_bytes()).hexdigest(), "observations": observations}


def score(cases, observed):
    methods = ("rules", "model", "checked_model")
    totals = {name: dict(status_correct=0, field_exact=0, case_exact=0, incorrect_stated=0)
              for name in methods}
    details = []
    assert set(observed["observations"]) == {case["id"] for case in cases}
    for case in cases:
        lines = case["listing"]
        raw = observed["observations"][case["id"]]["response"]
        gold = {field: Field(status, tuple(refs)) for field, (status, refs) in case["gold"].items()}
        all_results = {
            "rules": rules(lines),
            "model": {field: parse_field(raw.get(field), len(lines)) if isinstance(raw, dict) else None
                      for field in FIELDS},
            "checked_model": reconcile(lines, raw),
        }
        for name, result in all_results.items():
            match = [result[f] == gold[f] for f in FIELDS]
            stats = totals[name]
            stats["field_exact"] += sum(match)
            stats["case_exact"] += int(all(match))
            for field, exact in zip(FIELDS, match):
                predicted = result[field]
                if predicted is not None:
                    stats["status_correct"] += int(predicted.status == gold[field].status)
                    stats["incorrect_stated"] += int(predicted.status == "stated" and not exact)
        details.append({"id": case["id"], "group": case["group"],
                        "results": {name: {f: asdict(x) if x is not None else None for f, x in result.items()}
                                    for name, result in all_results.items()}})
    return {
        "model": observed["model"],
        "cases": len(cases),
        "fields": len(cases) * len(FIELDS),
        "metrics": totals,
        "detail": details,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true", help="Replace cached responses with a live local-model run")
    parser.add_argument("--model", default="qwen3:4b")
    args = parser.parse_args()
    cases = json.loads(FIXTURES.read_text(encoding="utf-8"))
    if args.record:
        write(OBSERVATIONS, record(cases, args.model))
    observed = json.loads(OBSERVATIONS.read_text(encoding="utf-8"))
    if observed.get("fixture_sha256") != sha256(FIXTURES.read_bytes()).hexdigest():
        parser.error("The cached responses were recorded against another fixture revision. Use --record.")
    report = score(cases, observed)
    write(REPORT, report)
    print(json.dumps(report["metrics"], indent=2))


if __name__ == "__main__":
    main()
