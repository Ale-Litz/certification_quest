from typing import Optional

from sqlalchemy.orm import Session

from app.domain.entities.certification import Certification
from app.domain.entities.topic import Topic
from app.domain.repositories.certification_repository import CertificationRepository
from app.infrastructure.db.models import CertificationModel, TopicModel


def _cert_to_entity(model: CertificationModel) -> Certification:
    return Certification(id=model.id, provider_id=model.provider_id, name=model.name, code=model.code)


def _topic_to_entity(model: TopicModel) -> Topic:
    return Topic(id=model.id, certification_id=model.certification_id, name=model.name)


class SqlAlchemyCertificationRepository(CertificationRepository):
    def __init__(self, db: Session):
        self._db = db

    def list_by_provider(self, provider_id: int) -> list[Certification]:
        rows = self._db.query(CertificationModel).filter(CertificationModel.provider_id == provider_id).all()
        return [_cert_to_entity(m) for m in rows]

    def get_by_id(self, certification_id: int) -> Optional[Certification]:
        model = self._db.get(CertificationModel, certification_id)
        return _cert_to_entity(model) if model else None

    def list_topics(self, certification_id: int) -> list[Topic]:
        rows = self._db.query(TopicModel).filter(TopicModel.certification_id == certification_id).all()
        return [_topic_to_entity(m) for m in rows]
