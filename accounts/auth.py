import jwt
from django.conf import settings
from datetime import timedelta
from django.utils import timezone
from .models import User
from ninja.security import HttpBearer


def create_access_token(user):
    payload = {
        "user_id": user.id,
        "type": "access",
        "exp": timezone.now() + timedelta(minutes=120),
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm="HS256"
    )


def create_refresh_token(user):
    payload = {
        "user_id": user.id,
        "type": "refresh",
        "exp": timezone.now() + timedelta(days=7),
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm="HS256"
    )

def decode_access_token(token):
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=["HS256"]
    )

    if payload.get("type") != "access":
        raise Exception("Invalid access token")

    return payload

def decode_refresh_token(token):
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=["HS256"]
    )

    if payload.get("type") != "refresh":
        raise Exception("Invalid refresh token")

    return payload

class JWTAuth(HttpBearer):

    def authenticate(self, request, token):

        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=["HS256"]
            )

            if payload.get("type") != "access":
                return None

            user_id = payload.get("user_id")

            user = User.objects.get(id=user_id)

            return user

        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, User.DoesNotExist):
            return None