"""
Modelos de dados usando SQLModel para definição das tabelas.
Separação clara entre entidades de domínio e persistência.
"""

from .prompt import Prompt, PromptCreate, PromptPublic, PromptUpdate
from .tag import Tag, TagCreate, TagPublic
from .prompt_tag import PromptTag

__all__ = [
    "Prompt", "PromptCreate", "PromptPublic", "PromptUpdate",
    "Tag", "TagCreate", "TagPublic", 
    "PromptTag"
]
