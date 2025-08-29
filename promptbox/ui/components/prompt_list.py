"""
Lista de prompts com visualização em cartões.
Exibe prompts com título, preview e tags.
"""

from typing import List, Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QListWidget, QListWidgetItem,
    QLabel, QHBoxLayout, QFrame, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt, Signal, QSize, QTimer
from PySide6.QtGui import QFont

from promptbox.database.engine import get_session_from_global_engine
from promptbox.database.crud import PromptCRUD, TagCRUD
from promptbox.models.prompt import Prompt


class PromptListItem(QWidget):
    """
    Widget customizado para item da lista de prompts.
    Mostra título, preview do conteúdo e tags.
    """
    
    def __init__(self, prompt: Prompt, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.prompt = prompt
        self.init_ui()
    
    def init_ui(self) -> None:
        """Inicializa a interface do item."""
        # Layout principal vertical
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)
        
        # Cabeçalho com título e data
        header_layout = QHBoxLayout()
        
        # Título do prompt
        title_label = QLabel(self.prompt.title)
        title_label.setProperty("class", "title")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(11)
        title_label.setFont(title_font)
        title_label.setWordWrap(False)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Data de atualização
        date_str = self.prompt.updated_at.strftime("%d/%m/%y")
        date_label = QLabel(date_str)
        date_label.setProperty("class", "date")
        header_layout.addWidget(date_label)
        
        layout.addLayout(header_layout)
        
        # Preview do conteúdo
        preview_text = self.get_preview_text(self.prompt.body, max_length=100)
        if preview_text:
            preview_label = QLabel(preview_text)
            preview_label.setProperty("class", "preview")
            preview_label.setWordWrap(True)
            preview_label.setMaximumHeight(50)  # Limita altura
            layout.addWidget(preview_label)
        
        # Tags (se houver)
        self.load_and_display_tags(layout)
        
        # Linha separadora
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet("color: #e0e0e0;")
        layout.addWidget(separator)
    
    def get_preview_text(self, text: str, max_length: int = 100) -> str:
        """
        Gera preview do texto limitando o tamanho.
        
        Args:
            text: Texto original
            max_length: Tamanho máximo do preview
            
        Returns:
            str: Texto preview
        """
        if not text:
            return ""
        
        # Remove quebras de linha e espaços extras
        clean_text = " ".join(text.split())
        
        if len(clean_text) <= max_length:
            return clean_text
        
        # Trunca e adiciona reticências
        return clean_text[:max_length].rstrip() + "..."
    
    def load_and_display_tags(self, layout: QVBoxLayout) -> None:
        """Carrega e exibe tags do prompt."""
        try:
            with next(get_session_from_global_engine()) as session:
                tags = TagCRUD.get_prompt_tags(session, self.prompt.id)
                
                if tags:
                    tags_layout = QHBoxLayout()
                    tags_layout.setSpacing(4)
                    
                    # Adiciona cada tag como label
                    for tag in tags[:5]:  # Máximo 5 tags visíveis
                        tag_label = QLabel(f"#{tag.name}")
                        tag_label.setProperty("class", "tag")
                        tags_layout.addWidget(tag_label)
                    
                    # Se há mais tags, mostra contador
                    if len(tags) > 5:
                        more_label = QLabel(f"+{len(tags) - 5}")
                        more_label.setStyleSheet("""
                            color: gray;
                            font-size: 9pt;
                            font-style: italic;
                        """)
                        tags_layout.addWidget(more_label)
                    
                    tags_layout.addStretch()
                    layout.addLayout(tags_layout)
        
        except Exception as e:
            print(f"Erro ao carregar tags do prompt {self.prompt.id}: {e}")


class PromptList(QWidget):
    """
    Lista de prompts com busca e filtros.
    
    Funcionalidades:
    - Carrega prompts do banco
    - Filtragem por tag
    - Busca por texto
    - Seleção de prompt
    - Atualização automática
    """
    
    # Signal emitido quando um prompt é selecionado
    prompt_selected = Signal(int)  # prompt_id
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.current_tag_id: Optional[int] = None
        self.current_search: str = ""
        self.prompts: List[Prompt] = []
        
        self.init_ui()
        self.load_prompts()
    
    def init_ui(self) -> None:
        """Inicializa a interface da lista."""
        # Layout principal
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header com título e contador
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(12, 8, 12, 4)
        
        self.title_label = QLabel("Prompts")
        self.title_label.setProperty("class", "section-header")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(12)
        self.title_label.setFont(title_font)
        header_layout.addWidget(self.title_label)
        
        header_layout.addStretch()
        
        self.count_label = QLabel("0 prompts")
        self.count_label.setProperty("class", "count")
        header_layout.addWidget(self.count_label)
        
        layout.addLayout(header_layout)
        
        # Lista de prompts
        self.prompt_list_widget = QListWidget()
        self.prompt_list_widget.setAlternatingRowColors(False)
        self.prompt_list_widget.setSpacing(0)
        self.prompt_list_widget.itemClicked.connect(self.on_item_clicked)
        layout.addWidget(self.prompt_list_widget)
        
        # Configurações da lista
        self.prompt_list_widget.setVerticalScrollMode(
            QListWidget.ScrollMode.ScrollPerPixel
        )
    
    def load_prompts(self, tag_id: Optional[int] = None, search_text: str = "") -> None:
        """
        Carrega prompts do banco de dados.
        
        Args:
            tag_id: ID da tag para filtrar (None = todos)
            search_text: Texto para busca
        """
        try:
            with next(get_session_from_global_engine()) as session:
                # Escolhe método baseado nos filtros
                if search_text:
                    # Busca por texto tem prioridade
                    prompts = PromptCRUD.search(session, search_text)
                elif tag_id and tag_id > 0:
                    # Filtra por tag específica
                    prompts = PromptCRUD.get_by_tag(session, tag_id)
                else:
                    # Todos os prompts
                    prompts = PromptCRUD.get_all(session)
                
                self.prompts = prompts
                self.update_display()
        
        except Exception as e:
            print(f"Erro ao carregar prompts: {e}")
            self.prompts = []
            self.update_display()
    
    def update_display(self) -> None:
        """Atualiza a exibição da lista."""
        # Limpa lista atual
        self.prompt_list_widget.clear()
        
        # Atualiza contador
        count = len(self.prompts)
        self.count_label.setText(f"{count} prompt{'s' if count != 1 else ''}")
        
        # Atualiza título baseado no filtro
        if self.current_search:
            self.title_label.setText(f"Busca: \"{self.current_search[:30]}\"")
        elif self.current_tag_id and self.current_tag_id > 0:
            self.title_label.setText("Prompts Filtrados")
        else:
            self.title_label.setText("Todos os Prompts")
        
        # Adiciona prompts à lista
        for prompt in self.prompts:
            # Cria widget customizado para o item
            item_widget = PromptListItem(prompt)
            
            # Cria item da lista
            list_item = QListWidgetItem()
            list_item.setData(Qt.ItemDataRole.UserRole, prompt.id)
            
            # Define tamanho baseado no conteúdo do widget
            size_hint = item_widget.sizeHint()
            list_item.setSizeHint(QSize(size_hint.width(), max(80, size_hint.height())))
            
            # Adiciona à lista
            self.prompt_list_widget.addItem(list_item)
            self.prompt_list_widget.setItemWidget(list_item, item_widget)
        
        # Se não há prompts, mostra mensagem
        if not self.prompts:
            self.show_empty_state()
    
    def show_empty_state(self) -> None:
        """Mostra estado vazio quando não há prompts."""
        empty_item = QListWidgetItem()
        empty_widget = QLabel("Nenhum prompt encontrado")
        empty_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_widget.setStyleSheet("""
            color: gray;
            font-size: 14pt;
            font-style: italic;
            padding: 40px;
        """)
        
        empty_item.setSizeHint(QSize(0, 100))
        
        self.prompt_list_widget.addItem(empty_item)
        self.prompt_list_widget.setItemWidget(empty_item, empty_widget)
    
    def on_item_clicked(self, item: QListWidgetItem) -> None:
        """Callback quando um item é clicado."""
        prompt_id = item.data(Qt.ItemDataRole.UserRole)
        if prompt_id:
            self.prompt_selected.emit(prompt_id)
    
    def filter_by_tag(self, tag_id: int) -> None:
        """
        Filtra prompts por tag.
        
        Args:
            tag_id: ID da tag (0 = todos)
        """
        self.current_tag_id = tag_id if tag_id > 0 else None
        self.current_search = ""  # Limpa busca ao filtrar por tag
        self.load_prompts(tag_id=self.current_tag_id)
    
    def search_prompts(self, search_text: str) -> None:
        """
        Busca prompts por texto.
        
        Args:
            search_text: Texto para buscar
        """
        self.current_search = search_text.strip()
        self.current_tag_id = None  # Limpa filtro de tag ao buscar
        self.load_prompts(search_text=self.current_search)
    
    def refresh_prompts(self) -> None:
        """Recarrega a lista de prompts mantendo filtros atuais."""
        self.load_prompts(
            tag_id=self.current_tag_id,
            search_text=self.current_search
        )
    
    def get_selected_prompt_id(self) -> Optional[int]:
        """Retorna ID do prompt selecionado."""
        current_item = self.prompt_list_widget.currentItem()
        if current_item:
            return current_item.data(Qt.ItemDataRole.UserRole)
        return None
