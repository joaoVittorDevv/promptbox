# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-08-28

### Added

- Interface gráfica completa com PySide6
- Sistema de banco de dados SQLite com SQLModel
- Gerenciamento de prompts com título, conteúdo e tags
- Sistema de busca e filtragem por tags
- Exportação e importação em JSON e YAML
- Tema escuro inspirado no ChatGPT
- Interface responsiva e redimensionável
- Sidebar com lista de prompts e navegação
- Editor de prompts com validação
- Sistema de tags com autocomplete
- Autostart configurável para Ubuntu

### Technical

- Arquitetura modular extrema
- Separação clara entre modelos, UI, lógica e dados
- Sistema de temas com QSS
- Configuração de banco de dados automática
- Tratamento de erros robusto
- Logs detalhados para debugging

### Infrastructure

- Configuração completa do Briefcase
- Scripts de build e instalação automatizados
- Documentação completa para usuários e desenvolvedores
- Configuração de autostart via .desktop
- Suporte para empacotamento .deb
