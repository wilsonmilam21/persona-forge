from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path


def read_jsonl(path: Path):
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_observations(run_dir):
    run_dir = Path(run_dir)
    obs_dir = run_dir / "observations"
    profiles = read_jsonl(obs_dir / "chirp_profiles.jsonl")
    posts = read_jsonl(obs_dir / "chirp_posts.jsonl")

    grouped = defaultdict(lambda: {"profile": None, "posts": []})

    for row in profiles:
        grouped[row["account_id"]]["profile"] = row

    for row in posts:
        grouped[row["account_id"]]["posts"].append(row)

    for account_id in grouped:
        grouped[account_id]["posts"].sort(
            key=lambda r: (r.get("timestamp") or "", r.get("obs_id") or "")
        )

    return dict(grouped)
