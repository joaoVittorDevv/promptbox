"""
Editor de prompts com título, conteúdo e tags.
Interface para criar e editar prompts.
"""

from typing import List, Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QTextEdit,
    QLabel, QPushButton, QFrame, QMessageBox, QSizePolicy
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont, QTextCursor

from promptbox.database.engine import get_session_from_global_engine
from promptbox.database.crud import PromptCRUD, TagCRUD
from promptbox.models.prompt import PromptCreate, PromptUpdate


class TagsEditor(QWidget):
    """
    Editor de tags com autocomplete e adição dinâmica.
    Permite adicionar/remover tags facilmente.
    """
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.tags: List[str] = []
        self.init_ui()
    
    def init_ui(self) -> None:
        """Inicializa a interface do editor de tags."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        
        # Campo de entrada para nova tag
        self.tag_input = QLineEdit()
        self.tag_input.setPlaceholderText("Adicionar tag... (pressione Enter)")
        self.tag_input.returnPressed.connect(self.add_tag)
        layout.addWidget(self.tag_input)
        
        # Área de tags existentes
        self.tags_container = QFrame()
        self.tags_layout = QHBoxLayout(self.tags_container)
        self.tags_layout.setContentsMargins(4, 4, 4, 4)
        self.tags_layout.setSpacing(4)
        self.tags_layout.addStretch()  # Para alinhar tags à esquerda
        
        layout.addWidget(self.tags_container)
    
    def add_tag(self) -> None:
        """Adiciona uma nova tag."""
        tag_text = self.tag_input.text().strip().lower()
        
        if tag_text and tag_text not in self.tags:
            self.tags.append(tag_text)
            self.refresh_tags_display()
            self.tag_input.clear()
    
    def remove_tag(self, tag_text: str) -> None:
        """Remove uma tag."""
        if tag_text in self.tags:
            self.tags.remove(tag_text)
            self.refresh_tags_display()
    
    def refresh_tags_display(self) -> None:
        """Atualiza a exibição das tags."""
        # Remove widgets antigos (exceto stretch)
        while self.tags_layout.count() > 1:
            child = self.tags_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Adiciona tags atuais
        for tag in self.tags:
            tag_widget = self.create_tag_widget(tag)
            self.tags_layout.insertWidget(self.tags_layout.count() - 1, tag_widget)
    
    def create_tag_widget(self, tag_text: str) -> QWidget:
        """Cria widget visual para uma tag."""
        container = QFrame()
        container.setObjectName("tag_widget")
        
        layout = QHBoxLayout(container)
        layout.setContentsMargins(8, 4, 4, 4)
        layout.setSpacing(4)
        
        # Texto da tag
        label = QLabel(f"#{tag_text}")
        label.setProperty("class", "tag")
        layout.addWidget(label)
        
        # Botão remover
        remove_btn = QPushButton("×")
        remove_btn.setMaximumSize(16, 16)
        remove_btn.setProperty("class", "small")
        remove_btn.clicked.connect(lambda: self.remove_tag(tag_text))
        layout.addWidget(remove_btn)
        
        return container
    
    def set_tags(self, tags: List[str]) -> None:
        """Define tags programaticamente."""
        self.tags = [tag.strip().lower() for tag in tags if tag.strip()]
        self.refresh_tags_display()
    
    def get_tags(self) -> List[str]:
        """Retorna lista de tags atuais."""
        return self.tags.copy()


class PromptEditor(QWidget):
    """
    Editor completo de prompts.
    
    Funcionalidades:
    - Título editável
    - Conteúdo com editor de texto rico
    - Tags com interface dinâmica
    - Salvar/Cancelar
    - Detecção de alterações
    """
    
    # Signal emitido quando um prompt é salvo
    prompt_saved = Signal()
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.current_prompt_id: Optional[int] = None
        self.has_changes: bool = False
        
        # Timer para auto-save
        self.autosave_timer = QTimer()
        self.autosave_timer.setSingleShot(True)
        self.autosave_timer.timeout.connect(self.auto_save)
        
        self.init_ui()
        self.new_prompt()  # Inicia com novo prompt
    
    def init_ui(self) -> None:
        """Inicializa a interface do editor."""
        # Layout principal
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        # Header com título
        header_layout = QHBoxLayout()
        
        self.editor_title = QLabel("Novo Prompt")
        self.editor_title.setProperty("class", "section-header")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(12)
        self.editor_title.setFont(title_font)
        header_layout.addWidget(self.editor_title)
        
        header_layout.addStretch()
        
        # Indicador de alterações
        self.changes_indicator = QLabel("")
        self.changes_indicator.setProperty("class", "changes")
        header_layout.addWidget(self.changes_indicator)
        
        layout.addLayout(header_layout)
        
        # Campo título do prompt
        title_label = QLabel("Título:")
        title_label.setFont(QFont())
        layout.addWidget(title_label)
        
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Digite o título do prompt...")
        self.title_input.textChanged.connect(self.on_content_changed)
        layout.addWidget(self.title_input)
        
        # Campo conteúdo
        content_label = QLabel("Conteúdo:")
        layout.addWidget(content_label)
        
        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("Digite o conteúdo do prompt...")
        self.content_edit.textChanged.connect(self.on_content_changed)
        
        # Configurações do editor de texto
        content_font = QFont("Monaco", 11)  # Fonte monospace
        if not content_font.exactMatch():
            content_font = QFont("Courier New", 11)
        self.content_edit.setFont(content_font)
        
        # Define altura mínima
        self.content_edit.setMinimumHeight(200)
        layout.addWidget(self.content_edit)
        
        # Editor de tags
        tags_label = QLabel("Tags:")
        layout.addWidget(tags_label)
        
        self.tags_editor = TagsEditor()
        layout.addWidget(self.tags_editor)
        
        # Botões de ação
        buttons_layout = QHBoxLayout()
        
        self.save_button = QPushButton("💾 Salvar")
        self.save_button.clicked.connect(self.save_prompt)
        self.save_button.setDefault(True)  # Botão padrão
        buttons_layout.addWidget(self.save_button)
        
        self.cancel_button = QPushButton("❌ Cancelar")
        self.cancel_button.setProperty("class", "secondary")
        self.cancel_button.clicked.connect(self.cancel_changes)
        buttons_layout.addWidget(self.cancel_button)
        
        buttons_layout.addStretch()
        
        layout.addLayout(buttons_layout)
        
        # Configura política de tamanho
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
    
    def on_content_changed(self) -> None:
        """Callback quando conteúdo é alterado."""
        self.has_changes = True
        self.update_changes_indicator()
        
        # Agenda auto-save se não for novo prompt
        if self.current_prompt_id:
            self.autosave_timer.start(2000)  # 2 segundos
    
    def update_changes_indicator(self) -> None:
        """Atualiza indicador visual de alterações."""
        if self.has_changes:
            self.changes_indicator.setText("● Não salvo")
        else:
            self.changes_indicator.setText("")
    
    def new_prompt(self) -> None:
        """Prepara editor para novo prompt."""
        self.current_prompt_id = None
        self.has_changes = False
        
        # Limpa campos
        self.title_input.clear()
        self.content_edit.clear()
        self.tags_editor.set_tags([])
        
        # Atualiza interface
        self.editor_title.setText("Novo Prompt")
        self.update_changes_indicator()
        
        # Foco no título
        self.title_input.setFocus()
    
    def load_prompt(self, prompt_id: int) -> None:
        """
        Carrega um prompt para edição.
        
        Args:
            prompt_id: ID do prompt a carregar
        """
        try:
            with next(get_session_from_global_engine()) as session:
                # Busca o prompt
                prompt = PromptCRUD.get_by_id(session, prompt_id)
                if not prompt:
                    QMessageBox.warning(self, "Erro", "Prompt não encontrado!")
                    return
                
                # Carrega tags do prompt
                tags = TagCRUD.get_prompt_tags(session, prompt_id)
                tag_names = [tag.name for tag in tags]
                
                # Preenche campos
                self.current_prompt_id = prompt_id
                self.title_input.setText(prompt.title)
                self.content_edit.setText(prompt.body)
                self.tags_editor.set_tags(tag_names)
                
                # Atualiza interface
                self.editor_title.setText(f"Editando: {prompt.title[:30]}...")
                self.has_changes = False
                self.update_changes_indicator()
        
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao carregar prompt: {e}")
    
    def save_prompt(self) -> None:
        """Salva o prompt atual."""
        # Validação básica
        title = self.title_input.text().strip()
        if not title:
            QMessageBox.warning(self, "Validação", "O título é obrigatório!")
            self.title_input.setFocus()
            return
        
        content = self.content_edit.toPlainText().strip()
        if not content:
            QMessageBox.warning(self, "Validação", "O conteúdo é obrigatório!")
            self.content_edit.setFocus()
            return
        
        try:
            with next(get_session_from_global_engine()) as session:
                tags = self.tags_editor.get_tags()
                
                if self.current_prompt_id:
                    # Atualiza prompt existente
                    update_data = PromptUpdate(
                        title=title,
                        body=content
                    )
                    updated_prompt = PromptCRUD.update(session, self.current_prompt_id, update_data)
                    
                    # Atualiza tags
                    TagCRUD.associate_tags_to_prompt(session, self.current_prompt_id, tags)
                    
                    if updated_prompt:
                        self.has_changes = False
                        self.update_changes_indicator()
                        self.prompt_saved.emit()
                        QMessageBox.information(self, "Sucesso", "Prompt atualizado com sucesso!")
                    else:
                        QMessageBox.warning(self, "Erro", "Erro ao atualizar prompt!")
                
                else:
                    # Cria novo prompt
                    create_data = PromptCreate(
                        title=title,
                        body=content
                    )
                    new_prompt = PromptCRUD.create(session, create_data, tags)
                    
                    # Carrega o prompt criado
                    self.current_prompt_id = new_prompt.id
                    self.editor_title.setText(f"Editando: {title[:30]}...")
                    self.has_changes = False
                    self.update_changes_indicator()
                    self.prompt_saved.emit()
                    
                    QMessageBox.information(self, "Sucesso", "Prompt criado com sucesso!")
        
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao salvar prompt: {e}")
    
    def auto_save(self) -> None:
        """Salva automaticamente se há alterações."""
        if self.has_changes and self.current_prompt_id:
            self.save_prompt()
    
    def cancel_changes(self) -> None:
        """Cancela alterações e recarrega prompt atual ou limpa editor."""
        if self.current_prompt_id:
            self.load_prompt(self.current_prompt_id)
        else:
            self.new_prompt()
    

    
    def has_unsaved_changes(self) -> bool:
        """Verifica se há alterações não salvas."""
        return self.has_changes
