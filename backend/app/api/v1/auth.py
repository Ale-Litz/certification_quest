"""Endpoints de cadastro e login."""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr

from app.api.deps import DbSession
from app.core.security import create_access_token, hash_password, verify_password
from app.domain.entities.user import User
from app.infrastructure.db.repositories.sqlalchemy_user_repository import SqlAlchemyUserRepository

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: EmailStr
    name: str
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: DbSession):
    repo = SqlAlchemyUserRepository(db)
    if repo.get_by_email(payload.email):
        raise HTTPException(status_code=400, detail="E-mail já cadastrado")

    user = repo.create(
        User(id=0, email=payload.email, name=payload.name, hashed_password=hash_password(payload.password))
    )
    return TokenResponse(access_token=create_access_token(user.email))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: DbSession):
    repo = SqlAlchemyUserRepository(db)
    user = repo.get_by_email(payload.email)
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="E-mail ou senha inválidos")
    return TokenResponse(access_token=create_access_token(user.email))
