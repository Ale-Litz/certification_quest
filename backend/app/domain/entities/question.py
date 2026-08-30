"""Entidades de conteúdo: Pergunta e Opção de resposta."""
from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class AnswerOption:
    id: int
    question_id: int
    text: str


@dataclass(frozen=True)
class Question:
    id: int
    certification_id: int
    topic_id: int
    statement: str
    options: list[AnswerOption] = field(default_factory=list)
    correct_option_id: int = 0
    difficulty: Optional[str] = None  # "easy" | "medium" | "hard", quando disponível
    explanation: Optional[str] = None
