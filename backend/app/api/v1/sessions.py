"""Endpoint de geração de sessão de estudo personalizada."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.api.deps import CurrentUser, DbSession
from app.domain.services.session_generator_service import SessionGeneratorService
from app.infrastructure.db.repositories.sqlalchemy_answer_repository import SqlAlchemyAnswerRepository
from app.infrastructure.db.repositories.sqlalchemy_question_repository import SqlAlchemyQuestionRepository
from app.infrastructure.db.repositories.sqlalchemy_review_repository import SqlAlchemyReviewRepository
from app.infrastructure.db.repositories.sqlalchemy_session_repository import SqlAlchemyStudySessionRepository

router = APIRouter(prefix="/sessions", tags=["sessions"])


class GenerateSessionRequest(BaseModel):
    certification_id: int
    size: int = 20


@router.post("/generate")
def generate_session(payload: GenerateSessionRequest, current_user: CurrentUser, db: DbSession):
    questions = SqlAlchemyQuestionRepository(db).list_by_certification(payload.certification_id)
    if not questions:
        raise HTTPException(status_code=404, detail="Nenhuma pergunta disponível para esta certificação")

    history = SqlAlchemyAnswerRepository(db).list_by_user_and_certification(current_user.id, payload.certification_id)
    review_infos = SqlAlchemyReviewRepository(db).list_by_user(current_user.id)

    session = SessionGeneratorService.generate_session(
        user_id=current_user.id,
        certification_id=payload.certification_id,
        available_questions=questions,
        history=history,
        review_infos=review_infos,
        size=payload.size,
    )

    saved_session = SqlAlchemyStudySessionRepository(db).save(session)

    questions_by_id = {q.id: q for q in questions}
    return {
        "session_id": saved_session.id,
        "questions": [questions_by_id[qid] for qid in saved_session.question_ids],
    }
