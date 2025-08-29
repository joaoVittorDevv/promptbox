"""
Sidebar da aplicação PromptBox.
Exibe lista de prompts para navegação e seleção.
"""

from typing import Optional, List
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QListWidget, QListWidgetItem, 
    QLabel, QHBoxLayout, QFrame, QPushButton, QMessageBox,
    QSizePolicy
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QIcon, QFont

from promptbox.database.engine import get_engine, get_session
from promptbox.database.crud import PromptCRUD, TagCRUD
from promptbox.models.prompt import Prompt


class Sidebar(QWidget):
    """
    Sidebar com lista de prompts para navegação.
    
    Funcionalidades:
    - Lista todos os prompts disponíveis
    - Mostra título + primeiras 3 tags
    - Permite seleção de prompt para edição
    - Item compacto com preview
    - Botão para criar novo prompt
    """
    
    # Sinais
    prompt_selected = Signal(int)  # Emite ID do prompt selecionado
    prompt_deleted = Signal(int)   # Emite ID do prompt deletado
    new_prompt_requested = Signal()  # Emite quando solicita novo prompt
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.prompts: List[Prompt] = []
        self.current_prompt_id: Optional[int] = None
        
        self.init_ui()
        self.load_prompts()
    
    def init_ui(self) -> None:
        """Inicializa a interface da sidebar."""
        # Configurações do widget principal
        self.setObjectName("sidebar")
        self.setProperty("class", "sidebar")
        
        # Define largura fixa para a sidebar (aumentada)
        self.setFixedWidth(300)
        
        # Layout principal
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 8, 6, 8)  # Menos margem lateral
        layout.setSpacing(8)
        
        # Header com título e botão novo
        header_layout = QHBoxLayout()
        
        # Título
        title_label = QLabel("Prompts")
        title_label.setProperty("class", "section-header")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(12)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Botão Novo Prompt
        self.new_prompt_button = QPushButton("➕")
        self.new_prompt_button.setFixedSize(28, 28)
        self.new_prompt_button.setToolTip("Criar novo prompt (Ctrl+N)")
        self.new_prompt_button.setStyleSheet("""
            QPushButton { 
                background-color: #10a37f;
                color: white;
                border-radius: 14px;
                font-weight: bold;
                font-size: 16px;
            }
            QPushButton:hover { 
                background-color: #0d8a6b;
            }
            QPushButton:pressed { 
                background-color: #0a6b52;
            }
        """)
        header_layout.addWidget(self.new_prompt_button)
        
        layout.addLayout(header_layout)
        
        # Lista de prompts
        self.prompt_list = QListWidget()
        self.prompt_list.setAlternatingRowColors(True)
        self.prompt_list.setSpacing(4)  # Espaçamento entre itens
        self.prompt_list.setVerticalScrollMode(QListWidget.ScrollMode.ScrollPerPixel)
        self.prompt_list.itemClicked.connect(self.on_prompt_clicked)
        layout.addWidget(self.prompt_list)
        
        # Botão refresh (opcional)
        refresh_layout = QHBoxLayout()
        
        self.refresh_button = QPushButton("↻")
        self.refresh_button.setMaximumWidth(30)
        self.refresh_button.setToolTip("Atualizar lista")
        self.refresh_button.clicked.connect(self.load_prompts)
        refresh_layout.addWidget(self.refresh_button)
        
        refresh_layout.addStretch()
        layout.addLayout(refresh_layout)
        
        # Conecta sinal do botão novo prompt (sempre conectado)
        self.new_prompt_button.clicked.connect(self.on_new_prompt_requested)
    
    def load_prompts(self) -> None:
        """Carrega prompts do banco de dados."""
        try:
            engine = get_engine()
            
            with next(get_session(engine)) as session:
                # Busca todos os prompts ordenados por data de atualização
                prompts = PromptCRUD.get_all(session, limit=1000)  # Limite alto para pegar todos
                self.prompts = prompts
                
            self.populate_prompt_list()
            
        except Exception as e:
            print(f"Erro ao carregar prompts: {e}")
    
    def populate_prompt_list(self) -> None:
        """Popula a lista de prompts na interface."""
        self.prompt_list.clear()
        
        if not self.prompts:
            # Item vazio se não há prompts
            empty_item = QListWidgetItem("Nenhum prompt encontrado")
            empty_item.setData(Qt.ItemDataRole.UserRole, None)
            empty_font = QFont()
            empty_font.setItalic(True)
            empty_item.setFont(empty_font)
            self.prompt_list.addItem(empty_item)
            return
        
        # Adiciona prompts
        for prompt in self.prompts:
            prompt_widget = PromptSidebarItem(prompt)
            
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, prompt.id)
            # Define tamanho correto para o item
            item.setSizeHint(prompt_widget.size())
            
            self.prompt_list.addItem(item)
            self.prompt_list.setItemWidget(item, prompt_widget)
            
                    # Conecta sinais do widget
        prompt_widget.delete_requested.connect(self.on_prompt_delete)
    
    def on_prompt_clicked(self, item: QListWidgetItem) -> None:
        """Handle clique em prompt."""
        if item is None:
            return
            
        prompt_id = item.data(Qt.ItemDataRole.UserRole)
        if prompt_id is None:
            return
            
        self.current_prompt_id = prompt_id
        
        # Emite sinal
        self.prompt_selected.emit(prompt_id)
    
    def on_prompt_delete(self, prompt_id: int) -> None:
        """Handle solicitação de deletar prompt."""
        self.prompt_deleted.emit(prompt_id)
        self.load_prompts()  # Recarrega lista
    
    def refresh_prompts(self) -> None:
        """Atualiza lista de prompts."""
        current_selection = self.current_prompt_id
        self.load_prompts()
        
        # Tenta manter seleção atual
        if current_selection is not None:
            self.select_prompt_by_id(current_selection)
    
    def select_prompt_by_id(self, prompt_id: int) -> None:
        """Seleciona prompt por ID."""
        for i in range(self.prompt_list.count()):
            item = self.prompt_list.item(i)
            if item and item.data(Qt.ItemDataRole.UserRole) == prompt_id:
                self.prompt_list.setCurrentRow(i)
                self.current_prompt_id = prompt_id
                break
    
    def filter_prompts(self, search_text: str) -> None:
        """Filtra prompts por texto de busca."""
        if not search_text.strip():
            self.load_prompts()
            return
            
        try:
            engine = get_engine()
            
            with next(get_session(engine)) as session:
                # Busca prompts que contenham o texto
                prompts = PromptCRUD.search(session, search_text, limit=1000)
                self.prompts = prompts
                
            self.populate_prompt_list()
            
        except Exception as e:
            print(f"Erro ao filtrar prompts: {e}")
    
    def on_new_prompt_requested(self) -> None:
        """Handle clique no botão novo prompt."""
        self.new_prompt_requested.emit()


class PromptSidebarItem(QWidget):
    """
    Item compacto de prompt para exibição na sidebar.
    Mostra título e até 3 tags.
    """
    
    delete_requested = Signal(int)  # Emite ID do prompt
    
    def __init__(self, prompt: Prompt, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.prompt = prompt
        self.init_ui()
        
    def init_ui(self) -> None:
        """Inicializa a interface do item."""
        # Define tamanho fixo para se ajustar à sidebar
        self.setFixedHeight(78)  # Altura otimizada
        self.setFixedWidth(288)  # Largura fixa para caber na sidebar (300-12 de margem)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 5, 16, 5)  # Ainda mais margem direita
        layout.setSpacing(3)  # Espaçamento otimizado
        
        # Header com título e botão delete
        header_layout = QHBoxLayout()
        header_layout.setSpacing(6)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        # Título (truncado para caber na largura fixa)
        title = self.prompt.title
        if len(title) > 26:  # Pode mostrar mais caracteres agora
            title = title[:23] + "..."
            
        title_label = QLabel(title)
        title_label.setProperty("class", "title")
        title_label.setWordWrap(False)
        title_label.setToolTip(self.prompt.title)  # Tooltip com título completo
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(9)
        title_label.setFont(title_font)
        # Define largura máxima para o título deixar espaço pro botão
        title_label.setMaximumWidth(200)  # Mais largura disponível com sidebar maior
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Botão deletar (visível e funcional)
        delete_btn = QPushButton("×")
        delete_btn.setFixedSize(20, 20)  # Tamanho um pouco maior
        delete_btn.setProperty("class", "small")
        delete_btn.setToolTip("Deletar prompt")
        delete_btn.clicked.connect(self.request_delete)
        # Estilo para maior visibilidade
        delete_btn.setStyleSheet("""
            QPushButton { 
                min-width: 20px; 
                min-height: 20px;
                padding: 2px;
                border-radius: 10px;
                background-color: rgba(244, 67, 54, 0.7);
                color: white;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover { 
                background-color: rgba(244, 67, 54, 0.9);
            }
            QPushButton:pressed { 
                background-color: rgba(244, 67, 54, 1.0);
            }
        """)
        header_layout.addWidget(delete_btn)
        
        layout.addLayout(header_layout)
        
        # Tags (máximo 3)
        self.load_and_display_tags(layout)
        
        # Força update do tamanho
        self.updateGeometry()
        
    def load_and_display_tags(self, layout: QVBoxLayout) -> None:
        """Carrega e exibe as tags do prompt."""
        try:
            engine = get_engine()
            
            with next(get_session(engine)) as session:
                tags = TagCRUD.get_prompt_tags(session, self.prompt.id)
                
                if tags:
                    tags_layout = QHBoxLayout()
                    tags_layout.setSpacing(2)
                    tags_layout.setContentsMargins(0, 3, 0, 2)  # Espaço ajustado para tags
                    
                    # Mostra máximo 3 tags
                    for i, tag in enumerate(tags[:3]):
                        tag_label = QLabel(f"#{tag.name}")
                        tag_label.setProperty("class", "tag")
                        
                        # Trunca tag se muito longa
                        tag_name = tag.name
                        if len(tag_name) > 8:
                            tag_name = tag_name[:8] + "…"
                            tag_label.setText(f"#{tag_name}")
                            tag_label.setToolTip(f"#{tag.name}")
                        
                        tag_label.setMaximumWidth(70)  # Mais largura disponível
                        tag_label.setMaximumHeight(18)  # Altura otimizada para tags
                        tags_layout.addWidget(tag_label)
                    
                    # Se há mais tags, mostra "..."
                    if len(tags) > 3:
                        more_label = QLabel(f"…+{len(tags) - 3}")
                        more_label.setProperty("class", "count")
                        more_label.setMaximumWidth(30)
                        more_label.setToolTip(f"Mais {len(tags) - 3} tags")
                        tags_layout.addWidget(more_label)
                    
                    tags_layout.addStretch()
                    layout.addLayout(tags_layout)
        
        except Exception as e:
            print(f"Erro ao carregar tags do prompt {self.prompt.id}: {e}")
    
    def request_delete(self) -> None:
        """Solicita deletar este prompt."""
        reply = QMessageBox.question(
            self,
            "Confirmar Exclusão",
            f"Tem certeza que deseja deletar o prompt '{self.prompt.title}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                engine = get_engine()
                
                with next(get_session(engine)) as session:
                    PromptCRUD.delete(session, self.prompt.id)
                
                self.delete_requested.emit(self.prompt.id)
                
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao deletar prompt: {str(e)}")