# 📦 Instruções de Build e Instalação

## 🚀 Build Automático (Recomendado)

### 1. Gere o Pacote .deb

```bash
./build.sh
```

Este script irá:

- Verificar se o Briefcase está instalado
- Limpar builds anteriores
- Construir a aplicação
- Gerar o pacote .deb
- Copiar o pacote para o diretório atual

### 2. Instale o PromptBox

```bash
./install.sh
```

Este script irá:

- Instalar o pacote .deb
- Configurar o autostart
- Criar atalhos no menu
- Configurar permissões

## 🪟 Build para Windows

### 📋 **Instruções para Windows**

Para gerar o executável Windows (.exe) e instalador (.msi):

#### **1. No Windows, instale as dependências:**

```cmd
# Instale Python 3.12+ se não tiver
# Instale o Briefcase
pip install briefcase
```

#### **2. Copie o projeto para Windows:**

- Transfira todo o diretório `PromptBox/` para a máquina Windows
- Ou clone o repositório diretamente no Windows

#### **3. Execute o build:**

```cmd
# No diretório do projeto no Windows
briefcase create windows
briefcase build windows
briefcase package windows --adhoc-sign
```

### 📦 **Arquivos Gerados:**

Após o build, você terá:

- **Executável**: `windows/promptbox/src/promptbox.exe`
- **Instalador MSI**: `dist/promptbox-1.0.0.msi`

### 🎯 **Distribuição:**

**Instalador MSI (Recomendado):**

- Instala no sistema Windows
- Cria atalho no Menu Iniciar
- Configuração automática
- Desinstalação pelo Painel de Controle

**Executável Portátil:**

- Copie a pasta `windows/promptbox/` completa
- Execute `promptbox.exe` diretamente
- Não requer instalação

## 🛠️ Build Manual

### Pré-requisitos

```bash
# Instale o Briefcase
pip install briefcase

# Verifique se está funcionando
briefcase --version
```

### Passo a Passo

#### 1. Configure o Projeto

```bash
# Crie um novo projeto Briefcase
briefcase new

# Ou use a configuração existente no pyproject.toml
```

#### 2. Construa a Aplicação

```bash
# Build da aplicação
briefcase build
```

#### 3. Gere o Pacote

```bash
# Pacote .deb para Ubuntu
briefcase package
```

#### 4. Instale Manualmente

```bash
# Instale o pacote
sudo dpkg -i linux/deb/promptbox_1.0.0_amd64.deb

# Corrija dependências se necessário
sudo apt-get install -f
```

## 📁 Estrutura de Build

Após o build, você terá:

```
linux/
├── deb/                           # Pacotes .deb
│   └── promptbox_1.0.0_amd64.deb
├── appimage/                      # AppImage (se configurado)
├── rpm/                          # Pacotes RPM (se configurado)
└── system/                       # Instalação do sistema
```

## 🔧 Configuração do Autostart

### Arquivo .desktop

O arquivo `promptbox.desktop` é configurado para:

- Iniciar automaticamente no login
- Aparecer no menu de aplicações
- Executar sem terminal

### Localização

- **Autostart:** `/etc/xdg/autostart/promptbox.desktop`
- **Menu:** `/usr/share/applications/promptbox.desktop`

## 🐛 Solução de Problemas

### Erro: "Briefcase não encontrado"

```bash
pip install briefcase
```

### Erro: "Dependências não satisfeitas"

```bash
sudo apt-get install -f
```

### Erro: "Permissão negada"

```bash
sudo chmod +x build.sh install.sh
```

### Erro: "Pacote não foi gerado"

1. Verifique se o `pyproject.toml` está correto
2. Execute `briefcase build` manualmente
3. Verifique os logs de erro

## 📋 Verificação da Instalação

### 1. Verifique se o executável está disponível

```bash
which promptbox
```

### 2. Teste a execução

```bash
promptbox
```

### 3. Verifique o autostart

```bash
ls -la /etc/xdg/autostart/ | grep promptbox
```

### 4. Verifique o menu

```bash
ls -la /usr/share/applications/ | grep promptbox
```

## 🗑️ Desinstalação

### Remover o Pacote

```bash
sudo apt remove promptbox
```

### Limpar Arquivos de Configuração

```bash
# Remove autostart
sudo rm /etc/xdg/autostart/promptbox.desktop

# Remove do menu
sudo rm /usr/share/applications/promptbox.desktop

# Remove diretório de configuração
sudo rm -rf /etc/promptbox

# Atualiza cache
sudo update-desktop-database /usr/share/applications
```

## 🎯 Próximos Passos

Após a instalação:

1. **Execute:** `promptbox`
2. **Teste:** Crie alguns prompts e tags
3. **Verifique:** Export/import funcionando
4. **Confirme:** Autostart no próximo login

---

**🎉 Parabéns! O PromptBox está instalado e funcionando!**
