from sqlalchemy.orm import Session

from app.domain.entities.user_answer import UserAnswer
from app.domain.repositories.answer_repository import AnswerRepository
from app.infrastructure.db.models import QuestionModel, UserAnswerModel


def _to_entity(model: UserAnswerModel) -> UserAnswer:
    return UserAnswer(
        id=model.id,
        user_id=model.user_id,
        question_id=model.question_id,
        selected_option_id=model.selected_option_id,
        is_correct=model.is_correct,
        answered_at=model.answered_at,
    )


class SqlAlchemyAnswerRepository(AnswerRepository):
    def __init__(self, db: Session):
        self._db = db

    def save(self, answer: UserAnswer) -> UserAnswer:
        # Sempre um novo registro (INSERT) — nunca reutiliza/atualiza um
        # UserAnswerModel existente. O histórico é apend-only.
        model = UserAnswerModel(
            user_id=answer.user_id,
            question_id=answer.question_id,
            selected_option_id=answer.selected_option_id,
            is_correct=answer.is_correct,
            answered_at=answer.answered_at,
        )
        self._db.add(model)
        self._db.commit()
        self._db.refresh(model)
        return _to_entity(model)

    def list_by_user_and_question(self, user_id: int, question_id: int) -> list[UserAnswer]:
        rows = (
            self._db.query(UserAnswerModel)
            .filter(UserAnswerModel.user_id == user_id, UserAnswerModel.question_id == question_id)
            .order_by(UserAnswerModel.answered_at)
            .all()
        )
        return [_to_entity(m) for m in rows]

    def list_by_user_and_certification(self, user_id: int, certification_id: int) -> list[UserAnswer]:
        rows = (
            self._db.query(UserAnswerModel)
            .join(QuestionModel, QuestionModel.id == UserAnswerModel.question_id)
            .filter(UserAnswerModel.user_id == user_id, QuestionModel.certification_id == certification_id)
            .order_by(UserAnswerModel.answered_at)
            .all()
        )
        return [_to_entity(m) for m in rows]

    def list_by_user(self, user_id: int) -> list[UserAnswer]:
        rows = (
            self._db.query(UserAnswerModel)
            .filter(UserAnswerModel.user_id == user_id)
            .order_by(UserAnswerModel.answered_at)
            .all()
        )
        return [_to_entity(m) for m in rows]
