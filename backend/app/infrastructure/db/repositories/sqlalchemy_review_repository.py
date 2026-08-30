"""Repositório para o estado corrente de revisão espaçada.

Não faz parte das interfaces de domínio "puras" porque `ReviewInfo` é um
estado mutável de controle (diferente do histórico de respostas, que é
imutável). Ainda assim fica na camada de infraestrutura, isolado do
serviço de domínio que calcula os novos valores.
"""
from app.domain.entities.review import ReviewInfo
from app.infrastructure.db.models import ReviewInfoModel


def _to_entity(model: ReviewInfoModel) -> ReviewInfo:
    return ReviewInfo(
        user_id=model.user_id,
        question_id=model.question_id,
        repetitions=model.repetitions,
        interval_days=model.interval_days,
        ease_factor=model.ease_factor,
        next_review_at=model.next_review_at,
        last_reviewed_at=model.last_reviewed_at,
    )


class SqlAlchemyReviewRepository:
    def __init__(self, db):
        self._db = db

    def get(self, user_id: int, question_id: int) -> ReviewInfo:
        model = (
            self._db.query(ReviewInfoModel)
            .filter(ReviewInfoModel.user_id == user_id, ReviewInfoModel.question_id == question_id)
            .first()
        )
        return _to_entity(model) if model else ReviewInfo.initial(user_id, question_id)

    def list_by_user(self, user_id: int) -> dict[int, ReviewInfo]:
        rows = self._db.query(ReviewInfoModel).filter(ReviewInfoModel.user_id == user_id).all()
        return {m.question_id: _to_entity(m) for m in rows}

    def upsert(self, review_info: ReviewInfo) -> ReviewInfo:
        model = (
            self._db.query(ReviewInfoModel)
            .filter(
                ReviewInfoModel.user_id == review_info.user_id,
                ReviewInfoModel.question_id == review_info.question_id,
            )
            .first()
        )
        if model is None:
            model = ReviewInfoModel(user_id=review_info.user_id, question_id=review_info.question_id)
            self._db.add(model)

        model.repetitions = review_info.repetitions
        model.interval_days = review_info.interval_days
        model.ease_factor = review_info.ease_factor
        model.next_review_at = review_info.next_review_at
        model.last_reviewed_at = review_info.last_reviewed_at

        self._db.commit()
        self._db.refresh(model)
        return _to_entity(model)
