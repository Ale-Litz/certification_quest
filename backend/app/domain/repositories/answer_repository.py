"""Interface de repositório para o histórico de respostas do usuário.

Ponto crítico: `save` deve sempre INSERIR um novo registro, nunca
atualizar/sobrescrever um existente. O histórico é imutável e cumulativo.
"""
from abc import ABC, abstractmethod

from app.domain.entities.user_answer import UserAnswer


class AnswerRepository(ABC):
    @abstractmethod
    def save(self, answer: UserAnswer) -> UserAnswer:
        """Persiste uma NOVA tentativa. Nunca sobrescreve tentativas anteriores."""
        ...

    @abstractmethod
    def list_by_user_and_question(self, user_id: int, question_id: int) -> list[UserAnswer]: ...

    @abstractmethod
    def list_by_user_and_certification(self, user_id: int, certification_id: int) -> list[UserAnswer]: ...

    @abstractmethod
    def list_by_user(self, user_id: int) -> list[UserAnswer]: ...
