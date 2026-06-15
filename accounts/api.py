from ninja import Router
from .schema import RegisterInSchema, RegisterOutSchema, LoginInSchema, LoginOutSchema, RefreshInSchema, RefreshOutSchema, PasswordInSchema, ProfileInSchema
from django.contrib.auth import authenticate
from .auth import create_access_token, create_refresh_token, decode_refresh_token, JWTAuth
from .models import User
from ninja.errors import HttpError
from ninja import File, UploadedFile
from django.shortcuts import get_object_or_404

router = Router()

@router.post('/register', response=RegisterOutSchema)
def register(request, payload: RegisterInSchema, profile_picture: UploadedFile = File(None)):
    if User.objects.filter(username=payload.username).exists():
        raise HttpError(400, "Username already exists")

    if User.objects.filter(email=payload.email).exists():
        raise HttpError(400, "Email already exists")
    
    user = User.objects.create_user(
        username = payload.username,
        password = payload.password,
        email = payload.email,
        first_name = payload.first_name,
        middle_name = payload.middle_name,
        last_name = payload.last_name,
        date_of_birth = payload.date_of_birth
    )

    if profile_picture:
        user.profile_picture = profile_picture
    user.save()
    
    return user

@router.post('/login', response=LoginOutSchema)
def login(request, payload: LoginInSchema):
    user = authenticate(
        request,
        username = payload.username,
        password = payload.password
    )

    if not user:
        raise HttpError(401, "Invalid username or password")
    
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)

    return {
    "access_token": access_token,
    "refresh_token": refresh_token,
    "userInfo": user
    }

@router.post('/refresh', response=RefreshOutSchema)
def refresh(request, payload: RefreshInSchema):
    token_payload = decode_refresh_token(payload.refresh_token)
    user = get_object_or_404(User, id=token_payload["user_id"])
    access_token = create_access_token(user)

    return {
    "access_token": access_token,
    }

@router.post('/change-password', response=str, auth=JWTAuth())
def change_password(request, payload: PasswordInSchema):
    user = request.auth

    if not user.check_password(payload.current_password):
        raise HttpError(400, "Current Password does not match")
    
    if payload.current_password == payload.new_password:
        raise HttpError(400, "New Password cannot be same as that of current password")

    user.set_password(payload.new_password)
    user.save()

    return "Password Changed Successfully"

@router.get('/profile', response=RegisterOutSchema, auth=JWTAuth())
def get_profile(request):
    user = request.auth
    return user

@router.put('/profile', response=RegisterOutSchema, auth=JWTAuth())
def update_profile(request, payload: ProfileInSchema, profile_picture: UploadedFile = File(None)):
    user = request.auth

    user.first_name = payload.first_name
    user.middle_name = payload.middle_name
    user.last_name = payload.last_name
    user.date_of_birth = payload.date_of_birth

    if profile_picture:
        user.profile_picture = profile_picture

    user.save()

    return user