"""
Modelo de dados para Tags.
Define as estruturas para categorização de prompts.
"""

from typing import List, Optional
from sqlmodel import Field, SQLModel, Relationship

# Import para relacionamentos (evita import circular)
if False:  # TYPE_CHECKING
    from .prompt import Prompt
    from .prompt_tag import PromptTag


class TagBase(SQLModel):
    """Classe base para modelos de Tag."""
    
    name: str = Field(index=True, unique=True, max_length=50)


class Tag(TagBase, table=True):
    """
    Modelo principal para armazenamento de tags.
    Representa a tabela 'tag' no banco de dados.
    """
    
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # Prompts são carregados através de queries manuais na camada CRUD
    # Relacionamento many-to-many gerenciado manualmente via PromptTag


class TagCreate(TagBase):
    """
    Modelo para criação de novas tags.
    Usado nas operações de insert.
    """
    pass


class TagPublic(TagBase):
    """
    Modelo público para exposição de dados de tags.
    Inclui ID para identificação.
    """
    
    id: int


class TagWithPrompts(TagBase):
    """
    Modelo para tag com prompts carregados.
    Usado quando necessário carregar os prompts relacionados.
    """
    
    id: int
    prompts: List["Prompt"] = []


class TagStats(TagPublic):
    """
    Modelo para estatísticas de tags.
    Inclui contagem de prompts relacionados.
    """
    
    prompt_count: int = 0
