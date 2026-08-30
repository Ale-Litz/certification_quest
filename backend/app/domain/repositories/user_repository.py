"""Interface de repositório para Usuário e suas certificações selecionadas."""
from abc import ABC, abstractmethod
from typing import Optional

from app.domain.entities.user import User, UserCertification


class UserRepository(ABC):
    @abstractmethod
    def get_by_id(self, user_id: int) -> Optional[User]: ...

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]: ...

    @abstractmethod
    def create(self, user: User) -> User: ...

    @abstractmethod
    def add_certification(self, user_certification: UserCertification) -> UserCertification:
        """Associa uma certificação ao usuário. Não remove histórico de desempenho
        associado caso a certificação seja removida depois (ver CLAUDE.md)."""
        ...

    @abstractmethod
    def list_certifications(self, user_id: int) -> list[UserCertification]: ...
