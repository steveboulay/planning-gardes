import json
from typing import Any

import anthropic
import httpx2
import pytest
from rest_framework.test import APIClient

from api import views
from schedules.models import StaffMember


@pytest.fixture
def api_client() -> APIClient:
    """Client de test de DRF, sans authentification.

    Il appelle l'application directement, sans serveur HTTP : c'est l'équivalent
    du KernelBrowser de Symfony.
    """

    return APIClient()


@pytest.fixture
def nurse() -> StaffMember:
    """Soignant nurse-1, enregistré en base."""

    return StaffMember.objects.create(code="nurse-1", full_name="Alice Martin")


@pytest.fixture(autouse=True)
def no_anthropic_api_key(settings) -> None:
    """Vide la clé de l'API pour tous les tests, même si elle est définie dans le terminal."""

    settings.EXPLANATIONS_API_KEY = ""


@pytest.fixture(autouse=True)
def no_real_anthropic_client(monkeypatch) -> None:
    """Fait échouer tout test qui créerait le vrai client de l'API au lieu du faux."""

    def forbidden_client() -> anthropic.Anthropic:
        pytest.fail("Client réel de l'API Anthropic : utiliser la fixture fake_anthropic.")

    monkeypatch.setattr(views, "anthropic_client", forbidden_client)


class FakeAnthropicApi:
    """Fausse API Anthropic : le vrai client du SDK, avec un transport HTTP simulé."""

    def __init__(self) -> None:
        self.requests: list[httpx2.Request] = []
        self.response: httpx2.Response | Exception = self.reply()
        self.client = anthropic.Anthropic(
            api_key="cle-de-test",
            max_retries=0,
            http_client=httpx2.Client(transport=httpx2.MockTransport(self.handle)),
        )

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(request)
        if isinstance(self.response, Exception):
            raise self.response
        return self.response

    def reply(self, *texts: str, stop_reason: str = "end_turn") -> httpx2.Response:
        return httpx2.Response(
            200,
            json={
                "id": "msg_test",
                "type": "message",
                "role": "assistant",
                "model": "claude-haiku-5-5",
                "content": [{"type": "text", "text": text} for text in texts],
                "stop_reason": stop_reason,
                "stop_sequence": None,
                "usage": {"input_tokens": 300, "output_tokens": 90},
            },
        )

    def reply_json(self, payload: dict[str, Any], stop_reason: str = "end_turn") -> httpx2.Response:
        return self.reply(json.dumps(payload, ensure_ascii=False), stop_reason=stop_reason)

    @property
    def sent(self) -> dict[str, Any]:
        body: dict[str, Any] = json.loads(self.requests[-1].content)
        return body


@pytest.fixture
def fake_anthropic() -> FakeAnthropicApi:
    """Fausse API Anthropic, qui répond ce qu'on lui donne dans `response`."""

    return FakeAnthropicApi()
