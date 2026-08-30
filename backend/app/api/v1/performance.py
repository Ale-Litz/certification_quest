"""Endpoint de consulta de desempenho por certificação/tema."""
from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.domain.services.performance_service import PerformanceService
from app.infrastructure.db.repositories.sqlalchemy_answer_repository import SqlAlchemyAnswerRepository
from app.infrastructure.db.repositories.sqlalchemy_certification_repository import (
    SqlAlchemyCertificationRepository,
)
from app.infrastructure.db.repositories.sqlalchemy_question_repository import SqlAlchemyQuestionRepository

router = APIRouter(prefix="/performance", tags=["performance"])


@router.get("/{certification_id}")
def get_performance(certification_id: int, current_user: CurrentUser, db: DbSession):
    cert_repo = SqlAlchemyCertificationRepository(db)
    question_repo = SqlAlchemyQuestionRepository(db)
    answer_repo = SqlAlchemyAnswerRepository(db)

    topics = cert_repo.list_topics(certification_id)
    questions_by_topic = {t.id: question_repo.list_by_topic(t.id) for t in topics}
    history = answer_repo.list_by_user_and_certification(current_user.id, certification_id)

    performance = PerformanceService.certification_performance(
        user_id=current_user.id,
        certification_id=certification_id,
        questions_by_topic=questions_by_topic,
        history=history,
    )
    return performance
