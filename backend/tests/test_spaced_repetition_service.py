"""Testes de SpacedRepetitionService."""
from datetime import datetime, timedelta

from app.domain.entities.review import ReviewInfo
from app.domain.services.spaced_repetition_service import SpacedRepetitionService


def test_never_reviewed_is_due():
    review = ReviewInfo.initial(user_id=1, question_id=1)
    assert SpacedRepetitionService.is_due_for_review(review) is True


def test_incorrect_answer_resets_repetitions_and_shortens_interval():
    review = ReviewInfo(
        user_id=1, question_id=1, repetitions=5, interval_days=30,
        ease_factor=2.8, next_review_at=None, last_reviewed_at=None,
    )
    updated = SpacedRepetitionService.calculate_next_review(review, was_correct=False)
    assert updated.repetitions == 0
    assert updated.interval_days == 1
    assert updated.ease_factor < review.ease_factor


def test_correct_answer_increases_interval_progressively():
    review = ReviewInfo.initial(user_id=1, question_id=1)

    first = SpacedRepetitionService.calculate_next_review(review, was_correct=True)
    second = SpacedRepetitionService.calculate_next_review(first, was_correct=True)
    third = SpacedRepetitionService.calculate_next_review(second, was_correct=True)

    assert first.interval_days == 1
    assert second.interval_days == 3
    assert third.interval_days > second.interval_days


def test_interval_never_exceeds_max():
    review = ReviewInfo(
        user_id=1, question_id=1, repetitions=10, interval_days=170,
        ease_factor=3.0, next_review_at=None, last_reviewed_at=None,
    )
    updated = SpacedRepetitionService.calculate_next_review(review, was_correct=True)
    assert updated.interval_days <= 180


def test_is_due_for_review_respects_next_review_at():
    now = datetime.utcnow()
    review = ReviewInfo(
        user_id=1, question_id=1, repetitions=2, interval_days=5,
        ease_factor=2.5, next_review_at=now + timedelta(days=2), last_reviewed_at=now,
    )
    assert SpacedRepetitionService.is_due_for_review(review, now=now) is False
    assert SpacedRepetitionService.is_due_for_review(review, now=now + timedelta(days=3)) is True
