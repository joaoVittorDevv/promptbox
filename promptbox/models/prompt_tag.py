"""
Modelo de relacionamento Many-to-Many entre Prompts e Tags.
Tabela de ligação para o relacionamento prompt-tag.
"""

from typing import Optional
from sqlmodel import Field, SQLModel


class PromptTag(SQLModel, table=True):
    """
    Tabela de ligação para relacionamento many-to-many.
    Conecta prompts e tags através de chaves estrangeiras.
    """
    
    # Chaves estrangeiras como chaves primárias compostas
    prompt_id: Optional[int] = Field(
        default=None,
        foreign_key="prompt.id",
        primary_key=True,
        description="ID do prompt relacionado"
    )
    
    tag_id: Optional[int] = Field(
        default=None,
        foreign_key="tag.id", 
        primary_key=True,
        description="ID da tag relacionada"
    )
