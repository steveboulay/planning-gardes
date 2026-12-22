import logging
from datetime import date

import anthropic
from django.conf import settings
from rest_framework.exceptions import NotFound
from rest_framework.generics import ListAPIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from api.serializers import (
    CheckScheduleSerializer,
    ExplainViolationSerializer,
    PeriodSerializer,
    StaffMemberSerializer,
    StoredShiftSerializer,
    ViolationSerializer,
)
from explanations.explainer import ExplanationError, explain_violation
from planning_rules import models as engine
from planning_rules.models import DEFAULT_CONFIG
from planning_rules.rules import check_schedule
from schedules.models import DayOffRequest, Shift, ShiftQuerySet, StaffMember

logger = logging.getLogger(__name__)


class CheckScheduleView(APIView):
    def post(self, request: Request) -> Response:
        serializer = CheckScheduleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        violations = check_schedule(
            shifts=serializer.validated_data["shifts"],
            requests=serializer.validated_data["day_off_requests"],
            config=serializer.validated_data.get("config", DEFAULT_CONFIG),
        )
        return Response({"violations": ViolationSerializer(violations, many=True).data})


def validated_period(request: Request) -> tuple[date, date]:
    """Valide la période de la chaîne de requête et renvoie son début et sa fin."""

    serializer = PeriodSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data["start"], serializer.validated_data["end"]


class StaffMemberListView(ListAPIView[StaffMember]):
    queryset = StaffMember.objects.all()
    serializer_class = StaffMemberSerializer


class ShiftListView(ListAPIView[Shift]):
    serializer_class = StoredShiftSerializer

    def get_queryset(self) -> ShiftQuerySet:
        start, end = validated_period(self.request)
        return Shift.objects.starting_between(start, end)


def stored_schedule(
    start: date, end: date
) -> tuple[list[engine.Shift], list[engine.DayOffRequest]]:
    """Postes et demandes de repos enregistrés de la période, convertis pour le moteur."""

    shifts = [shift.to_engine() for shift in Shift.objects.starting_between(start, end)]
    day_off_requests = [
        day_off.to_engine() for day_off in DayOffRequest.objects.between(start, end)
    ]
    return shifts, day_off_requests


class StoredViolationsView(APIView):
    def get(self, request: Request) -> Response:
        start, end = validated_period(request)
        shifts, day_off_requests = stored_schedule(start, end)
        violations = check_schedule(shifts=shifts, requests=day_off_requests)
        return Response({"violations": ViolationSerializer(violations, many=True).data})


def anthropic_client() -> anthropic.Anthropic:
    """Client de l'API Anthropic, configuré par les réglages EXPLANATIONS_*."""

    return anthropic.Anthropic(
        api_key=settings.EXPLANATIONS_API_KEY,
        timeout=settings.EXPLANATIONS_TIMEOUT,
        max_retries=1,
    )


class ExplainViolationView(APIView):
    def post(self, request: Request) -> Response:
        serializer = ExplainViolationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        shifts, day_off_requests = stored_schedule(data["start"], data["end"])
        violation = next(
            (
                violation
                for violation in check_schedule(shifts=shifts, requests=day_off_requests)
                if (violation.staff_id, violation.day, violation.rule, violation.message)
                == (data["staff_id"], data["day"], data["rule"], data["message"])
            ),
            None,
        )
        if violation is None:
            raise NotFound("Aucune infraction ne correspond à cette demande.")
        if not settings.EXPLANATIONS_API_KEY:
            return Response(
                {"explanation": violation.message, "source": "moteur", "reason": "non_configuree"}
            )
        try:
            with anthropic_client() as client:
                explanation = explain_violation(
                    client,
                    violation,
                    shifts,
                    day_off_requests,
                    DEFAULT_CONFIG,
                    model=settings.EXPLANATIONS_MODEL,
                    max_tokens=settings.EXPLANATIONS_MAX_TOKENS,
                )
        except ExplanationError as error:
            logger.warning("Explication de l'IA écartée : %s", error)
            return Response(
                {"explanation": violation.message, "source": "moteur", "reason": "ia_indisponible"}
            )
        return Response({"explanation": explanation, "source": "ia"})
