from typing import Optional

from sqlalchemy.orm import Session, joinedload

from app.domain.entities.question import AnswerOption, Question
from app.domain.repositories.question_repository import QuestionRepository
from app.infrastructure.db.models import QuestionModel


def _to_entity(model: QuestionModel) -> Question:
    return Question(
        id=model.id,
        certification_id=model.certification_id,
        topic_id=model.topic_id,
        statement=model.statement,
        options=[AnswerOption(id=o.id, question_id=o.question_id, text=o.text) for o in model.options],
        correct_option_id=model.correct_option_id,
        difficulty=model.difficulty,
        explanation=model.explanation,
    )


class SqlAlchemyQuestionRepository(QuestionRepository):
    def __init__(self, db: Session):
        self._db = db

    def list_by_certification(self, certification_id: int) -> list[Question]:
        rows = (
            self._db.query(QuestionModel)
            .options(joinedload(QuestionModel.options))
            .filter(QuestionModel.certification_id == certification_id)
            .all()
        )
        return [_to_entity(m) for m in rows]

    def list_by_topic(self, topic_id: int) -> list[Question]:
        rows = (
            self._db.query(QuestionModel)
            .options(joinedload(QuestionModel.options))
            .filter(QuestionModel.topic_id == topic_id)
            .all()
        )
        return [_to_entity(m) for m in rows]

    def get_by_id(self, question_id: int) -> Optional[Question]:
        model = (
            self._db.query(QuestionModel)
            .options(joinedload(QuestionModel.options))
            .filter(QuestionModel.id == question_id)
            .first()
        )
        return _to_entity(model) if model else None
