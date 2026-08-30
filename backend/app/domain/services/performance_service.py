"""Serviço de cálculo de desempenho.

Todo desempenho é DERIVADO do histórico de respostas (UserAnswer) — nunca
armazenado separadamente, para não duplicar informação e para nunca ficar
desatualizado em relação ao histórico real.
"""
from app.domain.entities.performance import (
    CertificationPerformance,
    QuestionPerformance,
    TopicPerformance,
)
from app.domain.entities.question import Question
from app.domain.entities.user_answer import UserAnswer


class PerformanceService:
    @staticmethod
    def question_performance(user_id: int, question_id: int, history: list[UserAnswer]) -> QuestionPerformance:
        relevant = [a for a in history if a.question_id == question_id and a.user_id == user_id]
        relevant.sort(key=lambda a: a.answered_at)
        times_correct = sum(1 for a in relevant if a.is_correct)
        times_incorrect = len(relevant) - times_correct
        last_answered_at = relevant[-1].answered_at if relevant else None
        return QuestionPerformance(
            user_id=user_id,
            question_id=question_id,
            times_answered=len(relevant),
            times_correct=times_correct,
            times_incorrect=times_incorrect,
            last_answered_at=last_answered_at,
        )

    @staticmethod
    def topic_performance(
        user_id: int, topic_id: int, topic_questions: list[Question], history: list[UserAnswer]
    ) -> TopicPerformance:
        question_ids = {q.id for q in topic_questions}
        relevant = [a for a in history if a.user_id == user_id and a.question_id in question_ids]
        times_correct = sum(1 for a in relevant if a.is_correct)
        return TopicPerformance(
            user_id=user_id,
            topic_id=topic_id,
            times_answered=len(relevant),
            times_correct=times_correct,
        )

    @classmethod
    def certification_performance(
        cls,
        user_id: int,
        certification_id: int,
        questions_by_topic: dict[int, list[Question]],
        history: list[UserAnswer],
    ) -> CertificationPerformance:
        topic_performances = [
            cls.topic_performance(user_id, topic_id, questions, history)
            for topic_id, questions in questions_by_topic.items()
        ]
        return CertificationPerformance(
            user_id=user_id,
            certification_id=certification_id,
            topic_performances=topic_performances,
        )
