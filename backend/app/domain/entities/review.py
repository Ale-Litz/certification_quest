"""Objeto de valor: informação de revisão espaçada por (usuário, pergunta).

O algoritmo é uma variação simplificada do SM-2. A lógica de cálculo fica
isolada em `domain/services/spaced_repetition_service.py`, para poder
evoluir sem alterar o restante da aplicação.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class ReviewInfo:
    user_id: int
    question_id: int
    repetitions: int          # quantas revisões corretas seguidas
    interval_days: float      # intervalo atual até a próxima revisão
    ease_factor: float        # fator de facilidade (estilo SM-2), min ~1.3
    next_review_at: Optional[datetime]
    last_reviewed_at: Optional[datetime]

    @staticmethod
    def initial(user_id: int, question_id: int) -> "ReviewInfo":
        return ReviewInfo(
            user_id=user_id,
            question_id=question_id,
            repetitions=0,
            interval_days=0.0,
            ease_factor=2.5,
            next_review_at=None,
            last_reviewed_at=None,
        )
