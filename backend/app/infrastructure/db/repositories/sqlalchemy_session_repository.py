from sqlalchemy.orm import Session

from app.domain.entities.study_session import StudySession
from app.domain.repositories.session_repository import StudySessionRepository
from app.infrastructure.db.models import StudySessionModel


def _to_entity(model: StudySessionModel) -> StudySession:
    ids = [int(x) for x in model.question_ids_csv.split(",") if x]
    return StudySession(
        id=model.id,
        user_id=model.user_id,
        certification_id=model.certification_id,
        question_ids=ids,
        created_at=model.created_at,
    )


class SqlAlchemyStudySessionRepository(StudySessionRepository):
    def __init__(self, db: Session):
        self._db = db

    def save(self, session: StudySession) -> StudySession:
        model = StudySessionModel(
            user_id=session.user_id,
            certification_id=session.certification_id,
            question_ids_csv=",".join(str(i) for i in session.question_ids),
            created_at=session.created_at,
        )
        self._db.add(model)
        self._db.commit()
        self._db.refresh(model)
        return _to_entity(model)

    def list_by_user(self, user_id: int) -> list[StudySession]:
        rows = self._db.query(StudySessionModel).filter(StudySessionModel.user_id == user_id).all()
        return [_to_entity(m) for m in rows]
