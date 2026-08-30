"""Serviço de revisão espaçada (variação simplificada do algoritmo SM-2).

Isolado dos demais módulos para poder evoluir livremente (ver CLAUDE.md:
"A lógica de cálculo desse intervalo deve ficar isolada em um módulo ou
serviço próprio").

Regras gerais:
- Resposta ERRADA -> zera repetições, intervalo curto (revisar logo).
- Resposta CORRETA -> aumenta repetições e o intervalo cresce
  (repetição x fator de facilidade), respeitando um teto máximo.
- O fator de facilidade se ajusta ligeiramente conforme o desempenho,
  mas nunca abaixo de um piso mínimo.
"""
from datetime import datetime, timedelta

from app.domain.entities.review import ReviewInfo

MIN_EASE_FACTOR = 1.3
MAX_INTERVAL_DAYS = 180
FIRST_INTERVAL_DAYS = 1
SECOND_INTERVAL_DAYS = 3


class SpacedRepetitionService:
    @staticmethod
    def calculate_next_review(review_info: ReviewInfo, was_correct: bool, now: datetime | None = None) -> ReviewInfo:
        now = now or datetime.utcnow()

        if not was_correct:
            new_interval = FIRST_INTERVAL_DAYS
            new_repetitions = 0
            new_ease_factor = max(MIN_EASE_FACTOR, review_info.ease_factor - 0.2)
        else:
            new_repetitions = review_info.repetitions + 1
            new_ease_factor = review_info.ease_factor + 0.1

            if new_repetitions == 1:
                new_interval = FIRST_INTERVAL_DAYS
            elif new_repetitions == 2:
                new_interval = SECOND_INTERVAL_DAYS
            else:
                new_interval = review_info.interval_days * new_ease_factor

            new_interval = min(new_interval, MAX_INTERVAL_DAYS)

        return ReviewInfo(
            user_id=review_info.user_id,
            question_id=review_info.question_id,
            repetitions=new_repetitions,
            interval_days=new_interval,
            ease_factor=new_ease_factor,
            next_review_at=now + timedelta(days=new_interval),
            last_reviewed_at=now,
        )

    @staticmethod
    def is_due_for_review(review_info: ReviewInfo, now: datetime | None = None) -> bool:
        now = now or datetime.utcnow()
        if review_info.next_review_at is None:
            return True  # nunca revisada -> elegível
        return review_info.next_review_at <= now
