"""Interface de repositório para Pergunta."""
from abc import ABC, abstractmethod
from typing import Optional

from app.domain.entities.question import Question


class QuestionRepository(ABC):
    @abstractmethod
    def list_by_certification(self, certification_id: int) -> list[Question]: ...

    @abstractmethod
    def list_by_topic(self, topic_id: int) -> list[Question]: ...

    @abstractmethod
    def get_by_id(self, question_id: int) -> Optional[Question]: ...
