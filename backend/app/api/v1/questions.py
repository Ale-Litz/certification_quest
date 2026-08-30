"""Endpoint de registro de respostas."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.api.deps import CurrentUser, DbSession
from app.domain.services.answer_service import AnswerService
from app.domain.services.spaced_repetition_service import SpacedRepetitionService
from app.infrastructure.db.repositories.sqlalchemy_answer_repository import SqlAlchemyAnswerRepository
from app.infrastructure.db.repositories.sqlalchemy_question_repository import SqlAlchemyQuestionRepository
from app.infrastructure.db.repositories.sqlalchemy_review_repository import SqlAlchemyReviewRepository

router = APIRouter(prefix="/questions", tags=["questions"])


class SubmitAnswerRequest(BaseModel):
    question_id: int
    selected_option_id: int


@router.post("/answer")
def submit_answer(payload: SubmitAnswerRequest, current_user: CurrentUser, db: DbSession):
    question = SqlAlchemyQuestionRepository(db).get_by_id(payload.question_id)
    if question is None:
        raise HTTPException(status_code=404, detail="Pergunta não encontrada")

    answer_service = AnswerService(SqlAlchemyAnswerRepository(db))
    answer = answer_service.register_answer(current_user.id, question, payload.selected_option_id)

    # Atualiza o estado de revisão espaçada com base no resultado.
    review_repo = SqlAlchemyReviewRepository(db)
    current_review = review_repo.get(current_user.id, question.id)
    updated_review = SpacedRepetitionService.calculate_next_review(current_review, answer.is_correct)
    review_repo.upsert(updated_review)

    return {
        "is_correct": answer.is_correct,
        "correct_option_id": question.correct_option_id,
        "explanation": question.explanation,
        "next_review_at": updated_review.next_review_at,
    }
