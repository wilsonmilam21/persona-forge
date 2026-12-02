# Basic Defense

Creates a copy of a Persona Forge run and applies simple data minimization to the
Chirp observations. The original run remains unchanged.

## Create defended data

    python -m defenses.apply_defense output\run_seed32_chirp

## Profile 25 defended accounts

    python -m profiler.run_profiler output\run_seed32_chirp_minimized --limit 25

## Evaluate

    python -m profiler.evaluate output\run_seed32_chirp_minimized output\run_seed32_chirp_minimized\profiler\baseline_profiles.jsonl

## Make results readable

    python profiler\pretty_profiles.py output\run_seed32_chirp_minimized\profiler\baseline_profiles.jsonl

## Open text

    notepad output\run_seed32_chirp_minimized\profiler\baseline_profiles_readable.txt
