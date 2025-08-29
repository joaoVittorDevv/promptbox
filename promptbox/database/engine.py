"""
Configuração do engine do banco de dados SQLite.
Gerencia conexão e criação das tabelas.
"""

from pathlib import Path
from typing import Generator, Optional
from sqlalchemy import create_engine as sqlalchemy_create_engine, Engine
from sqlalchemy.engine import make_url
from sqlmodel import Session, SQLModel

from promptbox.utils.constants import DB_PATH, CONFIG_DIR


def create_database_engine(echo: bool = False) -> Engine:
    """
    Cria e configura o engine do banco SQLite.
    
    Args:
        echo: Se True, mostra SQL logs no console (útil para debug)
        
    Returns:
        Engine: Engine configurado para SQLite
    """
    # Garante que o diretório existe
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    
    # URL de conexão SQLite
    database_url = f"sqlite:///{DB_PATH}"
    
    # Configurações específicas para SQLite
    connect_args = {
        "check_same_thread": False,  # Permite uso em threads diferentes
        "timeout": 30,  # Timeout de 30 segundos para evitar locks
    }
    
    # Cria o engine
    engine = sqlalchemy_create_engine(
        database_url,
        echo=echo,
        connect_args=connect_args,
        pool_pre_ping=True,  # Verifica conexão antes de usar
        pool_recycle=3600,   # Recicla conexões a cada hora
    )
    
    return engine


def create_all_tables(engine: Engine) -> None:
    """
    Cria todas as tabelas definidas pelos modelos SQLModel.
    
    Args:
        engine: Engine do banco de dados
    """
    # Import dos modelos para registrar no metadata
    from promptbox.models.prompt import Prompt
    from promptbox.models.tag import Tag  
    from promptbox.models.prompt_tag import PromptTag
    
    # Cria todas as tabelas
    SQLModel.metadata.create_all(engine)
    
    print(f"Tabelas criadas/verificadas em: {DB_PATH}")


def get_session(engine: Engine) -> Generator[Session, None, None]:
    """
    Gerador de sessões do banco de dados.
    Usado como dependency injection.
    
    Args:
        engine: Engine do banco de dados
        
    Yields:
        Session: Sessão ativa do banco
    """
    with Session(engine) as session:
        yield session


# Engine global (singleton)
_engine: Optional[Engine] = None


def get_engine(echo: bool = False) -> Engine:
    """
    Retorna o engine global (singleton).
    
    Args:
        echo: Se True, ativa logs SQL (apenas na primeira chamada)
        
    Returns:
        Engine: Engine compartilhado
    """
    global _engine
    
    if _engine is None:
        _engine = create_database_engine(echo=echo)
        create_all_tables(_engine)
    
    return _engine


def get_session_from_global_engine() -> Generator[Session, None, None]:
    """
    Conveniência para obter sessão do engine global.
    
    Yields:
        Session: Sessão do banco de dados
    """
    engine = get_engine()
    yield from get_session(engine)
