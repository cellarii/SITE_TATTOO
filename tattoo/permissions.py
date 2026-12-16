import datetime
from rest_framework.permissions import BasePermission, SAFE_METHODS
import time
from tattoo.models import Profile

class TotpRequired(BasePermission):
    message = "2FA не пройдена"

    def has_permission(self, request, view):
        if request.user and request.user.is_superuser:
            return True

        if not request.user or not request.user.is_authenticated:
            return False

        timeout = request.session.get('totp_timeout', 0)

        return (
            request.session.get('totp_activated', False)
            and int(time.time()) < timeout
        )

class IsSuperuserOrReadOnly(BasePermission):
    message = "Работать с услугами может только админ"

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_superuser
        )

class IsClientCreateOrReadOnly(BasePermission):
    message = "Оставлять отзывы могут только клиенты"

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        user = request.user
        if not user.is_authenticated:
            return False
        if user.is_superuser:
            return True

        return request.method == 'POST' and user.profile.role == Profile.Role.client
