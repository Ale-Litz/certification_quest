"""Serviço de geração de sessão de estudo.

Orquestra: performance por pergunta/tema, informações de revisão e o
QuestionSelectionService, para montar uma StudySession personalizada.
Não depende de camada de interface nem de persistência diretamente —
recebe tudo já carregado (perguntas disponíveis, histórico, infos de
revisão) e apenas devolve a entidade StudySession.
"""
import random
from datetime import datetime

from app.domain.entities.question import Question
from app.domain.entities.review import ReviewInfo
from app.domain.entities.study_session import StudySession
from app.domain.entities.user_answer import UserAnswer
from app.domain.services.performance_service import PerformanceService
from app.domain.services.question_selection_service import QuestionSelectionService

DEFAULT_SESSION_SIZE = 20


class SessionGeneratorService:
    @staticmethod
    def generate_session(
        user_id: int,
        certification_id: int,
        available_questions: list[Question],
        history: list[UserAnswer],
        review_infos: dict[int, ReviewInfo],
        size: int = DEFAULT_SESSION_SIZE,
        now: datetime | None = None,
        rng: random.Random | None = None,
    ) -> StudySession:
        now = now or datetime.utcnow()

        # Agrupa perguntas por tema para calcular desempenho por tema.
        questions_by_topic: dict[int, list[Question]] = {}
        for q in available_questions:
            questions_by_topic.setdefault(q.topic_id, []).append(q)

        performances = {
            q.id: PerformanceService.question_performance(user_id, q.id, history)
            for q in available_questions
        }
        topic_performances = {
            topic_id: PerformanceService.topic_performance(user_id, topic_id, questions, history)
            for topic_id, questions in questions_by_topic.items()
        }

        selected = QuestionSelectionService.select_questions(
            candidates=available_questions,
            performances=performances,
            topic_performances=topic_performances,
            review_infos=review_infos,
            count=min(size, len(available_questions)),
            now=now,
            rng=rng,
        )

        return StudySession(
            id=None,
            user_id=user_id,
            certification_id=certification_id,
            question_ids=[q.id for q in selected],
            created_at=now,
        )
