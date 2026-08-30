"""Entidade de conteúdo: Certificação, pertence a um Provedor."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Certification:
    id: int
    provider_id: int
    name: str
    code: str  # ex.: "SAA-C03"
