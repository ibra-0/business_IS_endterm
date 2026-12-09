from rest_framework.permissions import BasePermission

from accounts.models import User


class IsReader(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == User.Role.READER


class IsLibrarian(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == User.Role.LIBRARIAN


class CanReadAnalytics(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in {
            User.Role.LIBRARIAN, User.Role.ADMIN, User.Role.ANALYST
        }
