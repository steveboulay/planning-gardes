"""Appel à l'API Anthropic et contrôle de sa réponse."""

import json
from collections.abc import Sequence

import anthropic

from planning_rules.models import DayOffRequest, RulesConfig, Shift, Violation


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
        messages=[{"role": "user", "content": violation.message}],
    )
    return json.loads(message.content[0].text)["explanation"]
