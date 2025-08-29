"""
Serviço de exportação de dados do PromptBox.
Suporta formatos JSON e YAML.
"""

import json
import yaml
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from sqlmodel import Session

from promptbox.database.crud import PromptCRUD, TagCRUD
from promptbox.database.engine import get_session_from_global_engine


class ExportService:
    """
    Serviço para exportação de prompts e tags.
    
    Funcionalidades:
    - Exportação em JSON
    - Exportação em YAML
    - Metadados de exportação
    - Validação de dados
    """
    
    SUPPORTED_FORMATS = ["json", "yaml"]
    
    def __init__(self):
        self.export_metadata = {
            "export_date": None,
            "app_name": "PromptBox",
            "app_version": "0.1.0",
            "format_version": "1.0",
            "total_prompts": 0,
            "total_tags": 0
        }
    
    def export_all_data(self, output_path: Path, format_type: str = "json") -> Dict[str, Any]:
        """
        Exporta todos os dados da aplicação.
        
        Args:
            output_path: Caminho do arquivo de saída
            format_type: Formato de exportação (json/yaml)
            
        Returns:
            Dict com informações da exportação
            
        Raises:
            ValueError: Se formato não suportado
            Exception: Se erro na exportação
        """
        if format_type.lower() not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Formato '{format_type}' não suportado. Use: {self.SUPPORTED_FORMATS}")
        
        try:
            with next(get_session_from_global_engine()) as session:
                # Coleta dados
                export_data = self._collect_export_data(session)
                
                # Salva arquivo
                self._save_export_file(export_data, output_path, format_type.lower())
                
                return {
                    "success": True,
                    "message": f"Dados exportados com sucesso para {output_path}",
                    "file_path": str(output_path),
                    "format": format_type,
                    "prompts_count": len(export_data["prompts"]),
                    "tags_count": len(export_data["tags"]),
                    "export_date": export_data["metadata"]["export_date"]
                }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"Erro na exportação: {str(e)}",
                "error": str(e)
            }
    
    def _collect_export_data(self, session: Session) -> Dict[str, Any]:
        """
        Coleta todos os dados para exportação.
        
        Args:
            session: Sessão do banco de dados
            
        Returns:
            Dict com dados estruturados para exportação
        """
        # Busca todos os prompts
        prompts = PromptCRUD.get_all(session, limit=10000)  # Limite alto para pegar todos
        
        # Busca todas as tags
        tags = TagCRUD.get_all(session)
        
        # Estrutura dados dos prompts com suas tags
        prompts_data = []
        for prompt in prompts:
            # Busca tags do prompt
            prompt_tags = TagCRUD.get_prompt_tags(session, prompt.id)
            
            prompt_dict = {
                "id": prompt.id,
                "title": prompt.title,
                "body": prompt.body,
                "created_at": prompt.created_at.isoformat(),
                "updated_at": prompt.updated_at.isoformat(),
                "tags": [tag.name for tag in prompt_tags]
            }
            prompts_data.append(prompt_dict)
        
        # Estrutura dados das tags com contadores
        tags_data = []
        for tag in tags:
            prompt_count = TagCRUD.count_prompts_by_tag(session, tag.id)
            
            tag_dict = {
                "id": tag.id,
                "name": tag.name,
                "prompt_count": prompt_count
            }
            tags_data.append(tag_dict)
        
        # Atualiza metadados
        self.export_metadata.update({
            "export_date": datetime.now().isoformat(),
            "total_prompts": len(prompts_data),
            "total_tags": len(tags_data)
        })
        
        return {
            "metadata": self.export_metadata.copy(),
            "prompts": prompts_data,
            "tags": tags_data
        }
    
    def _save_export_file(self, data: Dict[str, Any], file_path: Path, format_type: str) -> None:
        """
        Salva dados no formato especificado.
        
        Args:
            data: Dados para salvar
            file_path: Caminho do arquivo
            format_type: Formato (json/yaml)
        """
        # Garante que o diretório existe
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        if format_type == "json":
            self._save_json(data, file_path)
        elif format_type == "yaml":
            self._save_yaml(data, file_path)
    
    def _save_json(self, data: Dict[str, Any], file_path: Path) -> None:
        """Salva dados em formato JSON."""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _save_yaml(self, data: Dict[str, Any], file_path: Path) -> None:
        """Salva dados em formato YAML."""
        with open(file_path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True, indent=2)
    
    def export_prompts_only(self, output_path: Path, format_type: str = "json", 
                          tag_filter: Optional[str] = None) -> Dict[str, Any]:
        """
        Exporta apenas prompts, com filtro opcional por tag.
        
        Args:
            output_path: Caminho do arquivo de saída
            format_type: Formato de exportação
            tag_filter: Nome da tag para filtrar (opcional)
            
        Returns:
            Dict com informações da exportação
        """
        try:
            with next(get_session_from_global_engine()) as session:
                # Busca prompts filtrados se necessário
                if tag_filter:
                    # Busca tag por nome
                    from sqlmodel import select
                    from promptbox.models.tag import Tag
                    
                    tag_statement = select(Tag).where(Tag.name == tag_filter)
                    tag = session.exec(tag_statement).first()
                    
                    if not tag:
                        raise ValueError(f"Tag '{tag_filter}' não encontrada")
                    
                    prompts = PromptCRUD.get_by_tag(session, tag.id, limit=10000)
                else:
                    prompts = PromptCRUD.get_all(session, limit=10000)
                
                # Estrutura dados simplificados
                prompts_data = []
                for prompt in prompts:
                    prompt_tags = TagCRUD.get_prompt_tags(session, prompt.id)
                    
                    prompt_dict = {
                        "title": prompt.title,
                        "body": prompt.body,
                        "tags": [tag.name for tag in prompt_tags],
                        "created_at": prompt.created_at.isoformat(),
                        "updated_at": prompt.updated_at.isoformat()
                    }
                    prompts_data.append(prompt_dict)
                
                # Metadados simplificados
                export_data = {
                    "export_info": {
                        "exported_at": datetime.now().isoformat(),
                        "app": "PromptBox",
                        "type": "prompts_only",
                        "filter": tag_filter,
                        "count": len(prompts_data)
                    },
                    "prompts": prompts_data
                }
                
                # Salva arquivo
                self._save_export_file(export_data, output_path, format_type.lower())
                
                return {
                    "success": True,
                    "message": f"Prompts exportados para {output_path}",
                    "prompts_count": len(prompts_data),
                    "format": format_type,
                    "filter_applied": tag_filter
                }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"Erro na exportação: {str(e)}",
                "error": str(e)
            }
    
    def get_export_preview(self, limit: int = 5) -> Dict[str, Any]:
        """
        Gera preview dos dados que serão exportados.
        
        Args:
            limit: Limite de items para preview
            
        Returns:
            Dict com preview dos dados
        """
        try:
            with next(get_session_from_global_engine()) as session:
                # Preview de prompts
                prompts = PromptCRUD.get_all(session, limit=limit)
                prompts_preview = []
                
                for prompt in prompts:
                    prompt_tags = TagCRUD.get_prompt_tags(session, prompt.id)
                    prompts_preview.append({
                        "title": prompt.title,
                        "body_preview": prompt.body[:100] + "..." if len(prompt.body) > 100 else prompt.body,
                        "tags_count": len(prompt_tags),
                        "created_at": prompt.created_at.strftime("%d/%m/%Y")
                    })
                
                # Preview de tags
                tags = TagCRUD.get_all(session)
                tags_preview = []
                
                for tag in tags[:limit]:
                    prompt_count = TagCRUD.count_prompts_by_tag(session, tag.id)
                    tags_preview.append({
                        "name": tag.name,
                        "prompt_count": prompt_count
                    })
                
                # Contadores totais
                total_prompts = PromptCRUD.count(session)
                total_tags = len(tags)
                
                return {
                    "totals": {
                        "prompts": total_prompts,
                        "tags": total_tags
                    },
                    "preview": {
                        "prompts": prompts_preview,
                        "tags": tags_preview
                    },
                    "showing": {
                        "prompts": min(limit, total_prompts),
                        "tags": min(limit, total_tags)
                    }
                }
        
        except Exception as e:
            return {
                "error": str(e),
                "message": "Erro ao gerar preview"
            }
