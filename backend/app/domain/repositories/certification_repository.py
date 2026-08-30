"""Interface de repositório para Certificação e Tema."""
from abc import ABC, abstractmethod
from typing import Optional

from app.domain.entities.certification import Certification
from app.domain.entities.topic import Topic


class CertificationRepository(ABC):
    @abstractmethod
    def list_by_provider(self, provider_id: int) -> list[Certification]: ...

    @abstractmethod
    def get_by_id(self, certification_id: int) -> Optional[Certification]: ...

    @abstractmethod
    def list_topics(self, certification_id: int) -> list[Topic]: ...
