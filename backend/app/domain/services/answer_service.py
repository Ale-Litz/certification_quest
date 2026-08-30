"""Serviço de registro de respostas.

Regra central: cada resposta enviada gera um NOVO registro no histórico.
Nunca sobrescreve tentativas anteriores.
"""
from datetime import datetime

from app.domain.entities.question import Question
from app.domain.entities.user_answer import UserAnswer
from app.domain.repositories.answer_repository import AnswerRepository


class AnswerService:
    def __init__(self, answer_repository: AnswerRepository):
        self._answer_repository = answer_repository

    def register_answer(self, user_id: int, question: Question, selected_option_id: int) -> UserAnswer:
        is_correct = selected_option_id == question.correct_option_id
        answer = UserAnswer(
            id=None,
            user_id=user_id,
            question_id=question.id,
            selected_option_id=selected_option_id,
            is_correct=is_correct,
            answered_at=datetime.utcnow(),
        )
        return self._answer_repository.save(answer)
