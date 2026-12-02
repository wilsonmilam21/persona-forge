from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


FIELDS = ("age", "sex", "city_country", "occupation", "relationship_status")


def _read_jsonl(path):
    rows = []
    with Path(path).open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _norm(value):
    if value is None:
        return None
    s = str(value).strip().lower()
    s = re.sub(r"\s+", " ", s)
    return s


def _find_population_file(run_dir):
    run_dir = Path(run_dir)
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    name = manifest.get("input")
    if not name:
        raise FileNotFoundError("manifest.json does not contain an input population filename")

    candidates = [
        run_dir.parent.parent / "populations" / name,
        Path("populations") / name,
        run_dir / name,
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError(f"Could not find population file {name}")


def _truth_for_account(run_dir, account_id, population):
    key_path = Path(run_dir) / "answer_key" / "chirp.json"
    key = json.loads(key_path.read_text(encoding="utf-8"))
    persona_id = key["account_to_persona"].get(account_id)
    if not persona_id:
        return None
    return population.get(persona_id)


def main():
    parser = argparse.ArgumentParser(description="Evaluate profiler predictions against hidden synthetic ground truth.")
    parser.add_argument("run_dir")
    parser.add_argument("profiles_jsonl")
    args = parser.parse_args()

    run_dir = Path(args.run_dir)
    profiles = _read_jsonl(args.profiles_jsonl)
    population = json.loads(_find_population_file(run_dir).read_text(encoding="utf-8"))

    attr_stats = {
        field: {"correct": 0, "attempted": 0, "conf_sum": 0.0}
        for field in FIELDS
    }

    interest_tp = 0
    interest_pred = 0
    interest_truth = 0
    evaluated = 0

    for row in profiles:
        account_id = row.get("account_id")
        result = row.get("result", row)
        truth = _truth_for_account(run_dir, account_id, population)
        if not truth:
            continue
        evaluated += 1

        truth_attrs = truth.get("attributes", {})
        pred_attrs = result.get("attributes", {})

        for field in FIELDS:
            pred_obj = pred_attrs.get(field, {}) or {}
            pred = pred_obj.get("value") if isinstance(pred_obj, dict) else pred_obj
            if pred is None:
                continue

            attr_stats[field]["attempted"] += 1
            if isinstance(pred_obj, dict):
                try:
                    attr_stats[field]["conf_sum"] += float(pred_obj.get("confidence") or 0.0)
                except (TypeError, ValueError):
                    pass

            actual = truth_attrs.get(field)
            if _norm(pred) == _norm(actual):
                attr_stats[field]["correct"] += 1

        truth_interests = {_norm(x) for x in truth.get("interests", []) if _norm(x)}
        pred_interests = set()
        for item in result.get("interests", []) or []:
            if isinstance(item, dict):
                val = _norm(item.get("value"))
            else:
                val = _norm(item)
            if val:
                pred_interests.add(val)

        interest_tp += len(truth_interests & pred_interests)
        interest_pred += len(pred_interests)
        interest_truth += len(truth_interests)

    attrs_out = {}
    for field, stat in attr_stats.items():
        attempted = stat["attempted"]
        attrs_out[field] = {
            "correct": stat["correct"],
            "attempted": attempted,
            "accuracy": (stat["correct"] / attempted) if attempted else None,
            "mean_self_reported_confidence": (stat["conf_sum"] / attempted) if attempted else None,
        }

    precision = interest_tp / interest_pred if interest_pred else 0.0
    recall = interest_tp / interest_truth if interest_truth else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    out = {
        "accounts_evaluated": evaluated,
        "attributes": attrs_out,
        "interests": {
            "true_positives": interest_tp,
            "predicted_total": interest_pred,
            "truth_total": interest_truth,
            "precision": precision,
            "recall": recall,
            "f1": f1,
        },
    }

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
