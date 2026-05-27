import jwt

from django.conf import settings
from django.utils.translation import ugettext as _

from rest_framework import exceptions
from rest_framework.authentication import BaseAuthentication, get_authorization_header

from apps.users.models import User


# 原本繼承已棄用的 djangorestframework-jwt 的 JSONWebTokenAuthentication，
# 現改為自包含實作：自行解析 Authorization header（前綴 JWT，與原預設一致）
# 並以 pyjwt + Django SECRET_KEY 解碼，與 apps/users/utils.py 的編碼相對應。

JWT_ALGORITHM = settings.JWT_AUTH.get('JWT_ALGORITHM', 'HS256')
JWT_AUTH_HEADER_PREFIX = settings.JWT_AUTH.get('JWT_AUTH_HEADER_PREFIX', 'JWT')


class AccountKitUserAuthentication(BaseAuthentication):
    www_authenticate_realm = 'api'

    def get_jwt_value(self, request):
        """從 Authorization header 取出 JWT，格式為 "<prefix> <token>"。"""
        auth = get_authorization_header(request).split()
        prefix = JWT_AUTH_HEADER_PREFIX.lower().encode()

        if not auth or auth[0].lower() != prefix:
            return None

        if len(auth) == 1:
            raise exceptions.AuthenticationFailed(_('Invalid Authorization header. No credentials provided.'))
        elif len(auth) > 2:
            raise exceptions.AuthenticationFailed(
                _('Invalid Authorization header. Credentials string should not contain spaces.'))

        return auth[1]

    def authenticate(self, request):
        jwt_value = self.get_jwt_value(request)
        if jwt_value is None:
            return None

        try:
            payload = jwt.decode(jwt_value, settings.SECRET_KEY, algorithms=[JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed(_('Signature has expired.'))
        except jwt.DecodeError:
            raise exceptions.AuthenticationFailed(_('Error decoding signature.'))
        except jwt.InvalidTokenError:
            raise exceptions.AuthenticationFailed()

        user = self.authenticate_credentials(payload)

        return user, jwt_value

    def authenticate_header(self, request):
        return '{0} realm="{1}"'.format(JWT_AUTH_HEADER_PREFIX, self.www_authenticate_realm)

    def authenticate_credentials(self, payload):
        user_id = payload.get('id')

        if not user_id:
            msg = _('Invalid payload.')
            raise exceptions.AuthenticationFailed(msg)

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            msg = _('Invalid signature.')
            raise exceptions.AuthenticationFailed(msg)

        return user
