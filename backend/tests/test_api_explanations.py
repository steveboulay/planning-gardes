import logging
from datetime import datetime, timedelta

import pytest
from django.urls import reverse

from api import views
from schedules.models import Shift, StaffMember

pytestmark = pytest.mark.django_db

REQUEST = {
    "start": "2026-11-02",
    "end": "2026-11-08",
    "staff_id": "nurse-1",
    "day": "2026-11-03",
    "rule": "repos_quotidien",
    "message": "Repos de 11:00 inférieur à 12:00.",
}

VALID_ANSWER = {
    "rule": "repos_quotidien",
    "explanation": "Il n'y a que 11 heures entre la fin du poste de lundi et celui de mardi.",
}


def store_shift(staff: StaffMember, start: datetime, hours: int = 12, kind: str = "jour") -> Shift:
    """Enregistre un poste en base et le retourne.

    Un poste par défaut est un poste de jour de 12 heures.
    """

    return Shift.objects.create(
        staff=staff, start=start, end=start + timedelta(hours=hours), kind=kind
    )


@pytest.fixture
def short_rest(nurse) -> None:
    """Deux postes de nurse-1 séparés de 11 heures : une infraction de repos le mardi 3."""

    store_shift(nurse, datetime(2026, 11, 2, 8, 0))
    store_shift(nurse, datetime(2026, 11, 3, 7, 0))


@pytest.fixture
def ai(settings, monkeypatch, fake_anthropic):
    """Une clé de test, et la fausse API à la place du vrai client."""

    settings.EXPLANATIONS_API_KEY = "cle-de-test"
    monkeypatch.setattr(views, "anthropic_client", lambda: fake_anthropic.client)
    return fake_anthropic


def explain(api_client, **changes):
    """Demande l'explication de l'infraction de REQUEST, modifiée par `changes`."""

    return api_client.post(reverse("explain-violation"), {**REQUEST, **changes}, format="json")


@pytest.mark.usefixtures("short_rest")
def test_stored_violation_is_explained_by_the_ai(api_client, ai):
    ai.response = ai.reply_json(VALID_ANSWER)

    response = explain(api_client)

    assert response.status_code == 200
    assert response.json() == {"explanation": VALID_ANSWER["explanation"], "source": "ia"}


@pytest.mark.usefixtures("short_rest")
def test_second_rest_violation_of_the_same_day_is_explained(api_client, ai, nurse):
    store_shift(nurse, datetime(2026, 11, 3, 21, 0), hours=3)
    ai.response = ai.reply_json(VALID_ANSWER)

    explain(api_client, message="Repos de 02:00 inférieur à 12:00.")

    assert "Repos de 02:00 inférieur à 12:00." in ai.sent["messages"][0]["content"]


@pytest.mark.usefixtures("short_rest")
def test_unknown_violation_is_not_sent_to_the_ai(api_client, ai):
    response = explain(api_client, rule="desiderata")

    assert response.status_code == 404
    assert ai.requests == []


@pytest.mark.usefixtures("short_rest")
def test_engine_message_is_returned_when_the_ai_answer_is_rejected(api_client, ai):
    ai.response = ai.reply('{"rule": "repos_quotidien", "explan', stop_reason="max_tokens")

    response = explain(api_client)

    assert response.status_code == 200
    assert response.json() == {
        "explanation": "Repos de 11:00 inférieur à 12:00.",
        "source": "moteur",
        "reason": "ia_indisponible",
    }


@pytest.mark.usefixtures("short_rest")
def test_engine_message_is_returned_without_api_key(api_client, monkeypatch, fake_anthropic):
    monkeypatch.setattr(views, "anthropic_client", lambda: fake_anthropic.client)

    response = explain(api_client)

    assert response.json() == {
        "explanation": "Repos de 11:00 inférieur à 12:00.",
        "source": "moteur",
        "reason": "non_configuree",
    }
    assert fake_anthropic.requests == []


def test_explanation_request_requires_the_violation(api_client):
    response = api_client.post(
        reverse("explain-violation"), {"start": "2026-11-02", "end": "2026-11-08"}, format="json"
    )

    assert response.status_code == 400
    assert set(response.json()) == {"staff_id", "day", "rule", "message"}


@pytest.mark.usefixtures("short_rest")
def test_configured_model_and_token_cap_are_sent(api_client, ai, settings):
    settings.EXPLANATIONS_MODEL = "claude-sonnet-5-5"
    settings.EXPLANATIONS_MAX_TOKENS = 250
    ai.response = ai.reply_json(VALID_ANSWER)

    explain(api_client)

    assert ai.sent["model"] == "claude-sonnet-5-5"
    assert ai.sent["max_tokens"] == 250


@pytest.mark.usefixtures("short_rest")
def test_staff_member_is_not_identified_to_the_ai(api_client, ai):
    ai.response = ai.reply_json(VALID_ANSWER)

    explain(api_client)

    body = ai.requests[0].content.decode()
    for identifier in ["nurse-1", "Alice", "Martin"]:
        assert identifier not in body


@pytest.mark.usefixtures("short_rest")
def test_rejected_answer_is_logged(api_client, ai, caplog):
    ai.response = ai.reply_json({**VALID_ANSWER, "rule": "desiderata"})

    with caplog.at_level(logging.WARNING, logger="api.views"):
        explain(api_client)

    assert "autre règle" in caplog.text
