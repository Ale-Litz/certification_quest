"""Entidade de conteúdo: Provedor (ex.: AWS, Azure, Databricks)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Provider:
    id: int
    name: str
    slug: str  # ex.: "aws", "azure", "databricks"
