from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from .minimization import minimize_record


OBS_FILES = ("chirp_profiles.jsonl", "chirp_posts.jsonl")


def transform_jsonl(src, dst):
    read_count = 0
    changed_count = 0
    with src.open("r", encoding="utf-8") as fin, dst.open("w", encoding="utf-8") as fout:
        for line in fin:
            line = line.strip()
            if not line:
                continue
            original = json.loads(line)
            defended = minimize_record(original)
            read_count += 1
            if defended != original:
                changed_count += 1
            fout.write(json.dumps(defended, ensure_ascii=False) + "\n")
    return read_count, changed_count


def main():
    parser = argparse.ArgumentParser(description="Apply basic data minimization.")
    parser.add_argument("run_dir")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    src = Path(args.run_dir)
    if not src.exists():
        raise SystemExit(f"Run directory not found: {src}")

    dst = Path(args.output) if args.output else src.with_name(src.name + "_minimized")
    if dst.exists():
        raise SystemExit(
            f"Destination already exists: {dst}\n"
            "Delete it first or choose another path with --output."
        )

    shutil.copytree(src, dst)

    obs_dir = dst / "observations"
    for filename in OBS_FILES:
        target = obs_dir / filename
        if not target.exists():
            print(f"[skip] {filename} not found")
            continue
        temp = target.with_suffix(target.suffix + ".tmp")
        n, changed = transform_jsonl(target, temp)
        temp.replace(target)
        print(f"[ok] {filename}: {changed}/{n} records modified")

    profiler_dir = dst / "profiler"
    if profiler_dir.exists():
        shutil.rmtree(profiler_dir)

    note = {
        "defense": "basic_data_minimization_v1",
        "source_run": str(src),
        "changes": {
            "profiles": [
                "remove display_name",
                "remove bio",
                "remove profile location",
                "remove follower/following/post counts",
                "coarsen join date to year",
            ],
            "posts": [
                "coarsen timestamp to date",
                "remove hashtags",
                "remove mentions",
                "remove engagement counts",
                "remove client metadata",
                "remove geotag",
                "remove thread/parent metadata",
                "leave post text unchanged",
            ],
        },
    }
    (dst / "defense_manifest.json").write_text(json.dumps(note, indent=2), encoding="utf-8")

    print()
    print(f"Defended run created at: {dst}")
    print("Original run was not modified.")


if __name__ == "__main__":
    main()
