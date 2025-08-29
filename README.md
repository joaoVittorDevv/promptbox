# PromptBox 🎯

Uma aplicação desktop elegante e minimalista para armazenar, buscar e organizar seus prompts e instruções para LLMs. Tudo executado localmente, com instalação simples no Ubuntu.

## ✨ Características

- **Interface minimalista** com tema escuro inspirado no ChatGPT
- **Organização por tags** para categorizar seus prompts
- **Busca rápida** por título ou conteúdo
- **Export/Import** em JSON e YAML para backup
- **100% offline** - seus dados ficam no seu computador
- **Instalação nativa** via pacote .deb no Ubuntu

## 🚀 Instalação

### Opção 1: Pacote .deb (Recomendado)

1. **Baixe o pacote** `.deb` da [página de releases](https://github.com/user/promptbox/releases)
2. **Instale via terminal:**
   ```bash
   sudo dpkg -i promptbox_1.0.0_amd64.deb
   sudo apt-get install -f  # Corrige dependências se necessário
   ```
3. **Ou via Ubuntu Software Center** - clique duas vezes no arquivo .deb

### Opção 2: Instalação manual

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/user/promptbox.git
   cd promptbox
   ```

2. **Instale dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Execute:**
   ```bash
   python -m promptbox
   ```

## 🛠️ Desenvolvimento

### Pré-requisitos

- Python 3.9+
- PySide6
- SQLModel
- Briefcase (para empacotamento)

### Estrutura do Projeto

```
promptbox/
├── main.py                 # Ponto de entrada
├── models/                 # Modelos de dados
├── database/              # Configuração e CRUD
├── ui/                    # Interface gráfica
├── core/                  # Lógica de negócio
├── utils/                 # Utilitários
└── resources/             # Temas e ícones
```

### Empacotamento com Briefcase

Para gerar o pacote instalável:

```bash
# Configurar o projeto
briefcase new

# Construir a aplicação
briefcase build

# Gerar pacote .deb
briefcase package

# O pacote será gerado em: linux/deb/promptbox_1.0.0_amd64.deb
```

## 📱 Uso

### Criar um Prompt

1. Clique no botão **"+"** na sidebar
2. Preencha o **título** e **conteúdo**
3. Adicione **tags** separadas por Enter
4. Clique em **"Salvar"**

### Organizar com Tags

- **Crie tags** digitando no campo de tags
- **Filtre prompts** clicando em uma tag na sidebar
- **Busque rapidamente** usando o campo de busca

### Backup e Restauração

- **Exporte** todos os dados via menu "Exportar Prompts"
- **Importe** dados de backup via menu "Importar Prompts"
- Formatos suportados: **JSON** e **YAML**

## 🔧 Configuração

### Diretório de Dados

O PromptBox armazena seus dados em:
```
~/.promptbox/
├── promptbox.db          # Banco de dados SQLite
├── themes/               # Temas personalizados
└── exports/              # Arquivos de exportação
```

### Tema Personalizado

Para personalizar o visual, edite:
```
~/.promptbox/themes/custom.qss
```

## 🐛 Solução de Problemas

### Aplicação não inicia

1. Verifique se o Python 3.9+ está instalado
2. Reinstale as dependências: `pip install -r requirements.txt`
3. Verifique os logs no terminal

### Problemas de permissão

Se houver problemas de permissão no diretório de dados:
```bash
sudo chown -R $USER:$USER ~/.promptbox
```

## 📄 Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🤝 Contribuição

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📞 Suporte

- **Issues:** [GitHub Issues](https://github.com/user/promptbox/issues)
- **Discussions:** [GitHub Discussions](https://github.com/user/promptbox/discussions)

---

**PromptBox** - Organize seus prompts com elegância! 🎨
