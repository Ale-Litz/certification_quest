"""Entidade de interação: registro individual e imutável de uma resposta.

Cada tentativa é preservada. Uma nova tentativa NUNCA sobrescreve as
anteriores — o histórico completo é a fonte da verdade para desempenho,
priorização e revisão espaçada.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class UserAnswer:
    id: Optional[int]
    user_id: int
    question_id: int
    selected_option_id: int
    is_correct: bool
    answered_at: datetime
