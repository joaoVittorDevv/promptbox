# 🛠️ Setup PromptBox

## 📋 Requisitos do Sistema

### Python

- **Versão**: Python **3.10+** (definido em `pyproject.toml`)
- **Gerenciador**: **pip** (padrão do Python)
- **Ambiente**: Recomendado usar **venv** ou **virtualenv**

### Sistema Ubuntu

```bash
# Dependências do sistema (para PySide6)
sudo apt update
sudo apt install -y \
    libqt6widgets6 \
    libqt6core6 \
    libqt6gui6 \
    python3-dev \
    build-essential
```

## 🚀 Instalação

### 1. Clonar projeto

```bash
git clone <repo>
cd PromptBox
```

### 2. Ambiente virtual

```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
# ou
.venv\Scripts\activate     # Windows
```

### 3. Instalar dependências

```bash
# Opção 1: Via requirements.txt
pip install -r requirements.txt

# Opção 2: Via pyproject.toml (mais moderno)
pip install -e .
```

## 🎮 Executar

```bash
# Método 1: Como módulo
python3 -m promptbox

# Método 2: Script instalado (se usou pip install -e .)
promptbox
```

## 📦 Empacotamento

```bash
# Criar app nativo
python3 -m briefcase create

# Build
python3 -m briefcase build

# Empacotar .deb
python3 -m briefcase package
```

## 🔧 Versões Utilizadas no Desenvolvimento

- **Python**: 3.9.18 (mínimo: 3.10+)
- **PySide6**: 6.9.2
- **SQLModel**: 0.0.24
- **Briefcase**: 0.3.24
- **PyYAML**: 6.0.2

## 📁 Estrutura

```
PromptBox/
├── pyproject.toml      # Configuração do projeto
├── requirements.txt    # Dependências Python
├── promptbox/         # Código fonte
│   ├── models/        # SQLModel (Prompt, Tag)
│   ├── database/      # Engine, CRUD
│   ├── ui/           # PySide6 Interface
│   ├── core/         # Lógica de negócio
│   └── utils/        # Utilitários
└── resources/        # Ícones, temas
```
