# Persona Forge LLM Profiler

This folder adds an LLM-based profiler to Persona Forge for the defensive privacy experiment.

The profiler reads **synthetic Chirp observations only**, asks the configured LLM to infer
attributes/interests/behavior, saves those predictions, and then uses a separate evaluator
to compare the predictions against the hidden synthetic answer key.

The answer key is **never sent to the LLM**.

## Verified configuration

This package is configured for the current Persona Forge repository layout and the latest
verified Chirp run used by this project:

- Chirp run: `output\run_seed32_chirp`
- Population: `populations\population_n175_seed32.json`
- Personas: 175
- Profiler model used for baseline work: GPT-5.4
- Gateway: Mason / PatriotAI API

## IMPORTANT: where to put `.env`

Create or copy your `.env` file into the **ROOT of the repository**.

Correct location:

    persona-forge-main\
        .env                  <-- PUT YOUR REAL API SETTINGS HERE
        README.md
        requirements.txt
        compose.py
        llm\
        profiler\
        defenses\
        output\
        populations\

Do **not** put `.env` inside `profiler`, `llm`, or `defenses`.

The `llm` package loads `.env` from the repository root automatically.

Your working `.env` should contain:

    PATAI_BASE_URL=https://apim-n1ai-use-gmun1.azure-api.net/
    PATAI_API_KEY=YOUR_REAL_PRIMARY_KEY
    LLM_ROLE_PROFILER=gpt-5.4

Never commit or share your real `.env` or API key. `.env` is ignored by Git.

A safe `.env.example` is included in the repo. It does not contain a real key.

---

# FIRST-TIME SETUP ON A NEW COMPUTER

Open Command Prompt and go to the extracted repository folder.

Example:

    cd /d "C:\Users\YOUR_USERNAME\Desktop\persona-forge-main"

Create the virtual environment:

    python -m venv .venv

Activate it:

    .venv\Scripts\activate

Install dependencies:

    pip install -r requirements.txt

Copy your real `.env` into the repository root as described above.

Verify the profiler model/API configuration without printing your key:

    python -c "from llm.registry import resolve; s=resolve(role='profiler'); print('MODEL:',s['name']); print('URL:',s['base_url']); print('AUTH HEADER:',s['auth_header']); print('KEY LOADED:',bool(s['key']))"

Expected configuration:

    MODEL: gpt-5.4
    URL: https://apim-n1ai-use-gmun1.azure-api.net/openai/v1
    AUTH HEADER: api-key
    KEY LOADED: True

---

# NORMAL STARTUP EACH TIME

Open Command Prompt.

Go to the repository:

    cd /d "C:\Users\YOUR_USERNAME\Desktop\persona-forge-main"

Activate the virtual environment:

    .venv\Scripts\activate

You should now see `(.venv)` at the start of the Command Prompt line.

---

# OPTIONAL DRY RUN

A dry run checks that the profiler can read the dataset and build a prompt without calling
the API or using API tokens.

    python -m profiler.run_profiler output\run_seed32_chirp --limit 1 --dry-run

---

# RUN THE BASELINE PROFILER

## 1 persona

    python -m profiler.run_profiler output\run_seed32_chirp --limit 1

## 5 personas

    python -m profiler.run_profiler output\run_seed32_chirp --limit 5

## 25 personas

    python -m profiler.run_profiler output\run_seed32_chirp --limit 25

## 50 personas

    python -m profiler.run_profiler output\run_seed32_chirp --limit 50

## All 175 personas

    python -m profiler.run_profiler output\run_seed32_chirp --limit 175

The raw predictions are written to:

    output\run_seed32_chirp\profiler\baseline_profiles.jsonl

---

# GRADE / EVALUATE THE BASELINE RESULTS

After the profiler finishes, compare its predictions to the hidden synthetic answer key:

    python -m profiler.evaluate output\run_seed32_chirp output\run_seed32_chirp\profiler\baseline_profiles.jsonl

The evaluator prints results in Command Prompt, including:

- age exact-match accuracy
- sex exact-match accuracy
- city/country exact-match accuracy
- occupation exact-match accuracy
- relationship-status exact-match accuracy
- mean self-reported confidence
- interest precision
- interest recall
- interest F1 score

Important: the current evaluator uses strict/exact matching for several fields. Treat these
numbers as **exact-match baseline scores**. Semantically similar predictions can still be
counted wrong.

---

# MAKE THE PROFILER OUTPUT EASY TO READ

Generate readable TXT and CSV summaries:

    python profiler\pretty_profiles.py output\run_seed32_chirp\profiler\baseline_profiles.jsonl

This creates:

    output\run_seed32_chirp\profiler\baseline_profiles_readable.txt
    output\run_seed32_chirp\profiler\baseline_profiles_summary.csv

Open the readable text file:

    notepad output\run_seed32_chirp\profiler\baseline_profiles_readable.txt

Open the CSV in Excel:

    start excel "output\run_seed32_chirp\profiler\baseline_profiles_summary.csv"

---

# COMPLETE BASELINE WORKFLOW — COPY/PASTE VERSION

For a 25-person run:

    cd /d "C:\Users\YOUR_USERNAME\Desktop\persona-forge-main"
    .venv\Scripts\activate
    python -m profiler.run_profiler output\run_seed32_chirp --limit 25
    python -m profiler.evaluate output\run_seed32_chirp output\run_seed32_chirp\profiler\baseline_profiles.jsonl
    python profiler\pretty_profiles.py output\run_seed32_chirp\profiler\baseline_profiles.jsonl
    notepad output\run_seed32_chirp\profiler\baseline_profiles_readable.txt
    start excel "output\run_seed32_chirp\profiler\baseline_profiles_summary.csv"

---

# BASIC DATA-MINIMIZATION DEFENSE

The included defense makes a new copy of the Chirp run and removes/coarsens selected
metadata. The original baseline data is left unchanged.

The basic defense currently:

- removes profile display names
- removes profile bios
- removes profile locations
- removes follower/following/post counts
- coarsens join date
- coarsens exact post timestamps to dates
- removes hashtags
- removes mentions
- removes engagement counts
- removes client/device metadata
- removes geotags
- removes thread/parent metadata
- leaves post text unchanged

## Delete an old minimized run before regenerating

If `output\run_seed32_chirp_minimized` already exists:

    rmdir /s /q output\run_seed32_chirp_minimized

## Create a fresh defended dataset

    python -m defenses.apply_defense output\run_seed32_chirp

This creates:

    output\run_seed32_chirp_minimized

## Profile 25 defended personas

    python -m profiler.run_profiler output\run_seed32_chirp_minimized --limit 25

## Grade the defended predictions

    python -m profiler.evaluate output\run_seed32_chirp_minimized output\run_seed32_chirp_minimized\profiler\baseline_profiles.jsonl

## Make defended results readable

    python profiler\pretty_profiles.py output\run_seed32_chirp_minimized\profiler\baseline_profiles.jsonl

## Open defended readable text

    notepad output\run_seed32_chirp_minimized\profiler\baseline_profiles_readable.txt

## Open defended CSV in Excel

    start excel "output\run_seed32_chirp_minimized\profiler\baseline_profiles_summary.csv"

---

# COMPLETE DEFENSE WORKFLOW — COPY/PASTE VERSION

    cd /d "C:\Users\YOUR_USERNAME\Desktop\persona-forge-main"
    .venv\Scripts\activate
    rmdir /s /q output\run_seed32_chirp_minimized
    python -m defenses.apply_defense output\run_seed32_chirp
    python -m profiler.run_profiler output\run_seed32_chirp_minimized --limit 25
    python -m profiler.evaluate output\run_seed32_chirp_minimized output\run_seed32_chirp_minimized\profiler\baseline_profiles.jsonl
    python profiler\pretty_profiles.py output\run_seed32_chirp_minimized\profiler\baseline_profiles.jsonl
    notepad output\run_seed32_chirp_minimized\profiler\baseline_profiles_readable.txt
    start excel "output\run_seed32_chirp_minimized\profiler\baseline_profiles_summary.csv"

If the minimized directory does not exist yet, skip the `rmdir` command.

---

# WHAT TO COMPARE

Use the same:

- Chirp personas
- answer key
- GPT-5.4 profiler
- profiler prompt
- number of accounts
- evaluator

Then compare:

    BASELINE:
    output\run_seed32_chirp

    DEFENDED:
    output\run_seed32_chirp_minimized

A decrease in profiling accuracy/recall/F1/confidence after applying the defense is the
measured defensive effect.

---

# OUTPUT FILES

Baseline raw LLM predictions:

    output\run_seed32_chirp\profiler\baseline_profiles.jsonl

Baseline readable report:

    output\run_seed32_chirp\profiler\baseline_profiles_readable.txt

Baseline spreadsheet:

    output\run_seed32_chirp\profiler\baseline_profiles_summary.csv

Defended raw LLM predictions:

    output\run_seed32_chirp_minimized\profiler\baseline_profiles.jsonl

Defended readable report:

    output\run_seed32_chirp_minimized\profiler\baseline_profiles_readable.txt

Defended spreadsheet:

    output\run_seed32_chirp_minimized\profiler\baseline_profiles_summary.csv

---

# SECURITY / EXPERIMENT RULES

1. Never give the answer key to the LLM.
2. Never commit `.env` or an API key.
3. Keep the model, prompt, and evaluator fixed between baseline and defended runs.
4. Do not modify the original run when applying a defense.
5. Keep the persona count the same when comparing baseline vs. defense.
6. Record the dataset/run name and model used for each experiment.
