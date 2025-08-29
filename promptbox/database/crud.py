"""
Operações CRUD para os modelos do PromptBox.
Implementa todas as operações de banco de dados.
"""

from datetime import datetime
from typing import List, Optional
from sqlmodel import Session, select, func, and_, or_

from promptbox.models.prompt import Prompt, PromptCreate, PromptUpdate
from promptbox.models.tag import Tag, TagCreate
from promptbox.models.prompt_tag import PromptTag


class PromptCRUD:
    """Operações CRUD para Prompts."""
    
    @staticmethod
    def create(session: Session, prompt_data: PromptCreate, tag_names: List[str] = None) -> Prompt:
        """
        Cria um novo prompt com tags opcionais.
        
        Args:
            session: Sessão do banco
            prompt_data: Dados do prompt a criar
            tag_names: Lista de nomes de tags para associar
            
        Returns:
            Prompt: Prompt criado com ID
        """
        # Cria o prompt com timestamps
        prompt_dict = prompt_data.model_dump(exclude_unset=True)
        
        # Adiciona timestamps se não fornecidos
        now = datetime.now()
        if not prompt_dict.get('created_at'):
            prompt_dict['created_at'] = now
        if not prompt_dict.get('updated_at'):
            prompt_dict['updated_at'] = now
            
        db_prompt = Prompt(**prompt_dict)
        session.add(db_prompt)
        session.commit()
        session.refresh(db_prompt)
        
        # Associa tags se fornecidas
        if tag_names:
            TagCRUD.associate_tags_to_prompt(session, db_prompt.id, tag_names)
            session.refresh(db_prompt)
        
        return db_prompt
    
    @staticmethod
    def get_by_id(session: Session, prompt_id: int) -> Optional[Prompt]:
        """
        Busca prompt por ID.
        
        Args:
            session: Sessão do banco
            prompt_id: ID do prompt
            
        Returns:
            Prompt ou None se não encontrado
        """
        return session.get(Prompt, prompt_id)
    
    @staticmethod
    def get_all(session: Session, offset: int = 0, limit: int = 100) -> List[Prompt]:
        """
        Busca todos os prompts com paginação.
        
        Args:
            session: Sessão do banco
            offset: Offset para paginação
            limit: Limite de registros
            
        Returns:
            List[Prompt]: Lista de prompts
        """
        statement = select(Prompt).offset(offset).limit(limit).order_by(Prompt.updated_at.desc())
        return session.exec(statement).all()
    
    @staticmethod
    def search(session: Session, query: str, limit: int = 100) -> List[Prompt]:
        """
        Busca prompts por texto (título ou corpo).
        
        Args:
            session: Sessão do banco
            query: Texto a buscar
            limit: Limite de resultados
            
        Returns:
            List[Prompt]: Lista de prompts encontrados
        """
        search_term = f"%{query.lower()}%"
        statement = (
            select(Prompt)
            .where(
                or_(
                    func.lower(Prompt.title).contains(search_term),
                    func.lower(Prompt.body).contains(search_term)
                )
            )
            .order_by(Prompt.updated_at.desc())
            .limit(limit)
        )
        
        return session.exec(statement).all()
    
    @staticmethod
    def get_by_tag(session: Session, tag_id: int, limit: int = 100) -> List[Prompt]:
        """
        Busca prompts por tag.
        
        Args:
            session: Sessão do banco
            tag_id: ID da tag
            limit: Limite de resultados
            
        Returns:
            List[Prompt]: Lista de prompts da tag
        """
        statement = (
            select(Prompt)
            .join(PromptTag)
            .where(PromptTag.tag_id == tag_id)
            .order_by(Prompt.updated_at.desc())
            .limit(limit)
        )
        
        return session.exec(statement).all()
    
    @staticmethod
    def update(session: Session, prompt_id: int, prompt_data: PromptUpdate) -> Optional[Prompt]:
        """
        Atualiza um prompt existente.
        
        Args:
            session: Sessão do banco
            prompt_id: ID do prompt
            prompt_data: Dados para atualização
            
        Returns:
            Prompt atualizado ou None se não encontrado
        """
        db_prompt = session.get(Prompt, prompt_id)
        if not db_prompt:
            return None
        
        # Atualiza campos não nulos
        prompt_dict = prompt_data.model_dump(exclude_unset=True)
        for key, value in prompt_dict.items():
            setattr(db_prompt, key, value)
        
        # Força atualização do timestamp
        db_prompt.updated_at = datetime.now()
        
        session.add(db_prompt)
        session.commit()
        session.refresh(db_prompt)
        
        return db_prompt
    
    @staticmethod
    def delete(session: Session, prompt_id: int) -> bool:
        """
        Deleta um prompt e suas associações.
        
        Args:
            session: Sessão do banco
            prompt_id: ID do prompt
            
        Returns:
            bool: True se deletado, False se não encontrado
        """
        db_prompt = session.get(Prompt, prompt_id)
        if not db_prompt:
            return False
        
        session.delete(db_prompt)
        session.commit()
        return True
    
    @staticmethod
    def count(session: Session) -> int:
        """
        Conta total de prompts.
        
        Args:
            session: Sessão do banco
            
        Returns:
            int: Total de prompts
        """
        return session.exec(select(func.count(Prompt.id))).one()


class TagCRUD:
    """Operações CRUD para Tags."""
    
    @staticmethod
    def create(session: Session, tag_data: TagCreate) -> Tag:
        """
        Cria uma nova tag.
        
        Args:
            session: Sessão do banco
            tag_data: Dados da tag
            
        Returns:
            Tag: Tag criada
        """
        db_tag = Tag.model_validate(tag_data)
        session.add(db_tag)
        session.commit()
        session.refresh(db_tag)
        return db_tag
    
    @staticmethod
    def get_or_create(session: Session, tag_name: str) -> Tag:
        """
        Busca tag por nome ou cria se não existir.
        
        Args:
            session: Sessão do banco
            tag_name: Nome da tag
            
        Returns:
            Tag: Tag existente ou criada
        """
        # Busca tag existente
        statement = select(Tag).where(Tag.name == tag_name.strip())
        existing_tag = session.exec(statement).first()
        
        if existing_tag:
            return existing_tag
        
        # Cria nova tag
        tag_data = TagCreate(name=tag_name.strip())
        return TagCRUD.create(session, tag_data)
    
    @staticmethod
    def get_all(session: Session) -> List[Tag]:
        """
        Busca todas as tags ordenadas por nome.
        
        Args:
            session: Sessão do banco
            
        Returns:
            List[Tag]: Lista de tags
        """
        statement = select(Tag).order_by(Tag.name)
        return session.exec(statement).all()
    
    @staticmethod
    def get_by_id(session: Session, tag_id: int) -> Optional[Tag]:
        """
        Busca tag por ID.
        
        Args:
            session: Sessão do banco
            tag_id: ID da tag
            
        Returns:
            Tag ou None se não encontrada
        """
        return session.get(Tag, tag_id)
    
    @staticmethod
    def delete(session: Session, tag_id: int) -> bool:
        """
        Deleta uma tag e suas associações.
        
        Args:
            session: Sessão do banco
            tag_id: ID da tag
            
        Returns:
            bool: True se deletada, False se não encontrada
        """
        db_tag = session.get(Tag, tag_id)
        if not db_tag:
            return False
        
        session.delete(db_tag)
        session.commit()
        return True
    
    @staticmethod
    def associate_tags_to_prompt(session: Session, prompt_id: int, tag_names: List[str]) -> None:
        """
        Associa tags a um prompt (substitui associações existentes).
        
        Args:
            session: Sessão do banco
            prompt_id: ID do prompt
            tag_names: Lista de nomes de tags
        """
        # Remove associações existentes
        existing_associations = session.exec(
            select(PromptTag).where(PromptTag.prompt_id == prompt_id)
        ).all()
        
        for assoc in existing_associations:
            session.delete(assoc)
        
        # Cria novas associações apenas se tag_names não estiver vazio
        if tag_names:
            for tag_name in tag_names:
                if tag_name.strip():  # Ignora tags vazias
                    tag = TagCRUD.get_or_create(session, tag_name.strip())
                    
                    # Cria associação
                    prompt_tag = PromptTag(prompt_id=prompt_id, tag_id=tag.id)
                    session.add(prompt_tag)
        
        session.commit()
    
    @staticmethod
    def get_prompt_tags(session: Session, prompt_id: int) -> List[Tag]:
        """
        Busca todas as tags de um prompt.
        
        Args:
            session: Sessão do banco
            prompt_id: ID do prompt
            
        Returns:
            List[Tag]: Lista de tags do prompt
        """
        statement = (
            select(Tag)
            .join(PromptTag)
            .where(PromptTag.prompt_id == prompt_id)
            .order_by(Tag.name)
        )
        
        return session.exec(statement).all()
    
    @staticmethod
    def count_prompts_by_tag(session: Session, tag_id: int) -> int:
        """
        Conta quantos prompts uma tag possui.
        
        Args:
            session: Sessão do banco
            tag_id: ID da tag
            
        Returns:
            int: Número de prompts
        """
        return session.exec(
            select(func.count(PromptTag.prompt_id))
            .where(PromptTag.tag_id == tag_id)
        ).one()
