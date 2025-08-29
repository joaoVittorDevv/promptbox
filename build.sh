#!/bin/bash

# Script de Build para PromptBox
# Gera o pacote .deb instalável

set -e  # Para em caso de erro

echo "🚀 Iniciando build do PromptBox..."

# Verifica se o Briefcase está instalado
if ! command -v briefcase &> /dev/null; then
    echo "❌ Briefcase não encontrado. Instalando..."
    pip install briefcase
fi

# Limpa builds anteriores
echo "🧹 Limpando builds anteriores..."
rm -rf linux/ deb/ dist/ build/ *.egg-info/

# Cria o projeto Briefcase (se não existir)
if [ ! -f "pyproject.toml" ]; then
    echo "❌ pyproject.toml não encontrado. Execute 'briefcase new' primeiro."
    exit 1
fi

# Build da aplicação
echo "🔨 Construindo aplicação..."
briefcase build

# Gera o pacote .deb
echo "📦 Gerando pacote .deb..."
briefcase package

# Verifica se o pacote foi gerado
if [ -f "linux/deb/promptbox_1.0.0_amd64.deb" ]; then
    echo "✅ Pacote gerado com sucesso!"
    echo "📁 Localização: linux/deb/promptbox_1.0.0_amd64.deb"
    echo "📏 Tamanho: $(du -h linux/deb/promptbox_1.0.0_amd64.deb | cut -f1)"
    
    # Copia para o diretório atual para facilitar acesso
    cp linux/deb/promptbox_1.0.0_amd64.deb ./
    echo "📋 Copiado para: ./promptbox_1.0.0_amd64.deb"
    
    echo ""
    echo "🎯 Para instalar:"
    echo "   sudo dpkg -i promptbox_1.0.0_amd64.deb"
    echo "   sudo apt-get install -f  # Se necessário"
    
else
    echo "❌ Erro: Pacote não foi gerado"
    exit 1
fi

echo ""
echo "🎉 Build concluído com sucesso!"
