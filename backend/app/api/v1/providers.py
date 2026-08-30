"""Endpoints de Provedor e Certificação (conteúdo)."""
from fastapi import APIRouter

from app.api.deps import DbSession
from app.infrastructure.db.repositories.sqlalchemy_certification_repository import (
    SqlAlchemyCertificationRepository,
)
from app.infrastructure.db.repositories.sqlalchemy_provider_repository import SqlAlchemyProviderRepository

router = APIRouter(prefix="/providers", tags=["providers"])


@router.get("")
def list_providers(db: DbSession):
    return SqlAlchemyProviderRepository(db).list_all()


@router.get("/{provider_id}/certifications")
def list_certifications(provider_id: int, db: DbSession):
    return SqlAlchemyCertificationRepository(db).list_by_provider(provider_id)
