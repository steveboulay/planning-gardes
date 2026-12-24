"""Appel à l'API Anthropic et contrôle de sa réponse."""

import json
from collections.abc import Sequence

import anthropic
from anthropic.types import Message

from planning_rules.formatting import format_duration
from planning_rules.models import DayOffRequest, RulesConfig, Shift, Violation

MAX_EXPLANATION_LENGTH = 600

# Forme imposée à la réponse du modèle. L'API refuse minLength et maxLength :
# la longueur de l'explication est contrôlée par validated_explanation.
EXPLANATION_SCHEMA = {
    "type": "object",
    "properties": {
        "rule": {"type": "string"},
        "explanation": {"type": "string"},
    },
    "required": ["rule", "explanation"],
    "additionalProperties": False,
}

SYSTEM_PROMPT = (
    "Tu expliques à un cadre de santé, en français, pourquoi un planning de gardes enfreint"
    " une règle. Tu t'appuies uniquement sur les données fournies, sans rien inventer."
    " Tu écris deux ou trois phrases, sans mise en forme. Tu ne proposes pas de nouveau"
    " planning. Tu ne désignes pas le soignant : la page affiche déjà son nom."
)


class ExplanationError(Exception):
    """Explication impossible ou écartée : la page garde alors le message du moteur."""


def build_prompt(
    violation: Violation,
    shifts: Sequence[Shift],
    requests: Sequence[DayOffRequest],
    config: RulesConfig,
) -> str:
    """Consigne et données envoyées au modèle, sans identifiant de soignant.

    Les données sont l'infraction, les seuils, les postes et les demandes de repos.
    """

    data = {
        "violation": {
            "rule": violation.rule,
            "category": violation.category.value,
            "day": violation.day.isoformat(),
            "message": violation.message,
        },
        "thresholds": {
            "min_daily_rest": format_duration(config.min_daily_rest),
            "max_consecutive_nights": config.max_consecutive_nights,
            "max_weekly_duration": format_duration(config.max_weekly_duration),
        },
        "shifts": [
            {
                "start": shift.start.isoformat(),
                "end": shift.end.isoformat(),
                "kind": shift.kind.value,
            }
            for shift in sorted(shifts, key=lambda shift: shift.start)
            if shift.staff_id == violation.staff_id
        ],
        "day_off_requests": [
            request.day.isoformat()
            for request in requests
            if request.staff_id == violation.staff_id
        ],
    }
    return (
        "Explique l'infraction suivante. Recopie son code de règle dans le champ rule.\n"
        f"<planning>\n{json.dumps(data, ensure_ascii=False, indent=2)}\n</planning>"
    )


def validated_explanation(message: Message, violation: Violation) -> str:
    """Contrôle la réponse du modèle et retourne l'explication, ou lève ExplanationError."""

    if message.stop_reason != "end_turn":
        raise ExplanationError(f"réponse interrompue ({message.stop_reason})")
    texts = [block.text for block in message.content if block.type == "text"]
    if len(texts) != 1:
        raise ExplanationError(f"{len(texts)} blocs de texte au lieu d'un")
    try:
        payload = json.loads(texts[0])
    except json.JSONDecodeError as error:
        raise ExplanationError("réponse qui n'est pas du JSON") from error
    if not isinstance(payload, dict):
        raise ExplanationError("explication absente")
    explanation = payload.get("explanation")
    if not isinstance(explanation, str):
        raise ExplanationError("explication absente")
    if payload.get("rule") != violation.rule:
        raise ExplanationError("autre règle")
    explanation = explanation.strip()
    if not explanation:
        raise ExplanationError("explication vide")
    if len(explanation) > MAX_EXPLANATION_LENGTH:
        raise ExplanationError(f"explication de {len(explanation)} caractères")
    return explanation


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

    try:
        message = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=SYSTEM_PROMPT,
            thinking={"type": "disabled"},
            output_config={"format": {"type": "json_schema", "schema": EXPLANATION_SCHEMA}},
            messages=[
                {"role": "user", "content": build_prompt(violation, shifts, requests, config)}
            ],
        )
    except anthropic.APIError as error:
        raise ExplanationError(f"appel à l'API impossible : {error}") from error
    return validated_explanation(message, violation)
