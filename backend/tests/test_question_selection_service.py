"""Testes de QuestionSelectionService: garantem que perguntas erradas /
com tema fraco / atrasadas na revisão recebem prioridade maior do que
perguntas dominadas — sem que estas últimas cheguem a prioridade zero."""
import random
from datetime import datetime, timedelta

from app.domain.entities.performance import QuestionPerformance, TopicPerformance
from app.domain.entities.question import AnswerOption, Question
from app.domain.entities.review import ReviewInfo
from app.domain.services.question_selection_service import MIN_PRIORITY, QuestionSelectionService


def _question(qid: int, topic_id: int = 10) -> Question:
    return Question(
        id=qid, certification_id=1, topic_id=topic_id, statement="...",
        options=[AnswerOption(id=1, question_id=qid, text="A")], correct_option_id=1,
    )


def test_never_answered_question_has_high_priority():
    q = _question(1)
    qp = QuestionPerformance(user_id=1, question_id=1, times_answered=0, times_correct=0, times_incorrect=0, last_answered_at=None)
    tp = TopicPerformance(user_id=1, topic_id=10, times_answered=0, times_correct=0)
    review = ReviewInfo.initial(1, 1)
    score = QuestionSelectionService.compute_priority_score(q, qp, tp, review)
    assert score > 0.5


def test_frequently_wrong_question_scores_higher_than_frequently_right():
    q = _question(1)
    tp = TopicPerformance(user_id=1, topic_id=10, times_answered=10, times_correct=5)
    review = ReviewInfo.initial(1, 1)
    now = datetime.utcnow()

    wrong_perf = QuestionPerformance(1, 1, times_answered=5, times_correct=0, times_incorrect=5, last_answered_at=now)
    right_perf = QuestionPerformance(1, 1, times_answered=5, times_correct=5, times_incorrect=0, last_answered_at=now)

    wrong_score = QuestionSelectionService.compute_priority_score(q, wrong_perf, tp, review, now)
    right_score = QuestionSelectionService.compute_priority_score(q, right_perf, tp, review, now)

    assert wrong_score > right_score


def test_mastered_question_never_reaches_zero_priority():
    q = _question(1)
    tp = TopicPerformance(user_id=1, topic_id=10, times_answered=20, times_correct=20)
    now = datetime.utcnow()
    # Revisão em dia, ainda não vencida -> prioridade reduzida, mas > 0.
    review = ReviewInfo(
        user_id=1, question_id=1, repetitions=5, interval_days=60,
        ease_factor=3.0, next_review_at=now + timedelta(days=30), last_reviewed_at=now,
    )
    qp = QuestionPerformance(1, 1, times_answered=10, times_correct=10, times_incorrect=0, last_answered_at=now)

    score = QuestionSelectionService.compute_priority_score(q, qp, tp, review, now)
    assert score >= MIN_PRIORITY
    assert score > 0


def test_low_performance_topic_increases_priority_of_all_its_questions():
    q = _question(1, topic_id=10)
    now = datetime.utcnow()
    qp = QuestionPerformance(1, 1, times_answered=3, times_correct=2, times_incorrect=1, last_answered_at=now)
    review = ReviewInfo.initial(1, 1)

    weak_topic = TopicPerformance(user_id=1, topic_id=10, times_answered=20, times_correct=4)
    strong_topic = TopicPerformance(user_id=1, topic_id=10, times_answered=20, times_correct=19)

    weak_score = QuestionSelectionService.compute_priority_score(q, qp, weak_topic, review, now)
    strong_score = QuestionSelectionService.compute_priority_score(q, qp, strong_topic, review, now)

    assert weak_score > strong_score


def test_overdue_review_increases_priority_with_days_overdue():
    q = _question(1)
    now = datetime.utcnow()
    qp = QuestionPerformance(1, 1, times_answered=3, times_correct=3, times_incorrect=0, last_answered_at=now)
    tp = TopicPerformance(user_id=1, topic_id=10, times_answered=10, times_correct=10)

    slightly_overdue = ReviewInfo(1, 1, repetitions=2, interval_days=5, ease_factor=2.5,
                                   next_review_at=now - timedelta(days=1), last_reviewed_at=now - timedelta(days=6))
    very_overdue = ReviewInfo(1, 1, repetitions=2, interval_days=5, ease_factor=2.5,
                               next_review_at=now - timedelta(days=20), last_reviewed_at=now - timedelta(days=25))

    score_slight = QuestionSelectionService.compute_priority_score(q, qp, tp, slightly_overdue, now)
    score_very = QuestionSelectionService.compute_priority_score(q, qp, tp, very_overdue, now)

    assert score_very > score_slight


def test_select_questions_covers_multiple_topics():
    questions = [_question(i, topic_id=10) for i in range(1, 6)] + [_question(i, topic_id=20) for i in range(6, 11)]
    performances = {}
    topic_performances = {
        10: TopicPerformance(1, 10, times_answered=10, times_correct=2),  # tema fraco
        20: TopicPerformance(1, 20, times_answered=10, times_correct=9),  # tema forte
    }
    review_infos = {}

    selected = QuestionSelectionService.select_questions(
        candidates=questions,
        performances=performances,
        topic_performances=topic_performances,
        review_infos=review_infos,
        count=6,
        rng=random.Random(42),
    )

    selected_topics = {q.topic_id for q in selected}
    assert len(selected) == 6
    # Ambos os temas devem aparecer, mesmo o tema forte, mesmo que em menor
    # proporção que o tema fraco.
    assert selected_topics == {10, 20}
