from rest_framework import authentication, exceptions
from django.utils import timezone
from .models import Token


class CustomTokenAuthentication(authentication.BaseAuthentication):
    """Кастомная аутентификация по токену"""

    keyword = 'Bearer'

    def authenticate(self, request):
        auth_header = authentication.get_authorization_header(request).decode('utf-8')

        if not auth_header:
            return None

        auth_parts = auth_header.split()

        if len(auth_parts) != 2 or auth_parts[0] != self.keyword:
            return None

        token_key = auth_parts[1]

        try:
            token = Token.objects.select_related('user').get(key=token_key)
        except Token.DoesNotExist:
            raise exceptions.AuthenticationFailed('Неверный токен')

        if token.is_expired():
            token.delete()
            raise exceptions.AuthenticationFailed('Токен истек')

        if not token.user.is_active:
            raise exceptions.AuthenticationFailed('Пользователь неактивен')

        token.save()

        return (token.user, token)