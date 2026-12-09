from datetime import timedelta

from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Q
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import CanReadAnalytics
from config.serializers import LowercaseChoiceField
from library.models import Loan
from renewals.models import RenewalRequest


class RenewalFactSerializer(serializers.ModelSerializer):
    status = LowercaseChoiceField(RenewalRequest.Status.values)
    book_id = serializers.IntegerField(source="loan.book_id")
    previous_due_date = serializers.DateField(source="decision.previous_due_date", default=None)
    new_due_date = serializers.DateField(source="decision.new_due_date", default=None)

    class Meta:
        model = RenewalRequest
        fields = ["id", "book_id", "status", "requested_due_date", "requested_at", "decided_at", "previous_due_date", "new_due_date"]


class RenewalFacts(ListAPIView):
    permission_classes = [CanReadAnalytics]
    serializer_class = RenewalFactSerializer
    queryset = RenewalRequest.objects.select_related("loan", "decision").order_by("pk")


class RenewalSummarySerializer(serializers.Serializer):
    total = serializers.IntegerField()
    pending = serializers.IntegerField()
    approved = serializers.IntegerField()
    declined = serializers.IntegerField()
    overdue_open_loans = serializers.IntegerField()
    at_risk_open_loans = serializers.IntegerField()
    approval_rate = serializers.FloatField(allow_null=True)
    decline_rate = serializers.FloatField(allow_null=True)
    average_decision_seconds = serializers.FloatField(allow_null=True)


class RenewalSummary(APIView):
    permission_classes = [CanReadAnalytics]

    @extend_schema(responses=RenewalSummarySerializer)
    def get(self, request):
        duration = ExpressionWrapper(F("decided_at") - F("requested_at"), output_field=DurationField())
        status = RenewalRequest.Status
        counts = RenewalRequest.objects.aggregate(
            total=Count("pk"),
            pending=Count("pk", filter=Q(status=status.PENDING)),
            approved=Count("pk", filter=Q(status=status.APPROVED)),
            declined=Count("pk", filter=Q(status=status.DECLINED)),
            average=Avg(duration),
        )
        decided_count = counts["approved"] + counts["declined"]
        average = counts.pop("average")
        today = timezone.localdate()
        risk = Loan.objects.filter(returned_on__isnull=True).aggregate(
            overdue_open_loans=Count("pk", filter=Q(due_date__lt=today)),
            at_risk_open_loans=Count("pk", filter=Q(due_date__range=(today, today + timedelta(days=7)))),
        )
        return Response({
            **counts,
            **risk,
            "approval_rate": counts["approved"] / decided_count if decided_count else None,
            "decline_rate": counts["declined"] / decided_count if decided_count else None,
            "average_decision_seconds": average.total_seconds() if average is not None else None,
        })
