"""Testes de PerformanceService, cobrindo os cenários citados no CLAUDE.md."""
from app.domain.services.performance_service import PerformanceService
from tests.conftest import make_answer


def test_question_never_answered_has_zero_performance():
    perf = PerformanceService.question_performance(user_id=1, question_id=1, history=[])
    assert perf.times_answered == 0
    assert perf.accuracy == 0.0
    assert perf.last_answered_at is None


def test_question_answered_correctly_once():
    history = [make_answer(question_id=1, user_id=1, is_correct=True, days_ago=1)]
    perf = PerformanceService.question_performance(user_id=1, question_id=1, history=history)
    assert perf.times_answered == 1
    assert perf.times_correct == 1
    assert perf.accuracy == 1.0


def test_question_answered_incorrectly_frequently():
    history = [
        make_answer(1, 1, is_correct=False, days_ago=10),
        make_answer(1, 1, is_correct=False, days_ago=5),
        make_answer(1, 1, is_correct=False, days_ago=1),
    ]
    perf = PerformanceService.question_performance(user_id=1, question_id=1, history=history)
    assert perf.times_incorrect == 3
    assert perf.accuracy == 0.0


def test_question_answered_correctly_multiple_times():
    history = [make_answer(1, 1, is_correct=True, days_ago=d) for d in (10, 5, 1)]
    perf = PerformanceService.question_performance(user_id=1, question_id=1, history=history)
    assert perf.times_correct == 3
    assert perf.accuracy == 1.0


def test_history_from_other_users_is_ignored():
    history = [make_answer(1, user_id=999, is_correct=True, days_ago=1)]
    perf = PerformanceService.question_performance(user_id=1, question_id=1, history=history)
    assert perf.times_answered == 0


def test_topic_performance_aggregates_multiple_questions(sample_question):
    other_question = sample_question.__class__(
        id=2, certification_id=100, topic_id=10, statement="...", options=[], correct_option_id=1
    )
    history = [
        make_answer(sample_question.id, 1, is_correct=True, days_ago=1),
        make_answer(other_question.id, 1, is_correct=False, days_ago=1),
    ]
    perf = PerformanceService.topic_performance(
        user_id=1, topic_id=10, topic_questions=[sample_question, other_question], history=history
    )
    assert perf.times_answered == 2
    assert perf.times_correct == 1
    assert perf.accuracy == 0.5
