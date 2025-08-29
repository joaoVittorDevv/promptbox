"""
Serviço de importação de dados para o PromptBox.
Suporta formatos JSON e YAML.
"""

import json
import yaml
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from sqlmodel import Session, select

from promptbox.database.crud import PromptCRUD, TagCRUD
from promptbox.database.engine import get_session_from_global_engine
from promptbox.models.prompt import Prompt, PromptCreate
from promptbox.models.tag import Tag, TagCreate
from promptbox.models.prompt_tag import PromptTag


class ImportService:
    """
    Serviço para importação de prompts e tags.
    
    Funcionalidades:
    - Importação de JSON
    - Importação de YAML
    - Validação de dados
    - Merge inteligente
    - Prevenção de duplicatas
    """
    
    SUPPORTED_FORMATS = ["json", "yaml"]
    
    def __init__(self):
        self.import_stats = {
            "prompts_imported": 0,
            "prompts_updated": 0,
            "prompts_skipped": 0,
            "tags_imported": 0,
            "tags_reused": 0,
            "errors": []
        }
    
    def import_from_file(self, file_path: Path, merge_mode: str = "add") -> Dict[str, Any]:
        """
        Importa dados de arquivo JSON ou YAML.
        
        Args:
            file_path: Caminho do arquivo
            merge_mode: Modo de importação:
                - "add": Apenas adiciona novos (padrão)
                - "update": Atualiza existentes se encontrar duplicata por título
                - "replace": Substitui todos os dados
                
        Returns:
            Dict com estatísticas da importação
            
        Raises:
            FileNotFoundError: Se arquivo não existir
            ValueError: Se formato não suportado
        """
        if not file_path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
        
        # Determina formato pelo arquivo
        format_type = self._detect_file_format(file_path)
        if format_type not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Formato de arquivo não suportado. Use: {self.SUPPORTED_FORMATS}")
        
        try:
            # Carrega dados do arquivo
            import_data = self._load_import_file(file_path, format_type)
            
            # Valida estrutura
            validation_result = self._validate_import_data(import_data)
            if not validation_result["valid"]:
                return {
                    "success": False,
                    "message": f"Dados inválidos: {validation_result['error']}",
                    "errors": validation_result["errors"]
                }
            
            # Processa importação
            with next(get_session_from_global_engine()) as session:
                if merge_mode == "replace":
                    self._clear_existing_data(session)
                
                result = self._process_import_data(session, import_data, merge_mode)
                
                return {
                    "success": True,
                    "message": "Importação concluída com sucesso",
                    "file_path": str(file_path),
                    "format": format_type,
                    "merge_mode": merge_mode,
                    "stats": self.import_stats.copy()
                }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"Erro na importação: {str(e)}",
                "error": str(e),
                "stats": self.import_stats.copy()
            }
    
    def _detect_file_format(self, file_path: Path) -> str:
        """Detecta formato do arquivo pela extensão."""
        extension = file_path.suffix.lower()
        
        if extension in [".json"]:
            return "json"
        elif extension in [".yaml", ".yml"]:
            return "yaml"
        else:
            # Tenta detectar pelo conteúdo
            try:
                content = file_path.read_text(encoding='utf-8')
                
                # Testa JSON primeiro
                try:
                    json.loads(content)
                    return "json"
                except json.JSONDecodeError:
                    pass
                
                # Testa YAML
                try:
                    yaml.safe_load(content)
                    return "yaml"
                except yaml.YAMLError:
                    pass
            
            except Exception:
                pass
            
            return "unknown"
    
    def _load_import_file(self, file_path: Path, format_type: str) -> Dict[str, Any]:
        """Carrega dados do arquivo."""
        content = file_path.read_text(encoding='utf-8')
        
        if format_type == "json":
            return json.loads(content)
        elif format_type == "yaml":
            return yaml.safe_load(content)
        else:
            raise ValueError(f"Formato '{format_type}' não suportado")
    
    def _validate_import_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Valida estrutura dos dados de importação.
        
        Args:
            data: Dados para validar
            
        Returns:
            Dict com resultado da validação
        """
        errors = []
        
        # Verifica estrutura básica
        if not isinstance(data, dict):
            return {"valid": False, "error": "Dados devem ser um objeto JSON", "errors": ["Root não é objeto"]}
        
        # Verifica se tem prompts
        if "prompts" not in data:
            errors.append("Campo 'prompts' obrigatório")
        elif not isinstance(data["prompts"], list):
            errors.append("Campo 'prompts' deve ser uma lista")
        else:
            # Valida estrutura dos prompts
            for i, prompt in enumerate(data["prompts"]):
                prompt_errors = self._validate_prompt_structure(prompt, i)
                errors.extend(prompt_errors)
        
        # Valida tags se presentes
        if "tags" in data:
            if not isinstance(data["tags"], list):
                errors.append("Campo 'tags' deve ser uma lista")
            else:
                for i, tag in enumerate(data["tags"]):
                    if not isinstance(tag, dict) or "name" not in tag:
                        errors.append(f"Tag {i}: deve ter campo 'name'")
        
        return {
            "valid": len(errors) == 0,
            "error": "; ".join(errors) if errors else None,
            "errors": errors
        }
    
    def _validate_prompt_structure(self, prompt: Dict[str, Any], index: int) -> List[str]:
        """Valida estrutura de um prompt individual."""
        errors = []
        
        if not isinstance(prompt, dict):
            errors.append(f"Prompt {index}: deve ser um objeto")
            return errors
        
        # Campos obrigatórios
        required_fields = ["title", "body"]
        for field in required_fields:
            if field not in prompt:
                errors.append(f"Prompt {index}: campo '{field}' obrigatório")
            elif not isinstance(prompt[field], str) or not prompt[field].strip():
                errors.append(f"Prompt {index}: campo '{field}' deve ser string não vazia")
        
        # Campos opcionais
        if "tags" in prompt:
            if not isinstance(prompt["tags"], list):
                errors.append(f"Prompt {index}: 'tags' deve ser uma lista")
            else:
                for j, tag in enumerate(prompt["tags"]):
                    if not isinstance(tag, str) or not tag.strip():
                        errors.append(f"Prompt {index}, tag {j}: deve ser string não vazia")
        
        return errors
    
    def _process_import_data(self, session: Session, data: Dict[str, Any], merge_mode: str) -> None:
        """Processa dados de importação."""
        self.import_stats = {
            "prompts_imported": 0,
            "prompts_updated": 0,
            "prompts_skipped": 0,
            "tags_imported": 0,
            "tags_reused": 0,
            "errors": []
        }
        
        # Processa prompts
        prompts_data = data.get("prompts", [])
        for prompt_data in prompts_data:
            try:
                self._import_single_prompt(session, prompt_data, merge_mode)
            except Exception as e:
                self.import_stats["errors"].append(f"Erro ao importar prompt '{prompt_data.get('title', 'sem título')}': {str(e)}")
    
    def _import_single_prompt(self, session: Session, prompt_data: Dict[str, Any], merge_mode: str) -> None:
        """Importa um prompt individual."""
        title = prompt_data["title"].strip()
        body = prompt_data["body"].strip()
        tags = prompt_data.get("tags", [])
        
        # Verifica duplicata por título se modo update
        existing_prompt = None
        if merge_mode == "update":
            from sqlmodel import select
            existing_prompt = session.exec(
                select(Prompt).where(Prompt.title == title)
            ).first()
        
        if existing_prompt and merge_mode == "update":
            # Atualiza prompt existente
            from promptbox.models.prompt import PromptUpdate
            update_data = PromptUpdate(title=title, body=body)
            PromptCRUD.update(session, existing_prompt.id, update_data)
            
            # Atualiza tags
            TagCRUD.associate_tags_to_prompt(session, existing_prompt.id, tags)
            
            self.import_stats["prompts_updated"] += 1
            
        elif existing_prompt and merge_mode == "add":
            # Pula se já existe
            self.import_stats["prompts_skipped"] += 1
            
        else:
            # Cria novo prompt
            create_data = PromptCreate(title=title, body=body)
            new_prompt = PromptCRUD.create(session, create_data, tags)
            
            self.import_stats["prompts_imported"] += 1
        
        # Conta tags
        for tag_name in tags:
            tag_name = tag_name.strip()
            if tag_name:
                from sqlmodel import select
                existing_tag = session.exec(select(Tag).where(Tag.name == tag_name)).first()
                if existing_tag:
                    self.import_stats["tags_reused"] += 1
                else:
                    self.import_stats["tags_imported"] += 1
    
    def _clear_existing_data(self, session: Session) -> None:
        """Limpa dados existentes (modo replace)."""
        from sqlmodel import select
        
        # Remove todas as associações prompt-tag
        for assoc in session.exec(select(PromptTag)).all():
            session.delete(assoc)
        
        # Remove todos os prompts
        for prompt in session.exec(select(Prompt)).all():
            session.delete(prompt)
        
        # Remove todas as tags
        for tag in session.exec(select(Tag)).all():
            session.delete(tag)
        
        session.commit()
    
    def preview_import_file(self, file_path: Path) -> Dict[str, Any]:
        """
        Gera preview de arquivo de importação sem importar.
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            Dict com preview dos dados
        """
        try:
            if not file_path.exists():
                return {"error": "Arquivo não encontrado"}
            
            format_type = self._detect_file_format(file_path)
            if format_type not in self.SUPPORTED_FORMATS:
                return {"error": f"Formato não suportado: {format_type}"}
            
            data = self._load_import_file(file_path, format_type)
            validation = self._validate_import_data(data)
            
            if not validation["valid"]:
                return {
                    "error": "Dados inválidos",
                    "validation_errors": validation["errors"]
                }
            
            # Estatísticas do arquivo
            prompts_data = data.get("prompts", [])
            tags_in_file = set()
            
            # Coleta todas as tags
            for prompt in prompts_data:
                tags_in_file.update(prompt.get("tags", []))
            
            # Preview dos primeiros prompts
            preview_prompts = []
            for prompt in prompts_data[:5]:
                preview_prompts.append({
                    "title": prompt["title"],
                    "body_preview": prompt["body"][:100] + "..." if len(prompt["body"]) > 100 else prompt["body"],
                    "tags": prompt.get("tags", [])
                })
            
            return {
                "success": True,
                "file_info": {
                    "format": format_type,
                    "size_bytes": file_path.stat().st_size,
                    "path": str(file_path)
                },
                "content_stats": {
                    "total_prompts": len(prompts_data),
                    "unique_tags": len(tags_in_file),
                    "tags_list": sorted(list(tags_in_file))
                },
                "preview": {
                    "prompts": preview_prompts,
                    "showing": min(5, len(prompts_data))
                },
                "validation": validation
            }
        
        except Exception as e:
            return {
                "error": f"Erro ao analisar arquivo: {str(e)}"
            }
