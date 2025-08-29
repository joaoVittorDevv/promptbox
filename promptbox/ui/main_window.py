"""
Janela principal da aplicação PromptBox.
Interface responsiva e moderna usando PySide6.
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
    QSplitter, QApplication, QMenuBar, QStatusBar,
    QMessageBox, QFileDialog, QInputDialog, QProgressDialog,
    QLabel, QPushButton
)
from PySide6.QtCore import Qt, QTimer, Signal, QSize
from PySide6.QtGui import QIcon, QKeySequence, QAction

from promptbox.ui.components.sidebar import Sidebar
from promptbox.ui.components.search_bar import SearchBar  

from promptbox.ui.components.prompt_editor import PromptEditor
from promptbox.core.export_service import ExportService
from promptbox.core.import_service import ImportService
from promptbox.utils.constants import (
    WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT,
    WINDOW_DEFAULT_WIDTH, WINDOW_DEFAULT_HEIGHT,
    APP_NAME
)


class MainWindow(QMainWindow):
    """
    Janela principal responsiva da aplicação PromptBox.
    
    Layout:
    ┌─────────────────────────────────────────────────────┐
    │ Menu Bar                                            │
    ├─────────────────────────────────────────────────────┤
    │ Search Bar                                          │
    ├─────────┬─────────────────┬─────────────────────────┤
    │         │                 │                         │
    │ Sidebar │   Prompt List   │    Prompt Editor        │
    │  Tags   │                 │                         │
    │         │                 │                         │
    ├─────────┴─────────────────┴─────────────────────────┤
    │ Status Bar                                          │
    └─────────────────────────────────────────────────────┘
    """
    
    # Signals para comunicação entre componentes
    prompt_selected = Signal(int)  # ID do prompt selecionado
    tag_selected = Signal(int)     # ID da tag selecionada
    search_requested = Signal(str) # Texto de busca
    
    def __init__(self, parent: QWidget = None):
        super().__init__(parent)
        
        # Configurações básicas da janela
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.resize(WINDOW_DEFAULT_WIDTH, WINDOW_DEFAULT_HEIGHT)
        
        # Centraliza na tela
        self.center_on_screen()
        
        # Inicializa componentes
        self.init_ui()
        self.init_menu()
        self.init_status_bar()
        self.init_connections()
        
        # Timer para salvar estado da janela
        self.save_timer = QTimer()
        self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(self.save_window_state)
        
        # Serviços de import/export
        self.export_service = ExportService()
        self.import_service = ImportService()
    
    def center_on_screen(self) -> None:
        """Centraliza a janela na tela."""
        screen = QApplication.primaryScreen()
        if screen:
            screen_geometry = screen.availableGeometry()
            window_geometry = self.frameGeometry()
            
            center_point = screen_geometry.center()
            window_geometry.moveCenter(center_point)
            self.move(window_geometry.topLeft())
    
    def init_ui(self) -> None:
        """Inicializa a interface do usuário."""
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal vertical
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Barra de busca no topo
        self.search_bar = SearchBar()
        main_layout.addWidget(self.search_bar)
        
        # Splitter principal (horizontal)
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(main_splitter)
        
        # Sidebar (prompts) - largura fixa ligeiramente maior
        self.sidebar = Sidebar()
        self.sidebar.setFixedWidth(300)  # Largura aumentada para melhor responsividade
        self.sidebar.setMinimumWidth(300)
        self.sidebar.setMaximumWidth(300)
        main_splitter.addWidget(self.sidebar)
        
        # Splitter direito (vertical) para lista e editor
        right_splitter = QSplitter(Qt.Orientation.Vertical)
        main_splitter.addWidget(right_splitter)
        
        # Editor de prompt ocupa toda a área direita
        self.prompt_editor = PromptEditor()
        right_splitter.addWidget(self.prompt_editor)
        
        # Inicia oculto até selecionar um prompt
        self.prompt_editor.hide()
        
        # Configurações de splitters  
        # Sidebar: 300px fixa, resto: área de trabalho
        main_splitter.setSizes([300, 700])
        main_splitter.setChildrenCollapsible(False)
        main_splitter.setStretchFactor(0, 0)  # Sidebar não estica
        main_splitter.setStretchFactor(1, 1)  # Área direita estica
        
        # Área direita: 100% para o editor quando visível
        right_splitter.setSizes([600])
        right_splitter.setChildrenCollapsible(False)
        
        # Configurações de redimensionamento
        main_splitter.setStretchFactor(0, 0)  # Sidebar não estica
        main_splitter.setStretchFactor(1, 1)  # Área direita estica
        
        right_splitter.setStretchFactor(0, 1)  # Lista estica mais
        right_splitter.setStretchFactor(1, 1)  # Editor estica menos
    
    def init_menu(self) -> None:
        """Inicializa o menu da aplicação."""
        menubar = self.menuBar()
        
        # Menu Arquivo
        file_menu = menubar.addMenu("&Arquivo")
        
        # Novo Prompt
        new_action = QAction("&Novo Prompt", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self.new_prompt)
        file_menu.addAction(new_action)
        
        file_menu.addSeparator()
        
        # Importar
        import_action = QAction("&Importar...", self)
        import_action.setShortcut(QKeySequence("Ctrl+I"))
        import_action.triggered.connect(self.import_prompts)
        file_menu.addAction(import_action)
        
        # Exportar
        export_action = QAction("&Exportar...", self)
        export_action.setShortcut(QKeySequence("Ctrl+E"))
        export_action.triggered.connect(self.export_prompts)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        # Sair
        quit_action = QAction("&Sair", self)
        quit_action.setShortcut(QKeySequence.StandardKey.Quit)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)
        
        # Menu Editar
        edit_menu = menubar.addMenu("&Editar")
        
        # Buscar
        search_action = QAction("&Buscar", self)
        search_action.setShortcut(QKeySequence.StandardKey.Find)
        search_action.triggered.connect(self.focus_search)
        edit_menu.addAction(search_action)
        
        # Menu Visualizar
        view_menu = menubar.addMenu("&Visualizar")
        
        # Alternar Sidebar
        toggle_sidebar_action = QAction("Alternar &Sidebar", self)
        toggle_sidebar_action.setShortcut(QKeySequence("F9"))
        toggle_sidebar_action.triggered.connect(self.toggle_sidebar)
        view_menu.addAction(toggle_sidebar_action)
        
        # Menu Ajuda
        help_menu = menubar.addMenu("A&juda")
        
        # Sobre
        about_action = QAction("&Sobre", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def init_status_bar(self) -> None:
        """Inicializa a barra de status."""
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("Pronto - PromptBox carregado com sucesso", 3000)
    
    def init_connections(self) -> None:
        """Inicializa conexões entre componentes."""
        # Busca
        self.search_bar.search_requested.connect(self.on_search_changed)
        
        # Sidebar com prompts -> Editor direto
        self.sidebar.prompt_selected.connect(self.on_prompt_selected)
        self.sidebar.prompt_deleted.connect(self.on_prompt_deleted)
        self.sidebar.new_prompt_requested.connect(self.new_prompt)
        
        # Editor -> Atualizações
        self.prompt_editor.prompt_saved.connect(self.on_prompt_saved)
    
    def on_search_changed(self, search_text: str) -> None:
        """Handle mudança no texto de busca."""
        self.sidebar.filter_prompts(search_text)
        if search_text.strip():
            self.status_bar.showMessage(f"Buscando por: '{search_text}'", 3000)
        else:
            self.status_bar.showMessage("Busca limpa", 1500)
    
    def on_prompt_selected(self, prompt_id: int) -> None:
        """Handle seleção de prompt na sidebar."""
        try:
            # Mostra o editor
            self.prompt_editor.show()
            
            # Carrega o prompt
            self.prompt_editor.load_prompt(prompt_id)
            self.status_bar.showMessage("Prompt carregado para edição", 3000)
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao carregar prompt: {str(e)}")
    
    def on_prompt_deleted(self, prompt_id: int) -> None:
        """Handle exclusão de prompt."""
        self.sidebar.refresh_prompts()
        
        # Oculta o editor após deletar
        self.prompt_editor.hide()
        
        self.status_bar.showMessage("Prompt deletado", 2000)
    
    def new_prompt(self) -> None:
        """Cria um novo prompt."""
        # Mostra o editor
        self.prompt_editor.show()
        
        # Cria novo prompt
        self.prompt_editor.new_prompt()
        self.status_bar.showMessage("Criando novo prompt", 2000)
    
    def import_prompts(self) -> None:
        """Importa prompts de arquivo."""
        try:
            # Diálogo para selecionar arquivo
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Importar Prompts",
                "",
                "Arquivos Suportados (*.json *.yaml *.yml);;Arquivos JSON (*.json);;Arquivos YAML (*.yaml *.yml);;Todos os arquivos (*.*)"
            )
            
            if not file_path:
                return
            
            from pathlib import Path
            file_path = Path(file_path)
            
            # Preview do arquivo
            self.status_bar.showMessage("Analisando arquivo...", 1000)
            preview = self.import_service.preview_import_file(file_path)
            
            if "error" in preview:
                QMessageBox.critical(self, "Erro", f"Erro ao analisar arquivo:\n{preview['error']}")
                return
            
            # Confirma importação com detalhes
            stats = preview["content_stats"]
            message = f"""Arquivo: {file_path.name}
Formato: {preview["file_info"]["format"].upper()}

Conteúdo encontrado:
• {stats["total_prompts"]} prompts
• {stats["unique_tags"]} tags únicas

Deseja importar estes dados?"""
            
            reply = QMessageBox.question(
                self,
                "Confirmar Importação",
                message,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return
            
            # Escolhe modo de importação
            modes = ["Adicionar novos apenas", "Atualizar existentes", "Substituir todos os dados"]
            mode_map = ["add", "update", "replace"]
            
            mode_text, ok = QInputDialog.getItem(
                self,
                "Modo de Importação",
                "Como deseja importar os dados?",
                modes,
                0,
                False
            )
            
            if not ok:
                return
            
            mode = mode_map[modes.index(mode_text)]
            
            # Confirma se modo replace
            if mode == "replace":
                reply = QMessageBox.warning(
                    self,
                    "⚠️ Atenção",
                    "O modo 'Substituir todos' irá APAGAR todos os seus prompts atuais.\n\nTem certeza que deseja continuar?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No
                )
                
                if reply != QMessageBox.StandardButton.Yes:
                    return
            
            # Progress dialog
            progress = QProgressDialog("Importando dados...", "Cancelar", 0, 100, self)
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.setValue(10)
            
            # Executa importação
            result = self.import_service.import_from_file(file_path, mode)
            progress.setValue(100)
            progress.close()
            
            if result["success"]:
                stats = result["stats"]
                message = f"""Importação concluída com sucesso!
                
Estatísticas:
• Prompts importados: {stats["prompts_imported"]}
• Prompts atualizados: {stats["prompts_updated"]}  
• Prompts ignorados: {stats["prompts_skipped"]}
• Tags novas: {stats["tags_imported"]}
• Tags reutilizadas: {stats["tags_reused"]}"""
                
                if stats["errors"]:
                    message += f"\n• Erros: {len(stats['errors'])}"
                
                QMessageBox.information(self, "Importação Concluída", message)
                
                # Atualiza interface
                self.sidebar.refresh_prompts()
                self.status_bar.showMessage(f"Importação concluída: {stats['prompts_imported']} prompts adicionados", 5000)
                
            else:
                QMessageBox.critical(self, "Erro na Importação", f"Falha na importação:\n{result['message']}")
        
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro inesperado na importação:\n{str(e)}")
    
    def export_prompts(self) -> None:
        """Exporta prompts para arquivo."""
        try:
            # Preview dos dados
            self.status_bar.showMessage("Preparando dados para exportação...", 1000)
            preview = self.export_service.get_export_preview()
            
            if "error" in preview:
                QMessageBox.critical(self, "Erro", f"Erro ao preparar dados:\n{preview['error']}")
                return
            
            # Confirma exportação com detalhes
            totals = preview["totals"]
            message = f"""Dados disponíveis para exportação:

• {totals["prompts"]} prompts
• {totals["tags"]} tags

Deseja exportar todos os dados?"""
            
            reply = QMessageBox.question(
                self,
                "Confirmar Exportação",
                message,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return
            
            # Escolhe formato
            formats = ["JSON (.json)", "YAML (.yaml)"]
            format_map = ["json", "yaml"]
            
            format_text, ok = QInputDialog.getItem(
                self,
                "Formato de Exportação",
                "Escolha o formato:",
                formats,
                0,
                False
            )
            
            if not ok:
                return
            
            format_type = format_map[formats.index(format_text)]
            extension = "json" if format_type == "json" else "yaml"
            
            # Diálogo para salvar arquivo
            from datetime import datetime
            default_name = f"promptbox_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{extension}"
            
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Salvar Exportação",
                default_name,
                f"Arquivos {format_type.upper()} (*.{extension});;Todos os arquivos (*.*)"
            )
            
            if not file_path:
                return
            
            from pathlib import Path
            file_path = Path(file_path)
            
            # Progress dialog
            progress = QProgressDialog("Exportando dados...", "Cancelar", 0, 100, self)
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.setValue(10)
            
            # Executa exportação
            result = self.export_service.export_all_data(file_path, format_type)
            progress.setValue(100)
            progress.close()
            
            if result["success"]:
                message = f"""Exportação concluída com sucesso!
                
Arquivo salvo: {file_path.name}
Formato: {result["format"].upper()}
Prompts exportados: {result["prompts_count"]}
Tags exportadas: {result["tags_count"]}"""
                
                QMessageBox.information(self, "Exportação Concluída", message)
                self.status_bar.showMessage(f"Dados exportados para {file_path.name}", 5000)
                
            else:
                QMessageBox.critical(self, "Erro na Exportação", f"Falha na exportação:\n{result['message']}")
        
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro inesperado na exportação:\n{str(e)}")
    
    def focus_search(self) -> None:
        """Coloca foco na barra de busca."""
        self.search_bar.focus_search()
    
    def toggle_sidebar(self) -> None:
        """Alterna visibilidade da sidebar."""
        self.sidebar.setVisible(not self.sidebar.isVisible())
    
    def show_about(self) -> None:
        """Mostra diálogo sobre a aplicação."""
        QMessageBox.about(
            self,
            "Sobre o PromptBox",
            f"""<h3>{APP_NAME}</h3>
            <p>Uma aplicação desktop minimalista para organizar prompts de LLMs.</p>
            <p><b>Características:</b></p>
            <ul>
                <li>Interface responsiva e moderna</li>
                <li>Organização com tags</li>
                <li>Busca rápida</li>
                <li>Armazenamento local</li>
                <li>Export/Import JSON e YAML</li>
            </ul>
            <p><i>Desenvolvido com PySide6 e SQLModel</i></p>"""
        )
    
    def on_prompt_saved(self) -> None:
        """Callback quando um prompt é salvo."""
        self.sidebar.refresh_prompts()
        # Tags não existem mais na sidebar
        self.status_bar.showMessage("Prompt salvo com sucesso", 2000)
    
    def on_resize_event(self, event) -> None:
        """Callback de redimensionamento da janela."""
        super().resizeEvent(event)
        
        # Agenda salvamento do estado após um pequeno delay
        self.save_timer.start(500)
    
    def save_window_state(self) -> None:
        """Salva estado atual da janela."""
        # TODO: Implementar salvamento de estado
        pass
    
    def closeEvent(self, event) -> None:
        """Intercepta fechamento da janela."""
        # Salva estado antes de fechar
        self.save_window_state()
        
        # Confirma fechamento se houver alterações pendentes
        if self.prompt_editor.has_unsaved_changes():
            reply = QMessageBox.question(
                self,
                "Confirmar Saída",
                "Há alterações não salvas. Deseja realmente sair?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return
        
        # Aceita o fechamento
        event.accept()
