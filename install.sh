#!/bin/bash

# Script de Instalação do PromptBox
# Instala o pacote .deb e configura o autostart

set -e  # Para em caso de erro

echo "🚀 Instalando PromptBox..."

# Verifica se o pacote .deb existe
if [ ! -f "promptbox_1.0.0_amd64.deb" ]; then
    echo "❌ Pacote promptbox_1.0.0_amd64.deb não encontrado!"
    echo "💡 Execute './build.sh' primeiro para gerar o pacote."
    exit 1
fi

# Verifica se é root
if [ "$EUID" -ne 0 ]; then
    echo "🔐 Executando com sudo..."
    exec sudo "$0" "$@"
fi

# Instala o pacote
echo "📦 Instalando pacote .deb..."
dpkg -i promptbox_1.0.0_amd64.deb

# Corrige dependências se necessário
echo "🔧 Verificando dependências..."
apt-get install -f -y

# Cria diretório de configuração
echo "📁 Criando diretório de configuração..."
mkdir -p /etc/promptbox

# Copia arquivo .desktop para autostart
echo "🔄 Configurando autostart..."
cp promptbox.desktop /etc/xdg/autostart/
chmod 644 /etc/xdg/autostart/promptbox.desktop

# Cria atalho no menu de aplicações
echo "📋 Criando atalho no menu..."
cp promptbox.desktop /usr/share/applications/
chmod 644 /usr/share/applications/promptbox.desktop

# Atualiza cache de aplicações
echo "🔄 Atualizando cache de aplicações..."
update-desktop-database /usr/share/applications

echo ""
echo "✅ PromptBox instalado com sucesso!"
echo ""
echo "🎯 Para executar:"
echo "   promptbox"
echo ""
echo "🔄 Para iniciar automaticamente no login:"
echo "   O autostart já está configurado!"
echo ""
echo "🗑️ Para desinstalar:"
echo "   sudo apt remove promptbox"
echo ""
echo "🎉 Instalação concluída!"
