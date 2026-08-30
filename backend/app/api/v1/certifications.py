"""Endpoints de seleção de certificação pelo usuário."""
from datetime import datetime

from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.domain.entities.user import UserCertification
from app.infrastructure.db.repositories.sqlalchemy_certification_repository import (
    SqlAlchemyCertificationRepository,
)
from app.infrastructure.db.repositories.sqlalchemy_user_repository import SqlAlchemyUserRepository

router = APIRouter(prefix="/certifications", tags=["certifications"])


@router.post("/{certification_id}/select")
def select_certification(certification_id: int, current_user: CurrentUser, db: DbSession):
    repo = SqlAlchemyUserRepository(db)
    return repo.add_certification(
        UserCertification(user_id=current_user.id, certification_id=certification_id, selected_at=datetime.utcnow())
    )


@router.get("/me")
def my_certifications(current_user: CurrentUser, db: DbSession):
    return SqlAlchemyUserRepository(db).list_certifications(current_user.id)


@router.get("/{certification_id}/topics")
def list_topics(certification_id: int, db: DbSession):
    return SqlAlchemyCertificationRepository(db).list_topics(certification_id)
