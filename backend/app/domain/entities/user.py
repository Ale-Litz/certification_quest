"""Entidades de interação: Usuário e suas certificações selecionadas."""
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class User:
    id: int
    email: str
    name: str
    hashed_password: str


@dataclass(frozen=True)
class UserCertification:
    """Relaciona um usuário a uma certificação que ele está estudando."""
    user_id: int
    certification_id: int
    selected_at: datetime
