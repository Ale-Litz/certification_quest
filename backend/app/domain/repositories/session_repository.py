"""Interface de repositório para Sessão de estudo."""
from abc import ABC, abstractmethod

from app.domain.entities.study_session import StudySession


class StudySessionRepository(ABC):
    @abstractmethod
    def save(self, session: StudySession) -> StudySession: ...

    @abstractmethod
    def list_by_user(self, user_id: int) -> list[StudySession]: ...
