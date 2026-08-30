"""Entidade de conteúdo: Tema, pertence a uma Certificação."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Topic:
    id: int
    certification_id: int
    name: str
