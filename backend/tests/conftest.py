"""Fixtures compartilhadas entre os testes de domínio."""
from datetime import datetime, timedelta

import pytest

from app.domain.entities.question import AnswerOption, Question
from app.domain.entities.user_answer import UserAnswer


@pytest.fixture
def sample_question() -> Question:
    return Question(
        id=1,
        certification_id=100,
        topic_id=10,
        statement="Qual serviço fornece armazenamento de objetos?",
        options=[
            AnswerOption(id=1, question_id=1, text="S3"),
            AnswerOption(id=2, question_id=1, text="EC2"),
            AnswerOption(id=3, question_id=1, text="RDS"),
        ],
        correct_option_id=1,
    )


def make_answer(question_id: int, user_id: int, is_correct: bool, days_ago: float) -> UserAnswer:
    return UserAnswer(
        id=None,
        user_id=user_id,
        question_id=question_id,
        selected_option_id=1 if is_correct else 2,
        is_correct=is_correct,
        answered_at=datetime.utcnow() - timedelta(days=days_ago),
    )
