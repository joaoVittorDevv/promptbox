"""
Funções auxiliares para configuração e utilitários gerais.
Funcionalidades transversais do sistema.
"""

import os
import stat
from pathlib import Path
from typing import Optional

from promptbox.utils.constants import (
    CONFIG_DIR, AUTOSTART_DIR, DESKTOP_FILE_PATH, 
    APP_NAME, APP_VERSION
)


def setup_app_directory() -> None:
    """
    Cria os diretórios necessários para o funcionamento da aplicação.
    Inclui diretório de configuração e autostart.
    """
    try:
        # Cria diretório de configuração
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        
        # Cria diretório de autostart
        AUTOSTART_DIR.mkdir(parents=True, exist_ok=True)
        
        print(f"Diretórios configurados em: {CONFIG_DIR}")
        
    except Exception as e:
        print(f"Erro ao criar diretórios: {e}")
        raise


def create_desktop_file(executable_path: Optional[str] = None) -> None:
    """
    Cria arquivo .desktop para autostart no Ubuntu.
    
    Args:
        executable_path: Caminho para o executável. Se None, usa o Python atual.
    """
    try:
        if executable_path is None:
            # Usa o interpretador Python atual
            import sys
            executable_path = f"{sys.executable} -m promptbox"
        
        desktop_content = f"""[Desktop Entry]
Type=Application
Version=1.0
Name={APP_NAME}
Comment=Aplicação para organização de prompts de LLMs
Exec={executable_path}
Icon=promptbox
StartupNotify=false
NoDisplay=false
Hidden=false
Terminal=false
X-GNOME-Autostart-enabled=true
Categories=Office;Utility;
Keywords=prompts;llm;ai;organizer;
"""
        
        # Escreve o arquivo .desktop
        DESKTOP_FILE_PATH.write_text(desktop_content, encoding='utf-8')
        
        # Torna o arquivo executável
        current_mode = DESKTOP_FILE_PATH.stat().st_mode
        DESKTOP_FILE_PATH.chmod(current_mode | stat.S_IEXEC)
        
        print(f"Arquivo .desktop criado em: {DESKTOP_FILE_PATH}")
        
    except Exception as e:
        print(f"Erro ao criar arquivo .desktop: {e}")
        raise


def get_app_info() -> dict[str, str]:
    """
    Retorna informações básicas da aplicação.
    
    Returns:
        dict: Dicionário com informações da aplicação
    """
    return {
        "name": APP_NAME,
        "version": APP_VERSION,
        "config_dir": str(CONFIG_DIR),
        "database_path": str(CONFIG_DIR / "promptbox.db"),
        "autostart_file": str(DESKTOP_FILE_PATH)
    }
