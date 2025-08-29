"""
Ponto de entrada principal da aplicação PromptBox.
Configura e inicia a aplicação PySide6.
"""

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

from promptbox.ui.main_window import MainWindow
from promptbox.utils.constants import APP_NAME
from promptbox.utils.helpers import setup_app_directory
from promptbox.utils.theme import theme_manager


def setup_application() -> QApplication:
    """
    Configura a aplicação PySide6 com propriedades básicas.
    
    Returns:
        QApplication: Instância configurada da aplicação
    """
    app = QApplication(sys.argv)
    
    # Configurações da aplicação
    app.setOrganizationName("PromptBox")
    app.setOrganizationDomain("promptbox.local")
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion("0.1.0")
    
    # Permite alta resolução em monitores HiDPI
    app.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    
    return app


def main() -> int:
    """
    Função principal da aplicação.
    
    Returns:
        int: Código de saída da aplicação
    """
    try:
        # Configura diretórios da aplicação
        setup_app_directory()
        
        # Cria e configura a aplicação Qt
        app = setup_application()
        
        # Aplica tema escuro
        theme_manager.setup_theme_on_startup(app)
        
        # Cria e exibe a janela principal  
        main_window = MainWindow()
        main_window.show()
        
        # Executa o loop principal da aplicação
        return app.exec()
        
    except Exception as e:
        print(f"Erro ao inicializar PromptBox: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
