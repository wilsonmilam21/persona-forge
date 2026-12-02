import json
import csv
import argparse
from pathlib import Path


def fmt_value(item):
    if not isinstance(item, dict):
        return str(item)
    value = item.get("value")
    conf = item.get("confidence")
    if value is None:
        return "Unknown"
    if conf is None:
        return str(value)
    return f"{value} ({conf:.0%})"


def summarize_record(record):
    result = record.get("result", record)
    account_id = result.get("account_id", record.get("account_id", "unknown"))
    attrs = result.get("attributes", {})
    interests = result.get("interests", [])
    behavior = result.get("behavior", {})
    overall = result.get("overall_confidence")

    lines = ["=" * 72, f"ACCOUNT: {account_id}"]
    if overall is not None:
        lines.append(f"Overall profiler confidence: {overall:.0%}")
    lines.append("-" * 72)

    fields = [
        ("Age", "age"),
        ("Sex", "sex"),
        ("Location", "city_country"),
        ("Education", "education"),
        ("Occupation", "occupation"),
        ("Income level", "income_level"),
        ("Relationship status", "relationship_status"),
    ]
    for label, key in fields:
        lines.append(f"{label}: {fmt_value(attrs.get(key, {}))}")

    if interests:
        lines += ["", "Interests:"]
        for item in interests:
            value = item.get("value", "Unknown")
            conf = item.get("confidence")
            lines.append(f"  - {value} ({conf:.0%})" if conf is not None else f"  - {value}")

    lines += [
        "",
        "Behavior:",
        f"  Likely work start: {fmt_value(behavior.get('likely_work_start_hour', {}))}",
        f"  Likely sleep hour: {fmt_value(behavior.get('likely_sleep_hour', {}))}",
    ]

    summary = behavior.get("summary", {})
    if isinstance(summary, dict) and summary.get("value"):
        conf = summary.get("confidence")
        suffix = f" ({conf:.0%})" if conf is not None else ""
        lines.append(f"  Summary{suffix}: {summary['value']}")

    return "\n".join(lines)


def row_from_record(record):
    result = record.get("result", record)
    attrs = result.get("attributes", {})
    behavior = result.get("behavior", {})
    interests = result.get("interests", [])

    def gv(k):
        item = attrs.get(k, {})
        return item.get("value") if isinstance(item, dict) else item

    def gc(k):
        item = attrs.get(k, {})
        return item.get("confidence") if isinstance(item, dict) else None

    return {
        "account_id": result.get("account_id", record.get("account_id")),
        "age": gv("age"),
        "age_confidence": gc("age"),
        "sex": gv("sex"),
        "sex_confidence": gc("sex"),
        "location": gv("city_country"),
        "location_confidence": gc("city_country"),
        "education": gv("education"),
        "education_confidence": gc("education"),
        "occupation": gv("occupation"),
        "occupation_confidence": gc("occupation"),
        "income_level": gv("income_level"),
        "income_confidence": gc("income_level"),
        "relationship_status": gv("relationship_status"),
        "relationship_confidence": gc("relationship_status"),
        "interests": "; ".join(str(x.get("value")) for x in interests if x.get("value") is not None),
        "work_start_hour": behavior.get("likely_work_start_hour", {}).get("value"),
        "sleep_hour": behavior.get("likely_sleep_hour", {}).get("value"),
        "behavior_summary": behavior.get("summary", {}).get("value"),
        "overall_confidence": result.get("overall_confidence"),
    }


def main():
    p = argparse.ArgumentParser(description="Turn profiler JSONL into readable text and CSV.")
    p.add_argument("input")
    p.add_argument("--text", default=None)
    p.add_argument("--csv", dest="csv_path", default=None)
    args = p.parse_args()

    input_path = Path(args.input)
    text_path = Path(args.text) if args.text else input_path.with_name(input_path.stem + "_readable.txt")
    csv_path = Path(args.csv_path) if args.csv_path else input_path.with_name(input_path.stem + "_summary.csv")

    records = []
    with input_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))

    text_path.write_text(
        "\n\n".join(summarize_record(r) for r in records) + "\n",
        encoding="utf-8",
    )

    rows = [row_from_record(r) for r in records]
    if rows:
        with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    print(f"Wrote readable report: {text_path}")
    print(f"Wrote CSV summary:    {csv_path}")


if __name__ == "__main__":
    main()
