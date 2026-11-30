"""Appel à l'API Anthropic et contrôle de sa réponse."""

import json
from collections.abc import Sequence

import anthropic

from planning_rules.models import DayOffRequest, RulesConfig, Shift, Violation

# Forme imposée à la réponse du modèle. L'API refuse minLength et maxLength :
# la longueur de l'explication sera contrôlée dans le code.
EXPLANATION_SCHEMA = {
    "type": "object",
    "properties": {
        "rule": {"type": "string"},
        "explanation": {"type": "string"},
    },
    "required": ["rule", "explanation"],
    "additionalProperties": False,
}


def explain_violation(
    client: anthropic.Anthropic,
    violation: Violation,
    shifts: Sequence[Shift],
    requests: Sequence[DayOffRequest],
    config: RulesConfig,
    *,
    model: str,
    max_tokens: int,
) -> str:
    """Fait expliquer une infraction par le modèle et retourne son explication."""

    message = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        thinking={"type": "disabled"},
        output_config={"format": {"type": "json_schema", "schema": EXPLANATION_SCHEMA}},
        messages=[{"role": "user", "content": violation.message}],
    )
    return json.loads(message.content[0].text)["explanation"]
