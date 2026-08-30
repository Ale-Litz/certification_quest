"""Modelos ORM (SQLAlchemy) — camada de persistência.

Importante: estes modelos são independentes das entidades de domínio
(dataclasses em `app/domain/entities`). Os repositórios concretos fazem a
conversão entre modelo ORM <-> entidade de domínio, mantendo o domínio
livre de detalhes de banco de dados.
"""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.db.base import Base


class ProviderModel(Base):
    __tablename__ = "providers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    slug: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)

    certifications: Mapped[list["CertificationModel"]] = relationship(back_populates="provider")


class CertificationModel(Base):
    __tablename__ = "certifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("providers.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    code: Mapped[str] = mapped_column(String(40), nullable=False)

    provider: Mapped["ProviderModel"] = relationship(back_populates="certifications")
    topics: Mapped[list["TopicModel"]] = relationship(back_populates="certification")


class TopicModel(Base):
    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    certification_id: Mapped[int] = mapped_column(ForeignKey("certifications.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)

    certification: Mapped["CertificationModel"] = relationship(back_populates="topics")
    questions: Mapped[list["QuestionModel"]] = relationship(back_populates="topic")


class QuestionModel(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    certification_id: Mapped[int] = mapped_column(ForeignKey("certifications.id"), nullable=False)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id"), nullable=False)
    statement: Mapped[str] = mapped_column(Text, nullable=False)
    correct_option_id: Mapped[int] = mapped_column(Integer, nullable=False)
    difficulty: Mapped[str | None] = mapped_column(String(20), nullable=True)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)

    topic: Mapped["TopicModel"] = relationship(back_populates="questions")
    options: Mapped[list["AnswerOptionModel"]] = relationship(back_populates="question")


class AnswerOptionModel(Base):
    __tablename__ = "answer_options"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)

    question: Mapped["QuestionModel"] = relationship(back_populates="options")


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(160), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)


class UserCertificationModel(Base):
    __tablename__ = "user_certifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    certification_id: Mapped[int] = mapped_column(ForeignKey("certifications.id"), nullable=False)
    selected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class UserAnswerModel(Base):
    """Histórico de respostas. Somente INSERT — nunca UPDATE de um registro
    existente. Cada linha é uma tentativa imutável."""

    __tablename__ = "user_answers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), nullable=False)
    selected_option_id: Mapped[int] = mapped_column(Integer, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    answered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ReviewInfoModel(Base):
    """Estado atual de revisão espaçada por (usuário, pergunta).

    Diferente do histórico de respostas, este registro é atualizável —
    representa o estado corrente do algoritmo de revisão, não um evento.
    """

    __tablename__ = "review_infos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), nullable=False)
    repetitions: Mapped[int] = mapped_column(Integer, default=0)
    interval_days: Mapped[float] = mapped_column(Float, default=0.0)
    ease_factor: Mapped[float] = mapped_column(Float, default=2.5)
    next_review_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class StudySessionModel(Base):
    __tablename__ = "study_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    certification_id: Mapped[int] = mapped_column(ForeignKey("certifications.id"), nullable=False)
    question_ids_csv: Mapped[str] = mapped_column(Text, nullable=False)  # ids separados por vírgula
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
