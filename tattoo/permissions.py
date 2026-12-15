import datetime

from rest_framework.permissions import BasePermission

class TotpRequired(BasePermission):
    message="Вы не прошли двойную авторизацию"
    def has_permission(self, request, view):
        totp_timeout=request.session['totp_timeout']
        if totp_timeout<datetime.datetime.now():
            return False
        return bool(request.user and request.session.get('totp_activated', False))