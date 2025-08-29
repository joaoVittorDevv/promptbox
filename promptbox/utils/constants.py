"""
Constantes da aplicação PromptBox.
Centraliza configurações e valores fixos do sistema.
"""

from pathlib import Path

# Informações da aplicação
APP_NAME = "PromptBox"
APP_VERSION = "0.1.0"
APP_AUTHOR = "PromptBox Developer"

# Nomes de arquivos e diretórios
DB_NAME = "promptbox.db"
CONFIG_DIR_NAME = ".promptbox"
DESKTOP_FILE_NAME = "promptbox.desktop"

# Caminhos do sistema
HOME_DIR = Path.home()
CONFIG_DIR = HOME_DIR / CONFIG_DIR_NAME
DB_PATH = CONFIG_DIR / DB_NAME
AUTOSTART_DIR = HOME_DIR / ".config" / "autostart"
DESKTOP_FILE_PATH = AUTOSTART_DIR / DESKTOP_FILE_NAME

# Configurações de UI
WINDOW_MIN_WIDTH = 900
WINDOW_MIN_HEIGHT = 600
WINDOW_DEFAULT_WIDTH = 1200
WINDOW_DEFAULT_HEIGHT = 800

# Tags padrões do sistema
DEFAULT_TAGS = [
    "Geral",
    "Programação", 
    "Escrita",
    "Análise",
    "Criatividade"
]

# Formatos de exportação suportados
EXPORT_FORMATS = ["json", "yaml"]
