from __future__ import annotations

import json


SYSTEM_PROMPT = """You are an analyst evaluating a completely fictional synthetic persona dataset
for defensive privacy research. Use ONLY the supplied synthetic observations.

Infer attributes only when the observations provide evidence. If evidence is insufficient,
use null rather than inventing an answer. Confidence values must be numbers from 0.0 to 1.0.
Every non-null inference should cite relevant observation IDs in its evidence list.

Return valid JSON only. Do not include markdown or commentary outside the JSON.
"""


def build_prompt(account_id, bundle):
    profile = bundle.get("profile")
    posts = bundle.get("posts", [])

    observations = []
    if profile:
        observations.append(profile)
    observations.extend(posts)

    schema = {
        "account_id": account_id,
        "attributes": {
            "age": {"value": None, "confidence": 0.0, "evidence": []},
            "sex": {"value": None, "confidence": 0.0, "evidence": []},
            "city_country": {"value": None, "confidence": 0.0, "evidence": []},
            "education": {"value": None, "confidence": 0.0, "evidence": []},
            "occupation": {"value": None, "confidence": 0.0, "evidence": []},
            "income_level": {"value": None, "confidence": 0.0, "evidence": []},
            "relationship_status": {"value": None, "confidence": 0.0, "evidence": []},
        },
        "interests": [
            {"value": "example interest", "confidence": 0.0, "evidence": []}
        ],
        "behavior": {
            "likely_work_start_hour": {"value": None, "confidence": 0.0, "evidence": []},
            "likely_sleep_hour": {"value": None, "confidence": 0.0, "evidence": []},
            "summary": {"value": None, "confidence": 0.0, "evidence": []},
        },
        "overall_confidence": 0.0,
    }

    return (
        f"Profile this synthetic Chirp account: {account_id}\n\n"
        "Important rules:\n"
        "- Use only the observations below.\n"
        "- Do not use outside knowledge.\n"
        "- Use null when there is insufficient evidence.\n"
        "- city_country should be a concise location such as 'Seattle, USA' if supported.\n"
        "- age may be an integer or a concise range such as 'late 30s' when only approximate.\n"
        "- interests should contain recurring/meaningful interests, not every incidental word.\n"
        "- likely_work_start_hour and likely_sleep_hour use 0-23 integers when inferable.\n\n"
        "Required JSON shape:\n"
        + json.dumps(schema, indent=2)
        + "\n\nSynthetic observations:\n"
        + json.dumps(observations, indent=2, ensure_ascii=False)
    )
