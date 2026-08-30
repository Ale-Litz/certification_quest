"""Entidade de interação: Sessão de estudo gerada para um usuário."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class StudySession:
    id: Optional[int]
    user_id: int
    certification_id: int
    question_ids: list[int] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
