"""
Camada de acesso a dados e gerenciamento do SQLite.
Contém sessões, engine e operações CRUD.
"""

from .engine import create_database_engine, get_session
from .crud import PromptCRUD, TagCRUD

__all__ = [
    "create_database_engine", "get_session",
    "PromptCRUD", "TagCRUD"
]
