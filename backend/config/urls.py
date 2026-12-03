from django.contrib import admin
from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from accounts.views import CurrentUserView
from library.views import ReaderLoanDetail, ReaderLoanList
from notifications.views import MarkNotificationRead, NotificationList
from renewals.analytics import RenewalFacts, RenewalSummary
from renewals.views import (
    ReaderRenewalDetail, ReaderRenewalList, StaffApproval, StaffDecline, StaffQueue,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/token/", TokenObtainPairView.as_view(), name="token"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("api/me/", CurrentUserView.as_view(), name="me"),
    path("api/loans/", ReaderLoanList.as_view(), name="loans"),
    path("api/loans/<int:pk>/", ReaderLoanDetail.as_view(), name="loan"),
    path("api/renewals/", ReaderRenewalList.as_view(), name="renewals"),
    path("api/renewals/<int:pk>/", ReaderRenewalDetail.as_view(), name="renewal"),
    path("api/staff/renewals/", StaffQueue.as_view(), name="staff-queue"),
    path("api/staff/renewals/<int:pk>/approve/", StaffApproval.as_view(), name="approve"),
    path("api/staff/renewals/<int:pk>/decline/", StaffDecline.as_view(), name="decline"),
    path("api/notifications/", NotificationList.as_view(), name="notifications"),
    path("api/notifications/<int:pk>/read/", MarkNotificationRead.as_view(), name="notification-read"),
    path("api/analytics/renewals/", RenewalFacts.as_view(), name="renewal-facts"),
    path("api/analytics/summary/", RenewalSummary.as_view(), name="renewal-summary"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger"),
]
