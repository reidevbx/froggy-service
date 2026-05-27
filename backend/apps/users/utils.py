import datetime

import jwt
from django.conf import settings


# 原本透過已棄用的 djangorestframework-jwt 取得設定，
# 現改為自包含實作：直接使用 pyjwt + Django SECRET_KEY。
# 行為（payload 結構、過期時間、演算法）與原本一致。

JWT_ALGORITHM = settings.JWT_AUTH.get('JWT_ALGORITHM', 'HS256')


def jwt_payload_handler(user):
    return {
        'id': user.pk,
        'exp': datetime.datetime.utcnow() + settings.JWT_AUTH['JWT_EXPIRATION_DELTA'],
    }


def jwt_encode_handler(payload):
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=JWT_ALGORITHM)
    # pyjwt >= 2.0 回傳 str，< 2.0 回傳 bytes；統一回傳 str
    if isinstance(token, bytes):
        return token.decode('utf-8')
    return token
