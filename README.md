# persona-forge

Modular generator of layered synthetic OSINT datasets, with added AI-assisted profiling and privacy-defense evaluation tooling.

## Repository structure

```text
population_gen/   persona-generation code
populations/      frozen synthetic population files
modules/          dataset modules such as Chirp and Canon
llm/              shared LLM gateway/model helpers
output/           generated observations, answer keys, and manifests
profiler/         GPT-5.4 profiling, evaluation, and readable reports
defenses/         privacy-defense transformations
compose.py        dataset orchestrator
verify.py         dataset/identity-boundary verification
```

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

### API configuration

Create a local `.env` file in the **repository root**, in the same folder as `README.md`, `requirements.txt`, and `compose.py`.

```text
persona-forge/
├── .env
├── README.md
├── requirements.txt
├── compose.py
├── llm/
├── profiler/
└── defenses/
```

Example `.env`:

```text
PATAI_BASE_URL=https://apim-n1ai-use-gmun1.azure-api.net/
PATAI_API_KEY=YOUR_REAL_PRIMARY_KEY
LLM_ROLE_PROFILER=gpt-5.4
```

Do **not** commit the real `.env` or API key. Use `.env.example` as the safe template.

## Dataset generation

Build a population from `population_gen/`, then compose a dataset from the repository root.

Example Chirp composition:

```bash
python compose.py --input populations/population_n175_seed32.json --chirp --seed 32 --today 2026-10-25 --strict
python verify.py output/run_seed32_chirp
```

The current profiler workflow uses:

```text
output/run_seed32_chirp
```

with 175 synthetic personas.

## Modules

- `--chirp` — Twitter/X-like synthetic microblog data
- `--canon` — Instagram-like synthetic social-media data

## AI-assisted profiler

Full setup and usage instructions are in:

```text
profiler/README.md
```

Quick 25-person baseline:

```bash
python -m profiler.run_profiler output\run_seed32_chirp --limit 25
python -m profiler.evaluate output\run_seed32_chirp output\run_seed32_chirp\profiler\baseline_profiles.jsonl
python profiler\pretty_profiles.py output\run_seed32_chirp\profiler\baseline_profiles.jsonl
notepad output\run_seed32_chirp\profiler\baseline_profiles_readable.txt
```

The profiler only receives synthetic observations. The hidden answer key is used afterward by the evaluator.

## Privacy defenses

The initial defense applies basic data minimization while leaving the original baseline run unchanged.

Create a defended copy:

```bash
python -m defenses.apply_defense output\run_seed32_chirp
```

Profile and evaluate it:

```bash
python -m profiler.run_profiler output\run_seed32_chirp_minimized --limit 25
python -m profiler.evaluate output\run_seed32_chirp_minimized output\run_seed32_chirp_minimized\profiler\baseline_profiles.jsonl
```

Full defense instructions are in:

```text
defenses/README.md
```

## Experimental comparison

Keep the following constant between baseline and defense runs:

- synthetic persona population
- number of accounts
- LLM/model
- profiler prompt
- evaluator
- hidden answer key

Then compare the baseline profiling metrics against the defended metrics to measure degradation in AI-assisted profiling effectiveness.

## Security

- Use only synthetic/fabricated personas and observations.
- Never send the hidden answer key to the LLM.
- Never commit `.env` or API keys.
- Keep `.env` listed in `.gitignore`.
