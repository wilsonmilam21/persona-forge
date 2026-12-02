from __future__ import annotations

import argparse
import json
from pathlib import Path

from llm import complete_json
from llm.registry import resolve
from .io import load_observations
from .prompt import SYSTEM_PROMPT, build_prompt


def main():
    parser = argparse.ArgumentParser(description="Profile synthetic Persona Forge Chirp accounts.")
    parser.add_argument("run_dir", help=r"Run directory, e.g. output\run_seed32_chirp")
    parser.add_argument("--limit", type=int, default=None, help="Profile only the first N account IDs.")
    parser.add_argument("--dry-run", action="store_true", help="Print the first prompt without calling the API.")
    parser.add_argument("--model", default=None, help="Optional model alias override, e.g. gpt-5.4")
    parser.add_argument("--max-tokens", type=int, default=3000)
    args = parser.parse_args()

    run_dir = Path(args.run_dir)
    grouped = load_observations(run_dir)
    account_ids = sorted(grouped)
    if args.limit is not None:
        account_ids = account_ids[:args.limit]

    if not account_ids:
        raise SystemExit("No Chirp accounts found.")

    if args.dry_run:
        account_id = account_ids[0]
        print(SYSTEM_PROMPT)
        print()
        print(build_prompt(account_id, grouped[account_id]))
        return

    spec = resolve(role="profiler", model=args.model)
    out_dir = run_dir / "profiler"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "baseline_profiles.jsonl"

    with out_path.open("w", encoding="utf-8") as f:
        total = len(account_ids)
        for idx, account_id in enumerate(account_ids, 1):
            prompt = build_prompt(account_id, grouped[account_id])
            result = complete_json(
                SYSTEM_PROMPT,
                prompt,
                max_tokens=args.max_tokens,
                role="profiler",
                model=args.model,
            )
            row = {
                "account_id": account_id,
                "model_role": "profiler",
                "model_override": args.model,
                "result": result,
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            print(f"[{idx}/{total}] profiled {account_id}")

    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
