"""
Utilitários auxiliares e funções de apoio.
Funcionalidades transversais ao sistema.
"""

from .constants import APP_NAME, DB_NAME, CONFIG_DIR
from .helpers import setup_app_directory, create_desktop_file

__all__ = [
    "APP_NAME", "DB_NAME", "CONFIG_DIR",
    "setup_app_directory", "create_desktop_file"
]
