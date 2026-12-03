import json
from datetime import date, datetime

import httpx2
import pytest

from explanations.explainer import SYSTEM_PROMPT, ExplanationError, explain_violation
from planning_rules.models import DEFAULT_CONFIG, DayOffRequest, Shift, ShiftKind
from planning_rules.rules import check_schedule

SHIFTS = [
    Shift("nurse-1", datetime(2026, 11, 2, 8, 0), datetime(2026, 11, 2, 20, 0), ShiftKind.DAY),
    Shift("nurse-1", datetime(2026, 11, 3, 7, 0), datetime(2026, 11, 3, 19, 0), ShiftKind.DAY),
    Shift("nurse-2", datetime(2026, 11, 4, 20, 0), datetime(2026, 11, 5, 8, 0), ShiftKind.NIGHT),
]
REQUESTS = [
    DayOffRequest("nurse-1", date(2026, 11, 6)),
    DayOffRequest("nurse-2", date(2026, 11, 7)),
]
VIOLATION = check_schedule(SHIFTS, REQUESTS)[0]
VALID_ANSWER = {
    "rule": "repos_quotidien",
    "explanation": "Il n'y a que 11 heures entre la fin du poste de lundi et celui de mardi.",
}


def explain(fake_anthropic, max_tokens=400, model="claude-haiku-5-5"):
    """Fait expliquer l'infraction de repos de nurse-1 par la fausse API."""

    return explain_violation(
        fake_anthropic.client,
        VIOLATION,
        SHIFTS,
        REQUESTS,
        DEFAULT_CONFIG,
        model=model,
        max_tokens=max_tokens,
    )


def test_explanation_is_read_from_the_json_response(fake_anthropic):
    fake_anthropic.response = fake_anthropic.reply_json(VALID_ANSWER)

    assert explain(fake_anthropic) == VALID_ANSWER["explanation"]


def test_request_is_capped_by_max_tokens(fake_anthropic):
    fake_anthropic.response = fake_anthropic.reply_json(VALID_ANSWER)

    explain(fake_anthropic, max_tokens=123, model="claude-sonnet-5-5")

    assert fake_anthropic.sent["max_tokens"] == 123
    assert fake_anthropic.sent["model"] == "claude-sonnet-5-5"


def test_request_disables_thinking_and_asks_for_json(fake_anthropic):
    fake_anthropic.response = fake_anthropic.reply_json(VALID_ANSWER)

    explain(fake_anthropic)

    assert fake_anthropic.sent["thinking"] == {"type": "disabled"}
    response_format = fake_anthropic.sent["output_config"]["format"]
    assert response_format["type"] == "json_schema"
    assert response_format["schema"]["required"] == ["rule", "explanation"]


def test_prompt_contains_the_violation_and_the_schedule_of_its_staff_member(fake_anthropic):
    fake_anthropic.response = fake_anthropic.reply_json(VALID_ANSWER)

    explain(fake_anthropic)

    assert fake_anthropic.sent["system"] == SYSTEM_PROMPT
    prompt = fake_anthropic.sent["messages"][0]["content"]
    assert "Repos de 11:00 inférieur à 12:00." in prompt
    assert "repos_quotidien" in prompt
    assert "2026-11-02T20:00:00" in prompt
    assert "2026-11-03T07:00:00" in prompt
    assert '"12:00"' in prompt
    assert "2026-11-06" in prompt


def test_prompt_leaves_out_other_staff_members(fake_anthropic):
    fake_anthropic.response = fake_anthropic.reply_json(VALID_ANSWER)

    explain(fake_anthropic)

    prompt = fake_anthropic.sent["messages"][0]["content"]
    assert "2026-11-04T20:00:00" not in prompt
    assert "2026-11-07" not in prompt


def test_truncated_response_is_rejected(fake_anthropic):
    fake_anthropic.response = fake_anthropic.reply_json(VALID_ANSWER, stop_reason="max_tokens")

    with pytest.raises(ExplanationError):
        explain(fake_anthropic)


def test_refusal_is_rejected(fake_anthropic):
    fake_anthropic.response = fake_anthropic.reply_json(VALID_ANSWER, stop_reason="refusal")

    with pytest.raises(ExplanationError):
        explain(fake_anthropic)


def test_response_without_text_is_rejected(fake_anthropic):
    fake_anthropic.response = fake_anthropic.reply()

    with pytest.raises(ExplanationError):
        explain(fake_anthropic)


def test_response_with_two_texts_is_rejected(fake_anthropic):
    answer = json.dumps(VALID_ANSWER, ensure_ascii=False)
    fake_anthropic.response = fake_anthropic.reply(answer, answer)

    with pytest.raises(ExplanationError):
        explain(fake_anthropic)


def test_response_that_is_not_json_is_rejected(fake_anthropic):
    fake_anthropic.response = fake_anthropic.reply(VALID_ANSWER["explanation"])

    with pytest.raises(ExplanationError):
        explain(fake_anthropic)


@pytest.mark.parametrize(
    "answer",
    [
        {"rule": "repos_quotidien"},
        {"rule": "repos_quotidien", "explanation": 42},
        ["repos_quotidien", "Il n'y a que 11 heures entre les deux postes."],
    ],
    ids=["missing", "not_text", "not_an_object"],
)
def test_response_without_explanation_is_rejected(fake_anthropic, answer):
    fake_anthropic.response = fake_anthropic.reply(json.dumps(answer, ensure_ascii=False))

    with pytest.raises(ExplanationError):
        explain(fake_anthropic)


@pytest.mark.parametrize(
    "answer",
    [
        {**VALID_ANSWER, "rule": "desiderata"},
        {"explanation": VALID_ANSWER["explanation"]},
    ],
    ids=["other_rule", "missing_rule"],
)
def test_explanation_of_another_rule_is_rejected(fake_anthropic, answer):
    fake_anthropic.response = fake_anthropic.reply_json(answer)

    with pytest.raises(ExplanationError):
        explain(fake_anthropic)


def test_blank_explanation_is_rejected(fake_anthropic):
    fake_anthropic.response = fake_anthropic.reply_json({**VALID_ANSWER, "explanation": "  \n "})

    with pytest.raises(ExplanationError):
        explain(fake_anthropic)


def test_explanation_above_maximum_length_is_rejected(fake_anthropic):
    fake_anthropic.response = fake_anthropic.reply_json({**VALID_ANSWER, "explanation": "a" * 601})

    with pytest.raises(ExplanationError):
        explain(fake_anthropic)


def test_explanation_at_maximum_length_is_accepted(fake_anthropic):
    explanation = "a" * 600
    fake_anthropic.response = fake_anthropic.reply_json(
        {**VALID_ANSWER, "explanation": f" {explanation}\n"}
    )

    assert explain(fake_anthropic) == explanation


def test_api_error_is_raised_as_explanation_error(fake_anthropic):
    fake_anthropic.response = httpx2.Response(
        529, json={"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}
    )

    with pytest.raises(ExplanationError):
        explain(fake_anthropic)


def test_network_error_is_raised_as_explanation_error(fake_anthropic):
    fake_anthropic.response = httpx2.ConnectError("connexion refusée")

    with pytest.raises(ExplanationError):
        explain(fake_anthropic)
