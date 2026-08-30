"""Testes de SessionGeneratorService (orquestração ponta a ponta)."""
import random
from datetime import datetime, timedelta

from app.domain.entities.question import AnswerOption, Question
from app.domain.services.session_generator_service import SessionGeneratorService
from tests.conftest import make_answer


def _question(qid: int, topic_id: int) -> Question:
    return Question(
        id=qid, certification_id=1, topic_id=topic_id, statement="...",
        options=[AnswerOption(id=1, question_id=qid, text="A"), AnswerOption(id=2, question_id=qid, text="B")],
        correct_option_id=1,
    )


def test_generate_session_returns_requested_size_when_enough_questions():
    questions = [_question(i, topic_id=10 if i % 2 == 0 else 20) for i in range(1, 21)]
    session = SessionGeneratorService.generate_session(
        user_id=1, certification_id=1, available_questions=questions,
        history=[], review_infos={}, size=10, rng=random.Random(1),
    )
    assert len(session.question_ids) == 10
    assert session.user_id == 1
    assert session.certification_id == 1


def test_generate_session_caps_at_available_questions():
    questions = [_question(i, topic_id=10) for i in range(1, 4)]
    session = SessionGeneratorService.generate_session(
        user_id=1, certification_id=1, available_questions=questions,
        history=[], review_infos={}, size=20, rng=random.Random(1),
    )
    assert len(session.question_ids) == 3


def test_generate_session_prioritizes_weak_topic_questions():
    """Um tema com muitos erros deve aparecer proporcionalmente mais na
    sessão do que um tema totalmente dominado."""
    weak_topic_questions = [_question(i, topic_id=10) for i in range(1, 11)]
    strong_topic_questions = [_question(i, topic_id=20) for i in range(11, 21)]
    questions = weak_topic_questions + strong_topic_questions

    history = []
    for q in weak_topic_questions:
        history += [make_answer(q.id, 1, is_correct=False, days_ago=1)]
    for q in strong_topic_questions:
        history += [make_answer(q.id, 1, is_correct=True, days_ago=1) for _ in range(3)]

    session = SessionGeneratorService.generate_session(
        user_id=1, certification_id=1, available_questions=questions,
        history=history, review_infos={}, size=10, rng=random.Random(7),
    )

    selected_topics = [10 if qid <= 10 else 20 for qid in session.question_ids]
    weak_count = selected_topics.count(10)
    strong_count = selected_topics.count(20)
    assert weak_count > strong_count
