FILES TO ADD TO YOUR PERSONA-FORGE FORK

Copy these into the ROOT of your fork:

    persona-forge\
        profiler\
            __init__.py
            run_profiler.py
            evaluate.py
            io.py
            prompt.py
            pretty_profiles.py
            README.md

        defenses\
            __init__.py
            apply_defense.py
            minimization.py
            README.md

        .env.example

ALSO UPDATE THE EXISTING .gitignore

Add these lines if they are not already present:

    .env
    .venv/
    __pycache__/
    *.pyc

IMPORTANT: DO NOT COMMIT YOUR REAL .env

Your real local file belongs here:

    persona-forge\.env

It should be in the SAME directory as:

    README.md
    requirements.txt
    compose.py
    llm\
    profiler\
    defenses\

Your real local .env should contain:

    PATAI_BASE_URL=https://apim-n1ai-use-gmun1.azure-api.net/
    PATAI_API_KEY=YOUR_REAL_PRIMARY_KEY
    LLM_ROLE_PROFILER=gpt-5.4

The committed .env.example contains only a placeholder key.

WHY:
A real API key committed to GitHub becomes part of repository history and can be
exposed even if the file is later deleted. Each teammate should create/copy their
own local .env instead.

AFTER COPYING THE FILES

From the repo root:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

Then create/copy the local .env into the repository root.

Full profiler and defense commands are in:

    profiler\README.md
