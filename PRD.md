## Product Requirements Document (PRD)

### 1. Visão Geral

**Nome do app (temporário):** PromptBox
**Objetivo:** Uma aplicação desktop elegante e minimalista para armazenar, buscar e organizar seus prompts (e demais instruções) para LLMs. Tudo executado localmente, com instalação simples no Ubuntu e inicialização automática no login.

---

### 2. Problema / Necessidade

* Evitar espalhar prompts em arquivos soltos, notes ou código.
* Acesso rápido à biblioteca de prompts com busca e tags.
* Interface limpa, sem bagunça e centrada no conteúdo.
* Funcionar offline, localmente, com export/import.

---

### 3. Público-Alvo

Você! Desenvolvedor criativo, que quer centralizar prompts com organização, estilo clean e montado com Python.

---

### 4. Objetivos principais

* Interface clara e minimalista.
* CRUD (criar, ler, editar, excluir) de prompts.
* Busca rápida e navegação por tags (categorias).
* Início automático no Ubuntu.
* Empacotamento fácil para instalação (via Briefcase).

---

### 5. Funcionalidades

#### 5.1 UI – Tela principal

* **Janela única** com:

  * **Sidebar lateral**: lista de **tags (categorias)**. “Todas”, depois as tags cadastradas.
  * **Campo de busca**: filtra prompts ao digitar (por título ou corpo).
  * **Lista de prompts**: título e trecho; exibe conforme tag ou busca.
  * **Botão “+”** para criar novo prompt.
  * **Botões para edição/exclusão rápida**, ao selecionar um prompt.
  * **Editor em painel lateral ou modal**: campo de texto grande, edição Markdown-friendly (ou rich-text simples), com **Título**, **Corpo**, **Tags** (multi-select ou digitar).

#### 5.2 Banco de dados (SQLite)

* Tabelas:

  * **prompts**: `id INTEGER PRIMARY KEY`, `title TEXT`, `body TEXT`, `created_at DATETIME`, `updated_at DATETIME`
  * **tags**: `id INTEGER PRIMARY KEY`, `name TEXT UNIQUE NOT NULL`
  * **prompt\_tags** (associação many-to-many): `prompt_id`, `tag_id`
* Operações: create, read (por id, todos, por tag, por busca), update, delete prompts e tags.
* Export/import (JSON ou YAML) de toda a base, pra backup.

#### 5.3 Empacotamento e instalação

* Use **Briefcase** com template para Linux:

  * Permite gerar DEB ou pacote instalável.
  * Inclui atalho de autostart (ou criar `.desktop`).
* Flow simples:

  1. `briefcase new` (ou adaptar).
  2. `briefcase build` → gera o app.
  3. `briefcase package` → gera instalador.
  4. Instala com dpkg/Ubuntu Software Center.

#### 5.4 Autostart

* Gerar ou instalar um arquivo `.desktop` em `~/.config/autostart/`, com:

  * `Exec=/caminho/para/promptbox`
  * `Name=PromptBox`
  * `Terminal=false`
  * `X-GNOME-Autostart-enabled=true`

---

### 6. Requisitos Técnicos

| Item            | Especificação                                     |
| --------------- | ------------------------------------------------- |
| Linguagem       | Python 3.10+                                      |
| UI Framework    | PySide6 (Qt for Python)                           |
| Banco de dados  | SQLite (local)                                    |
| Empacotamento   | Briefcase (gen DEB / instalação nativa)           |
| Inicialização   | Autostart via `.desktop`                          |
| Export/Import   | JSON ou YAML                                      |
| Estilo (visual) | Minimalista, tema escuro claro alternável via QSS |

---

### 7. UX / UI – Comportamento

* Ao abrir o app:

  * Lista de tags à esquerda (“Todas Prompts” predefinida).
  * Na parte central, lista de prompts atual (nada se vazio).
  * Botões superiores: “Novo”, “Importar”, “Exportar”.
  * Campo de busca acima da lista.
* **Criar prompt**:

  1. Clicar “Novo”
  2. Aparece modal ou painel lateral com campos:

     * **Título** (input único)
     * **Corpo** (editor texto grande)
     * **Tags** (autocomplete + digitar novas)
     * Botões “Salvar” / “Cancelar”
* **Editar prompt**:

  * Ao clicar ou dar duplo clique no prompt, abre o mesmo modal com conteúdo preenchido.
  * Salvar atualiza `updated_at`.
* **Excluir**:

  * Ícone de lixeira junto ao prompt.
  * Confirmação simples (“Tem certeza?”).
* **Buscar**:

  * Ao digitar, a lista filtra live (conforme título e corpo).
* **Filtrar por tag**:

  * Clicando em tag sidebar, lista mostra só prompts daquela tag.
* **Exportar/Importar**:

  * CLI ou menu: serializa todo banco pra JSON ou carrega JSON, mescla/upsert prompts tags.

---

### 8. Fluxo de Dados

1. App inicia → conecta SQLite (create se não existir).
2. Carrega todas as tags + prompts (ou prompts filtrados por tag/pesquisa).
3. Renderiza UI.
4. Usuário interage: cria, edita, deleta, busca.
5. Ações refletem no banco (via ORM simples ou queries).
6. Quando sair, tudo salvo automaticamente.
7. Módulos export/import processam JSON.

---

### 9. Marcos (milestones) e prioridades

| Sprint | Objetivo principal                    | Detalhes                                           |
| ------ | ------------------------------------- | -------------------------------------------------- |
| 1      | Protótipo UI + SQLite                 | Criar janela com lista fixa + salvar e carregar DB |
| 2      | CRUD + busca + tags                   | Filtrar, editar e salvar prompts com categorias    |
| 3      | Export/import + estilo (QSS)          | Tema bonito, modo escuro/claro, backup JSON        |
| 4      | Empacotamento (Briefcase) + autostart | Gerar DEB instalável e iniciar com o sistema       |
| 5      | Testes básicos + docs                 | Garantir tudo funciona e documentar como instalar  |

---

### 10. Requisitos não funcionais

* **Performance**: abertura instantânea, listagem rápida mesmo com centenas de prompts.
* **Segurança/Privacidade**: data permanece local, sem chamadas externas.
* **Portabilidade**: deve rodar no Ubuntu (idealmente versões LTS) sem dependências complexas.
* **Acessibilidade**: fonte legível, cores com bom contraste.

---

### 11. Restrições e Riscos

* UI Qt pode ficar mais verbosa de inicializar; balancear com estrutura leve.
* Briefcase exige configuração de template; pode levar tempo inicial.
* Autostart via `.desktop` pode variar entre ambientes (testar no GNOME).
* SQLite é ótimo, mas backups/imports cruciais em caso de corrompimento.

---

### 12. Extras e Visão Futura (opcionais)

* Sincronização com nuvem (por exemplo, Git ou Dropbox).
* Tags com cor/ícones.
* Editor Markdown completo com preview renderizado.
* Histórico de alterações (“undo” ou logs).
* Tema baseado em cor do sistema (dark/light automatisch) usando `QPalette`.

