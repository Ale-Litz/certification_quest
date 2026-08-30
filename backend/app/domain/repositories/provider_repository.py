"""Interface de repositório para Provedor. Implementação concreta fica em
`infrastructure/db/repositories`."""
from abc import ABC, abstractmethod
from typing import Optional

from app.domain.entities.provider import Provider


class ProviderRepository(ABC):
    @abstractmethod
    def list_all(self) -> list[Provider]: ...

    @abstractmethod
    def get_by_id(self, provider_id: int) -> Optional[Provider]: ...

    @abstractmethod
    def get_by_slug(self, slug: str) -> Optional[Provider]: ...
