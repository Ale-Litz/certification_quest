"""Objetos de valor de desempenho.

Não são persistidos diretamente — são SEMPRE calculados a partir do
histórico de respostas (UserAnswer), para evitar duplicar dados que já
existem no histórico (ver CLAUDE.md: "Estrutura de dados").
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class QuestionPerformance:
    user_id: int
    question_id: int
    times_answered: int
    times_correct: int
    times_incorrect: int
    last_answered_at: Optional[datetime]

    @property
    def accuracy(self) -> float:
        if self.times_answered == 0:
            return 0.0
        return self.times_correct / self.times_answered


@dataclass(frozen=True)
class TopicPerformance:
    user_id: int
    topic_id: int
    times_answered: int
    times_correct: int

    @property
    def accuracy(self) -> float:
        if self.times_answered == 0:
            return 0.0
        return self.times_correct / self.times_answered


@dataclass(frozen=True)
class CertificationPerformance:
    user_id: int
    certification_id: int
    topic_performances: list[TopicPerformance]

    @property
    def overall_accuracy(self) -> float:
        total_answered = sum(t.times_answered for t in self.topic_performances)
        total_correct = sum(t.times_correct for t in self.topic_performances)
        if total_answered == 0:
            return 0.0
        return total_correct / total_answered
