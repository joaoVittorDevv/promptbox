"""
Modelo de dados para Prompts.
Define as estruturas para manipulação de prompts com SQLModel.
"""

from datetime import datetime
from typing import List, Optional
from sqlmodel import Field, SQLModel, Relationship

# Import para relacionamentos (evita import circular)
if False:  # TYPE_CHECKING
    from .tag import Tag
    from .prompt_tag import PromptTag


class PromptBase(SQLModel):
    """Classe base para modelos de Prompt."""
    
    title: str = Field(index=True, max_length=200)
    body: str = Field()
    created_at: datetime = Field(default_factory=datetime.now, index=True)
    updated_at: datetime = Field(default_factory=datetime.now, index=True)


class Prompt(PromptBase, table=True):
    """
    Modelo principal para armazenamento de prompts.
    Representa a tabela 'prompt' no banco de dados.
    """
    
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # Tags são carregadas através de queries manuais na camada CRUD
    # Relacionamento many-to-many gerenciado manualmente via PromptTag


class PromptCreate(PromptBase):
    """
    Modelo para criação de novos prompts.
    Usado nas operações de insert.
    """
    
    # Remove campos automáticos para criação
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class PromptUpdate(SQLModel):
    """
    Modelo para atualização de prompts.
    Todos os campos são opcionais para updates parciais.
    """
    
    title: Optional[str] = Field(default=None, max_length=200)
    body: Optional[str] = None
    updated_at: datetime = Field(default_factory=datetime.now)


class PromptPublic(PromptBase):
    """
    Modelo público para exposição de dados de prompts.
    Inclui ID e tags relacionadas.
    """
    
    id: int
    tags: List["Tag"] = []


class PromptWithTags(PromptBase):
    """
    Modelo para prompt com tags carregadas.
    Usado para operações que necessitam das tags.
    """
    
    id: int
    tags: List["Tag"] = []
