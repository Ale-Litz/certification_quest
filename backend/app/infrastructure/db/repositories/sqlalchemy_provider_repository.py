from typing import Optional

from sqlalchemy.orm import Session

from app.domain.entities.provider import Provider
from app.domain.repositories.provider_repository import ProviderRepository
from app.infrastructure.db.models import ProviderModel


def _to_entity(model: ProviderModel) -> Provider:
    return Provider(id=model.id, name=model.name, slug=model.slug)


class SqlAlchemyProviderRepository(ProviderRepository):
    def __init__(self, db: Session):
        self._db = db

    def list_all(self) -> list[Provider]:
        return [_to_entity(m) for m in self._db.query(ProviderModel).all()]

    def get_by_id(self, provider_id: int) -> Optional[Provider]:
        model = self._db.get(ProviderModel, provider_id)
        return _to_entity(model) if model else None

    def get_by_slug(self, slug: str) -> Optional[Provider]:
        model = self._db.query(ProviderModel).filter(ProviderModel.slug == slug).first()
        return _to_entity(model) if model else None
