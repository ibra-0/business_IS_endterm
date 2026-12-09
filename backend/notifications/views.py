from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework.generics import GenericAPIView, ListAPIView
from rest_framework.response import Response
from rest_framework.serializers import ModelSerializer

from accounts.permissions import IsReader
from notifications.models import Notification


class NotificationSerializer(ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "request", "message", "created_at", "read_at", "is_read"]


class RecipientNotifications:
    permission_classes = [IsReader]
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user).order_by("-created_at", "-pk")


class NotificationList(RecipientNotifications, ListAPIView):
    pass


class MarkNotificationRead(RecipientNotifications, GenericAPIView):
    @extend_schema(request=None, responses=NotificationSerializer)
    def post(self, request, pk):
        notification = self.get_object()
        self.get_queryset().filter(pk=pk, read_at__isnull=True).update(read_at=timezone.now())
        notification.refresh_from_db()
        return Response(self.get_serializer(notification).data)
