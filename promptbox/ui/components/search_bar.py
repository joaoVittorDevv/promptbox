"""
Barra de busca para filtrar prompts.
Busca em tempo real no título e conteúdo dos prompts.
"""

from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLineEdit, QPushButton, 
    QLabel, QFrame
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont, QKeySequence


class SearchBar(QWidget):
    """
    Barra de busca responsiva com pesquisa em tempo real.
    
    Funcionalidades:
    - Busca em tempo real com delay
    - Limpar busca
    - Atalhos de teclado
    - Indicador visual de busca ativa
    """
    
    # Signal emitido quando uma busca é solicitada
    search_requested = Signal(str)  # texto da busca
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        # Timer para busca com delay (evita muitas consultas)
        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.search_timer.timeout.connect(self.emit_search)
        self.search_delay = 300  # 300ms de delay
        
        self.init_ui()
    
    def init_ui(self) -> None:
        """Inicializa a interface da barra de busca."""
        # Layout principal horizontal
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 20)  # Margens verticais aumentadas para 90px
        layout.setSpacing(8)
        
        # Frame para dar aparência de barra unificada
        search_frame = QFrame()
        search_frame.setProperty("class", "search-frame")
        search_frame.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Sunken)
        search_frame.setLineWidth(1)
        
        frame_layout = QHBoxLayout(search_frame)
        frame_layout.setContentsMargins(8, 4, 4, 4)
        frame_layout.setSpacing(4)
        
        # Ícone/Label de busca
        search_icon = QLabel("🔍")
        search_icon.setFont(self.get_icon_font())
        frame_layout.addWidget(search_icon)
        
        # Campo de entrada
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar prompts por título ou conteúdo...")
        self.search_input.setMinimumWidth(500)  # Largura mínima do campo
        self.search_input.textChanged.connect(self.on_text_changed)
        self.search_input.returnPressed.connect(self.emit_search_immediate)
        self.search_input.setFont(self.get_input_font())
        frame_layout.addWidget(self.search_input)
        
        # Botão limpar
        self.clear_button = QPushButton("✕")
        self.clear_button.setMaximumWidth(30)
        self.clear_button.setProperty("class", "small")
        self.clear_button.setToolTip("Limpar busca (Esc)")
        self.clear_button.clicked.connect(self.clear_search)
        self.clear_button.setFont(self.get_icon_font())
        self.clear_button.setVisible(False)  # Só mostra quando há texto
        frame_layout.addWidget(self.clear_button)
        
        layout.addWidget(search_frame)
        
        # Configurações de altura fixa e largura mínima
        self.setFixedHeight(90)  # Altura aumentada para 90px
        self.setMinimumWidth(600)  # Largura mínima para melhor visibilidade
        
        # Atalhos de teclado
        self.setup_shortcuts()
    
    def get_icon_font(self) -> QFont:
        """Retorna fonte para ícones."""
        font = QFont()
        font.setPointSize(12)
        return font
    
    def get_input_font(self) -> QFont:
        """Retorna fonte para o campo de entrada."""
        font = QFont()
        font.setPointSize(11)
        return font
    
    def setup_shortcuts(self) -> None:
        """Configura atalhos de teclado."""
        # ESC para limpar busca
        self.search_input.keyPressEvent = self.handle_key_press
    
    def handle_key_press(self, event) -> None:
        """Manipula eventos de teclado customizados."""
        if event.key() == Qt.Key.Key_Escape:
            self.clear_search()
        else:
            # Chama o handler padrão
            QLineEdit.keyPressEvent(self.search_input, event)
    
    def on_text_changed(self, text: str) -> None:
        """Callback quando o texto da busca muda."""
        # Mostra/esconde botão limpar
        self.clear_button.setVisible(bool(text.strip()))
        
        # Reinicia timer de busca
        self.search_timer.stop()
        if text.strip():
            self.search_timer.start(self.search_delay)
        else:
            # Busca vazia = mostrar todos
            self.emit_search_immediate()
    
    def emit_search(self) -> None:
        """Emite sinal de busca com o texto atual."""
        text = self.search_input.text().strip()
        self.search_requested.emit(text)
    
    def emit_search_immediate(self) -> None:
        """Emite busca imediatamente (sem delay)."""
        self.search_timer.stop()
        self.emit_search()
    
    def clear_search(self) -> None:
        """Limpa o campo de busca."""
        self.search_input.clear()
        self.search_input.setFocus()
    
    def focus_search(self) -> None:
        """Coloca foco no campo de busca."""
        self.search_input.setFocus()
        self.search_input.selectAll()
    
    def get_current_search(self) -> str:
        """Retorna o texto de busca atual."""
        return self.search_input.text().strip()
    
    def set_search_text(self, text: str) -> None:
        """Define o texto de busca programaticamente."""
        self.search_input.setText(text)
        if text.strip():
            self.emit_search_immediate()
