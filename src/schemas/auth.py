from pydantic import BaseModel, EmailStr, Field


class AuthBase(BaseModel):
    email: EmailStr = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=100)


class LoginRequest(AuthBase):
    pass


class RegisterRequest(AuthBase):
    username: str = Field(min_length=1, max_length=100)


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str


class RefreshTokenResponse(BaseModel):
    access_token: str
    refresh_token: str
