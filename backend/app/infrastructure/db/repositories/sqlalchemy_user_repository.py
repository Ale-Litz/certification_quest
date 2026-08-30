from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.domain.entities.user import User, UserCertification
from app.domain.repositories.user_repository import UserRepository
from app.infrastructure.db.models import UserCertificationModel, UserModel


def _to_entity(model: UserModel) -> User:
    return User(id=model.id, email=model.email, name=model.name, hashed_password=model.hashed_password)


class SqlAlchemyUserRepository(UserRepository):
    def __init__(self, db: Session):
        self._db = db

    def get_by_id(self, user_id: int) -> Optional[User]:
        model = self._db.get(UserModel, user_id)
        return _to_entity(model) if model else None

    def get_by_email(self, email: str) -> Optional[User]:
        model = self._db.query(UserModel).filter(UserModel.email == email).first()
        return _to_entity(model) if model else None

    def create(self, user: User) -> User:
        model = UserModel(email=user.email, name=user.name, hashed_password=user.hashed_password)
        self._db.add(model)
        self._db.commit()
        self._db.refresh(model)
        return _to_entity(model)

    def add_certification(self, user_certification: UserCertification) -> UserCertification:
        model = UserCertificationModel(
            user_id=user_certification.user_id,
            certification_id=user_certification.certification_id,
            selected_at=user_certification.selected_at or datetime.utcnow(),
        )
        self._db.add(model)
        self._db.commit()
        self._db.refresh(model)
        return UserCertification(
            user_id=model.user_id,
            certification_id=model.certification_id,
            selected_at=model.selected_at,
        )

    def list_certifications(self, user_id: int) -> list[UserCertification]:
        rows = self._db.query(UserCertificationModel).filter(UserCertificationModel.user_id == user_id).all()
        return [
            UserCertification(user_id=m.user_id, certification_id=m.certification_id, selected_at=m.selected_at)
            for m in rows
        ]
