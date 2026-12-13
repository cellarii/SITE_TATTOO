import datetime

from rest_framework import BasePermission

class TotpRequired(BasePermission):
    message="Вы не прошли двойную авторизацию"
    def has_permission(self, request, view):
        totp_timeout=request.session['totp_timeout']
        if totp_timeout<datetime.now():
            return False
        return bool(request.user and request.session.get('totp_activated', False))