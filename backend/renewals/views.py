from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.generics import GenericAPIView, ListAPIView, ListCreateAPIView, RetrieveAPIView
from rest_framework.response import Response

from accounts.permissions import IsLibrarian, IsReader
from config.serializers import LowercaseChoiceField
from renewals.models import DecisionLog, RenewalRequest
from renewals.services import decide_renewal, submit_renewal


class DecisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DecisionLog
        fields = ["decided_at", "previous_due_date", "new_due_date", "reason"]


class RenewalSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="loan.book.title")
    current_due_date = serializers.DateField(source="loan.due_date")
    status = LowercaseChoiceField(RenewalRequest.Status.values)
    decision = DecisionSerializer(allow_null=True, read_only=True)

    class Meta:
        model = RenewalRequest
        fields = ["id", "loan", "title", "current_due_date", "requested_due_date", "requested_at", "status", "decision"]


class QueueSerializer(RenewalSerializer):
    reader = serializers.IntegerField(source="loan.reader_id")

    class Meta(RenewalSerializer.Meta):
        fields = [*RenewalSerializer.Meta.fields, "reader"]


class SubmissionSerializer(serializers.Serializer):
    loan = serializers.IntegerField(min_value=1, max_value=9223372036854775807)


class ApprovalSerializer(serializers.Serializer):
    new_due_date = serializers.DateField()


class DeclineSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=500)


class ReaderRenewalQuery:
    permission_classes = [IsReader]
    serializer_class = RenewalSerializer

    def get_queryset(self):
        return RenewalRequest.objects.filter(loan__reader=self.request.user).select_related(
            "decision", "loan__book"
        ).order_by("-requested_at", "-pk")


class ReaderRenewalList(ReaderRenewalQuery, ListCreateAPIView):
    @extend_schema(request=SubmissionSerializer, responses={201: RenewalSerializer, 409: None})
    def post(self, request, *args, **kwargs):
        form = SubmissionSerializer(data=request.data)
        form.is_valid(raise_exception=True)
        renewal = submit_renewal(request.user, form.validated_data["loan"])
        return Response(self.get_serializer(renewal).data, status=status.HTTP_201_CREATED)


class ReaderRenewalDetail(ReaderRenewalQuery, RetrieveAPIView):
    pass


class StaffQueue(ListAPIView):
    permission_classes = [IsLibrarian]
    serializer_class = QueueSerializer
    queryset = RenewalRequest.objects.filter(status=RenewalRequest.Status.PENDING).select_related(
        "decision", "loan__book"
    ).order_by("loan__due_date", "requested_at", "pk")


class StaffDecision(GenericAPIView):
    permission_classes = [IsLibrarian]
    decision = None

    def post(self, request, pk):
        form = self.get_serializer(data=request.data)
        form.is_valid(raise_exception=True)
        renewal = decide_renewal(pk, request.user, self.decision, **form.validated_data)
        return Response(QueueSerializer(renewal).data)


@extend_schema(responses={200: QueueSerializer, 409: None})
class StaffApproval(StaffDecision):
    serializer_class = ApprovalSerializer
    decision = RenewalRequest.Status.APPROVED


@extend_schema(responses={200: QueueSerializer, 409: None})
class StaffDecline(StaffDecision):
    serializer_class = DeclineSerializer
    decision = RenewalRequest.Status.DECLINED
