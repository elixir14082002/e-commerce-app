from ninja import Schema
from pydantic import EmailStr
from datetime import date

class RegisterInSchema(Schema):
    username: str
    password: str
    email: EmailStr
    first_name: str
    middle_name: str | None = None
    last_name: str
    date_of_birth: date

class RegisterOutSchema(Schema):
    id: int
    username: str
    email: EmailStr
    first_name: str
    middle_name: str | None = None
    last_name: str
    date_of_birth: date | None = None
    profile_picture: str | None = None

class LoginInSchema(Schema):
    username: str
    password: str

class LoginOutSchema(Schema):
    access_token: str
    refresh_token: str
    userInfo: RegisterOutSchema

class RefreshInSchema(Schema):
    refresh_token: str

class RefreshOutSchema(Schema):
    access_token: str

class PasswordInSchema(Schema):
    current_password: str
    new_password: str

class ProfileInSchema(Schema):
    first_name: str
    middle_name: str | None = None
    last_name: str
    date_of_birth: date

