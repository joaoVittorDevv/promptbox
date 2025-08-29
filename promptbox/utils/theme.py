"""
Gerenciamento de temas da aplicação PromptBox.
Aplica estilos QSS e gerencia aparência visual.
"""

from pathlib import Path
from typing import Optional
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QFile, QTextStream

from promptbox.utils.constants import CONFIG_DIR


class ThemeManager:
    """
    Gerenciador de temas da aplicação.
    
    Funcionalidades:
    - Carregamento de arquivos QSS
    - Aplicação de temas
    - Salvamento de preferências
    """
    
    DARK_THEME = "dark"
    LIGHT_THEME = "light"
    
    def __init__(self):
        self.current_theme = self.DARK_THEME
        self.themes_dir = Path(__file__).parent.parent.parent / "resources" / "themes"
        self.config_file = CONFIG_DIR / "theme_config.txt"
    
    def load_theme_file(self, theme_name: str) -> Optional[str]:
        """
        Carrega arquivo QSS de tema.
        
        Args:
            theme_name: Nome do tema (dark, light)
            
        Returns:
            str: Conteúdo do arquivo QSS ou None se não encontrar
        """
        theme_file = self.themes_dir / f"{theme_name}_theme.qss"
        
        if not theme_file.exists():
            print(f"Arquivo de tema não encontrado: {theme_file}")
            return None
        
        try:
            with open(theme_file, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            print(f"Erro ao carregar tema {theme_name}: {e}")
            return None
    
    def apply_theme(self, app: QApplication, theme_name: str = None) -> bool:
        """
        Aplica tema à aplicação.
        
        Args:
            app: Instância da aplicação Qt
            theme_name: Nome do tema (se None, usa atual)
            
        Returns:
            bool: True se aplicado com sucesso
        """
        if theme_name is None:
            theme_name = self.current_theme
        
        # Carrega arquivo de tema
        qss_content = self.load_theme_file(theme_name)
        if qss_content is None:
            return False
        
        # Adiciona estilos customizados dinâmicos
        qss_content += self.get_dynamic_styles()
        
        # Aplica à aplicação
        app.setStyleSheet(qss_content)
        
        # Atualiza tema atual
        self.current_theme = theme_name
        
        # Salva preferência
        self.save_theme_preference(theme_name)
        
        print(f"✅ Tema '{theme_name}' aplicado com sucesso")
        return True
    
    def get_dynamic_styles(self) -> str:
        """
        Retorna estilos dinâmicos/customizados adicionais.
        
        Returns:
            str: CSS adicional
        """
        return """
        
/* ===== ESTILOS DINÂMICOS ADICIONAIS ===== */

/* Animações sutis */
QPushButton {
    transition: all 0.2s ease;
}

QLineEdit, QTextEdit {
    transition: border-color 0.2s ease;
}

/* Bordas arredondadas para cards de prompt */
QWidget[objectName="prompt_card"] {
    background-color: #1e1e1e;
    border: 1px solid #404040;
    border-radius: 8px;
    margin: 4px;
}

QWidget[objectName="prompt_card"]:hover {
    border-color: #10a37f40;
    background-color: #252525;
}

/* Styling para tags inline */
QWidget[objectName="tag_widget"] {
    background-color: #10a37f20;
    border: 1px solid #10a37f;
    border-radius: 12px;
    padding: 2px;
}

/* Efeitos de hover melhorados */
QListWidget::item[objectName="prompt_item"] {
    border-radius: 8px;
    padding: 8px;
}

QListWidget::item[objectName="prompt_item"]:hover {
    background-color: #ffffff08;
    transform: translateY(-1px);
}

/* Status indicators */
QLabel[objectName="status_indicator"] {
    border-radius: 6px;
    padding: 2px 6px;
    font-size: 10px;
    font-weight: 600;
}

/* Success state */
QLabel[objectName="status_success"] {
    background-color: #10a37f20;
    color: #10a37f;
}

/* Warning state */  
QLabel[objectName="status_warning"] {
    background-color: #ff980020;
    color: #ff9800;
}

/* Error state */
QLabel[objectName="status_error"] {
    background-color: #f4433620;
    color: #f44336;
}
        
        """
    
    def load_theme_preference(self) -> str:
        """
        Carrega preferência de tema salva.
        
        Returns:
            str: Nome do tema preferido
        """
        if self.config_file.exists():
            try:
                content = self.config_file.read_text().strip()
                if content in [self.DARK_THEME, self.LIGHT_THEME]:
                    return content
            except Exception as e:
                print(f"Erro ao carregar preferência de tema: {e}")
        
        return self.DARK_THEME  # Padrão
    
    def save_theme_preference(self, theme_name: str) -> None:
        """
        Salva preferência de tema.
        
        Args:
            theme_name: Nome do tema a salvar
        """
        try:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            self.config_file.write_text(theme_name)
        except Exception as e:
            print(f"Erro ao salvar preferência de tema: {e}")
    
    def toggle_theme(self, app: QApplication) -> str:
        """
        Alterna entre tema claro e escuro.
        
        Args:
            app: Instância da aplicação
            
        Returns:
            str: Nome do novo tema
        """
        new_theme = self.LIGHT_THEME if self.current_theme == self.DARK_THEME else self.DARK_THEME
        
        if self.apply_theme(app, new_theme):
            return new_theme
        else:
            return self.current_theme
    
    def setup_theme_on_startup(self, app: QApplication) -> None:
        """
        Configura tema na inicialização da aplicação.
        
        Args:
            app: Instância da aplicação
        """
        preferred_theme = self.load_theme_preference()
        self.apply_theme(app, preferred_theme)


# Instância global do gerenciador de temas
theme_manager = ThemeManager()
